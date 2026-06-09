import os


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./taskmanager.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-this-in-production-supersecretkey-32chars")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_HOURS: int = 24


settings = Settings()
