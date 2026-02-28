import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.service.api import user  # 引入用户 API
# from src.service.api import itinerary  # 之后会开发行程 API
# from api import search  # 之后会开发 RAG 检索 API
from config.settings import settings
from src.service.api.chat import router as chat_router

app = FastAPI(title=settings.app_name)
# 精确配置允许的来源（根据你的前端地址）
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    # 生产环境请替换为你的实际域名
    # "http://your-domain.com:3000",
]

# 允许跨域请求（CORS）
app.add_middleware(
    CORSMiddleware, # type: ignore
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],  # 按需限制
    allow_headers=["Authorization", "Content-Type"],  # 按需限制
)

# 注册 API 路由
app.include_router(user.router, prefix="/users", tags=["Users"])
# app.include_router(itinerary.router, prefix="/itinerary", tags=["Itinerary"])
app.include_router(chat_router, prefix="/chat")
# app.include_router(search.router, prefix="/search", tags=["Search"])

@app.get("/")
def root():
    return {"message": "Welcome to AI Travel Assistant API"}

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000
    )


# @app.get("/")
# async def root():
#     return {"message": "Hello World"}
#
#
# @app.get("/hello/{name}")
# async def say_hello(name: str):
#     return {"message": f"Hello {name}"}
