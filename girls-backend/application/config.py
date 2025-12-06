from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SERVER_HOST: str = "127.0.0.1"
    SERVER_PORT: int = 8080
    DATABASE_URL: str = "sqlite:///./resources/escort.db"
    SITE_BASE_URL: str = "https://kyivputana.com"

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
    )


settings = Settings()
