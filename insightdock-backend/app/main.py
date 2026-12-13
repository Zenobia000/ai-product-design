"""InsightDock 2.0 backend entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import ai_models, interviews, orchestrator, privacy

app = FastAPI(
    title="InsightDock 2.0 API",
    description="UX 使用者研究的訪談工作台：轉錄、個資遮蔽、三模型輔助、研究員確認與分享",
    version="0.2.0",
)

app.add_middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS,
                   allow_methods=["*"], allow_headers=["*"])

app.include_router(interviews.router)
app.include_router(privacy.router)
app.include_router(ai_models.router)
app.include_router(orchestrator.router)


@app.get("/health", tags=["系統"])
def health():
    return {
        "status": "ok",
        "fake_transcribe": settings.USE_FAKE_TRANSCRIBE,
        "fake_diarize": settings.USE_FAKE_DIARIZE,
        "llm_provider": settings.LLM_PROVIDER,
        "auth_disabled": settings.AUTH_DISABLED,
    }
