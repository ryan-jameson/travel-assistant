from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str
    debug: bool = False
    DEEPSEEK_API_KEY: str
    LANGCHAIN_API_KEY: str
    class Config:
        env_file = "/Users/charon/Desktop/大学/Python/travel_assistant/.venv/.env"  # 从 .env 文件加载环境变量

settings = Settings()
print(settings.app_name)
print(settings.model_dump())