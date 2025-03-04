from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database import get_db
from src.service.schemas.user import UserCreate, UserResponse
from src.user_services import create_user, get_user_by_username
from src.auth import get_current_user
from fastapi.security import OAuth2PasswordRequestForm
from src.service.utils.security import verify_password, create_jwt
from datetime import timedelta

router = APIRouter()


# 用户注册
@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_username(db, user.username):
        raise HTTPException(status_code=400, detail="Username already exists")

    new_user = create_user(db, user)
    return new_user


# 用户登录
@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = get_user_by_username(db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    # 生成 JWT 令牌
    access_token = create_jwt({"sub": user.username}, timedelta(minutes=60))
    return {"access_token": access_token, "token_type": "bearer"}


# 获取当前用户信息
@router.get("/me", response_model=UserResponse)
def read_users_me(current_user: UserResponse = Depends(get_current_user)):
    return current_user