from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SMTP_SERVER: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    ALERT_RECIPIENT: str = ""
    MODEL_PATH: str = "models/isolation_forest.joblib"
    LOG_PATH: str = "alerts.log"

    class Config:
        env_file = ".env"

settings = Settings()
