from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str="postgresql://car:car_dev_password@localhost:5433/carbot"
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "gemma4:e2b-it-qat"
    embed_model: str = "bge-m3"
    searxng_url: str = "http://localhost:8080"
    session_secret: str = "carbot-local-session"
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = ""
    secure_cookies: bool = False
settings = Settings()
