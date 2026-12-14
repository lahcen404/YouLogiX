from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME: str = "YouLogiX"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True

    DATABASE_URL: str
    LLM_API_URL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()