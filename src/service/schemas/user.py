from pydantic import BaseModel, EmailStr
from datetime import datetime

# 用户注册请求
class UserCreate(BaseModel):
    username: str
    password: str

# 用户登录请求
class UserLogin(BaseModel):
    username: str
    password: str

# 用户信息响应
class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

    class Config:
        from_attributes = True  # 让 SQLAlchemy 模型转换成 Pydantic