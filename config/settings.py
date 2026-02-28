from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    app_name: str = "MyTravelAssistant"
    debug: bool = False
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY")
    LANGCHAIN_API_KEY: str = os.getenv("LANCHAIN_API_KEY")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY")
    DASHSCOPE_API_KEY: str = os.getenv("DASHSCOPE_API_KEY")
    TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY")
    MEM0_API_KEY: str = os.getenv("MEM0_API_KEY")
    class Config:
        env_file = "env/.env"  # 从 .env 文件加载环境变量

settings = Settings(app_name="MyTravelAssistant")
# print(settings.DEEPSEEK_API_KEY)