from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/core/config.py -> project root is 3 levels up
PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE) if ENV_FILE.exists() else ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Research & Due Diligence Platform"
    debug: bool = False

    database_url: str = "sqlite+aiosqlite:///./research.db"
    database_url_sync: str = "sqlite:///./research.db"

    openai_api_key: str = ""
    tavily_api_key: str = ""

    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.2

    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    mcp_server_url: str = "http://localhost:8001"

    def validate_api_keys(self) -> list[str]:
        issues: list[str] = []
        if not self.openai_api_key or "your-openai-key" in self.openai_api_key:
            issues.append("OPENAI_API_KEY is missing or still a placeholder in .env")
        if not self.tavily_api_key or "your-tavily-key" in self.tavily_api_key:
            issues.append("TAVILY_API_KEY is missing or still a placeholder in .env")
        return issues


settings = Settings()
