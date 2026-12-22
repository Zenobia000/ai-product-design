"""docs/08 規則 4：模組的建構子與 router 工廠只收 service，不收 CoreServices、repo 或 platform 實作。

import-linter 檢查不到「參數型別」，所以用測試擋。
"""

import importlib
import inspect
import pkgutil

import insightdock.modules as modules_pkg

FORBIDDEN = ("CoreServices", "Repository", "InMemory", "Postgres", "ConnectionPool", "JobQueue")


def _module_files():
    for info in pkgutil.iter_modules(modules_pkg.__path__):
        for name in ("service", "api"):
            try:
                yield importlib.import_module(f"insightdock.modules.{info.name}.{name}")
            except ModuleNotFoundError:
                continue  # 這個模組還是空殼


def _signatures():
    for mod in _module_files():
        for _, obj in inspect.getmembers(mod):
            if inspect.isclass(obj) and obj.__module__ == mod.__name__:
                yield f"{mod.__name__}.{obj.__name__}", inspect.signature(obj.__init__)
        build = getattr(mod, "build_router", None)
        if build is not None:
            yield f"{mod.__name__}.build_router", inspect.signature(build)


def test_found_the_implemented_modules():
    names = {n for n, _ in _signatures()}
    assert any(n.endswith("plan.service.PlanService") for n in names)
    assert any(n.endswith("tria.service.TriaService") for n in names)


def test_module_constructors_and_router_factories_take_services_only():
    bad = []
    for name, sig in _signatures():
        for param in sig.parameters.values():
            text = f"{param.name}:{param.annotation}"
            if param.name == "self":
                continue
            if param.name in ("repo", "core") or any(f in text for f in FORBIDDEN):
                bad.append(f"{name}({text})")
    assert not bad, "模組不得收 CoreServices／repo／platform 實作：" + "、".join(bad)
