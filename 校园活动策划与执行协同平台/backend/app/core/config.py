import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    PROJECT_NAME: str = "校园活动策划与执行协同平台"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/campus_activity"
    )

    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4")
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")

    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-large")
    EMBEDDING_API_KEY: str = os.getenv("EMBEDDING_API_KEY", "")

    VECTOR_DB_TYPE: str = os.getenv("VECTOR_DB_TYPE", "qdrant")
    QDRANT_HOST: str = os.getenv("QDRANT_HOST", "localhost")
    QDRANT_PORT: int = int(os.getenv("QDRANT_PORT", "6333"))

    MAX_CONTEXT_TOKENS: int = 100000
    TOKEN_BUDGET_WARNING_THRESHOLD: float = 0.8
    DAILY_TOKEN_LIMIT: int = 60000000

    AGENT_TIMEOUT: int = 300
    MAX_RETRIES: int = 3
    RETRY_DELAY: int = 5

    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]

config = Config()
