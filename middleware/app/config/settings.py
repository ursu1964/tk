from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    api_name: str = "Incident Analytics Middleware"


settings = Settings()
