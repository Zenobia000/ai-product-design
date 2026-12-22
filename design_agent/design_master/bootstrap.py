"""組裝入口（唯一知道 Adapter 類別的地方）。

依設定選擇每個 Port 的模式，以字串路徑動態載入實作並注入核心工作流。
被停用或未選用的 Adapter 模組根本不會被 import，因此可以整個刪除。
"""

from __future__ import annotations

import importlib
import inspect
import logging
from dataclasses import dataclass
from typing import Any

from design_master.config import Settings
from design_master.core.repository import Repository
from design_master.core.workflow import DesignMasterWorkflow, WorkflowSettings
from design_master.ports import DesignOutputPort, LLMProviderPort, ResearchInputPort, ReviewPort

log = logging.getLogger(__name__)


class AdapterConfigError(RuntimeError):
    pass


def load_class(path: str) -> type:
    module, _, cls = path.partition(":")
    try:
        return getattr(importlib.import_module(module), cls)
    except (ImportError, AttributeError) as exc:
        raise AdapterConfigError(f"無法載入 Adapter {path}：{exc}") from exc


def _construct(cls: type, available: dict[str, Any]) -> Any:
    params = inspect.signature(cls).parameters
    kwargs = {k: v for k, v in available.items() if k in params}
    return cls(**kwargs)


def _pick(registry: dict[str, dict[str, str]], port: str, mode: str) -> type:
    options = registry.get(port, {})
    if mode not in options:
        raise AdapterConfigError(f"{port} 沒有「{mode}」模式；可用：{', '.join(options) or '無'}")
    return load_class(options[mode])


@dataclass
class Assembly:
    settings: Settings
    repo: Repository
    research_input: ResearchInputPort
    review: ReviewPort
    output: DesignOutputPort
    llm: LLMProviderPort | None
    workflow: DesignMasterWorkflow


def build_llm(settings: Settings, registry: dict[str, dict[str, str]]) -> LLMProviderPort | None:
    if settings.llm_provider in ("disabled", "", "none"):
        return None
    cls = _pick(registry, "llm", settings.llm_provider)
    return _construct(cls, {
        "base_url": settings.llm_base_url, "model": settings.llm_model, "api_key": settings.llm_api_key,
        "temperature": settings.llm_temperature, "max_output_tokens": settings.llm_max_output_tokens,
        "timeout": settings.llm_timeout_seconds, "num_ctx": settings.llm_num_ctx, "think": settings.llm_think,
        "structured": settings.llm_structured, "use_format_schema": settings.llm_structured == "json_schema",
    })


def build_cloud_llm(settings: Settings, registry: dict[str, dict[str, str]]) -> LLMProviderPort | None:
    """雲端模型（docs：資料為 exportable 時才會用到）。預設停用；啟用但無法建立時回報錯誤，不改走其他端點。"""
    if settings.llm_cloud_provider in ("disabled", "", "none"):
        return None
    cls = _pick(registry, "llm", settings.llm_cloud_provider)
    return _construct(cls, {
        "model": settings.llm_cloud_model, "api_key": settings.llm_cloud_api_key,
        "max_output_tokens": settings.llm_cloud_max_output_tokens, "timeout": settings.llm_timeout_seconds,
        "effort": settings.llm_cloud_effort,
    })


def build_pdf_renderer(settings: Settings):
    from design_master.renderers.pdf_renderer import PdfRenderer

    return PdfRenderer(settings.pdf_font_path or None, settings.pdf_bold_font_path or None)


def assemble(
    settings: Settings,
    research_input: ResearchInputPort | None = None,
    review: ReviewPort | None = None,
    output: DesignOutputPort | None = None,
    llm: LLMProviderPort | None = None,
    cloud_llm: LLMProviderPort | None | str = "auto",
    pdf_renderer: Any = "auto",
    progress=None,
) -> Assembly:
    """依設定組裝；任何 Port 可由參數直接注入（測試或自訂正式 Adapter）。"""
    registry = settings.adapter_registry()
    repo = Repository(settings.storage_dir)
    if research_input is None:
        research_input = _construct(_pick(registry, "research_input", settings.research_input_mode),
                                    {"root": settings.research_input_dir})
    if review is None:
        review = _construct(_pick(registry, "review", settings.review_mode),
                            {"root": settings.storage_dir / "review_proxy", "reviewer_name": settings.reviewer_name})
    if output is None:
        output = _construct(_pick(registry, "design_output", settings.design_output_mode),
                            {"root": settings.design_output_dir})
    if llm is None:
        llm = build_llm(settings, registry)
    if cloud_llm == "auto":
        cloud_llm = build_cloud_llm(settings, registry)
    if pdf_renderer == "auto":
        pdf_renderer = build_pdf_renderer(settings)
    wf = DesignMasterWorkflow(
        repo=repo, research_input=research_input, review=review, output=output, llm_provider=llm,
        cloud_provider=cloud_llm,  # type: ignore[arg-type]
        settings=WorkflowSettings(
            gate2_threshold=settings.gate2_threshold, min_diversity=settings.min_diversity,
            repair_rounds=settings.repair_rounds, llm_retry_limit=settings.llm_retry_limit,
            token_budget=settings.llm_token_budget, use_json_schema=settings.llm_structured != "none",
            prototype_generator=settings.prototype_generator, prototype_max_rounds=settings.prototype_max_rounds,
            heartbeat_seconds=settings.heartbeat_seconds, stall_tolerance_seconds=settings.stall_tolerance_seconds,
        ),
        pdf_renderer=pdf_renderer, progress=progress,
    )
    log.info("組裝完成：研究輸入=%s，審核=%s，輸出=%s，LLM=%s", research_input.name, review.name, output.name,
             getattr(llm, "model", "未配置"))
    return Assembly(settings, repo, research_input, review, output, llm, wf)
