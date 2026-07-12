from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.research import router as research_router
from app.core.config import ENV_FILE, settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    issues = settings.validate_api_keys()
    if issues:
        print("WARNING: API key configuration issues:")
        for issue in issues:
            print(f"  - {issue}")
        print(f"  Edit: {ENV_FILE}")
    await init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description="Multi-agent Research & Due Diligence Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(research_router)


@app.get("/health")
async def health():
    issues = settings.validate_api_keys()
    return {
        "status": "healthy" if not issues else "misconfigured",
        "service": settings.app_name,
        "env_file": str(ENV_FILE),
        "openai_configured": bool(settings.openai_api_key and "your-openai-key" not in settings.openai_api_key),
        "tavily_configured": bool(settings.tavily_api_key and "your-tavily-key" not in settings.tavily_api_key),
        "issues": issues,
    }
