from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.service.api import user  # 引入用户 API
from src.service.api import itinerary  # 之后会开发行程 API
# from api import search  # 之后会开发 RAG 检索 API
from config.settings import settings

app = FastAPI(title=settings.app_name)

# 允许跨域请求（CORS）
app.add_middleware(
    CORSMiddleware, # type: ignore
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有 HTTP 方法
    allow_headers=["*"],  # 允许所有 Headers
)

# 注册 API 路由
app.include_router(user.router, prefix="/users", tags=["Users"])
app.include_router(itinerary.router, prefix="/itinerary", tags=["Itinerary"])
# app.include_router(search.router, prefix="/search", tags=["Search"])

@app.get("/")
def root():
    return {"message": "Welcome to AI Travel Assistant API"}



# @app.get("/")
# async def root():
#     return {"message": "Hello World"}
#
#
# @app.get("/hello/{name}")
# async def say_hello(name: str):
#     return {"message": f"Hello {name}"}
