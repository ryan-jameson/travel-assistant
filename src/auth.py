from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException
from src.service.utils.security import decode_jwt
from sqlalchemy.orm import Session
from src.database import get_db
from src.user_services import get_user_by_username
from jose import JWTError

# 定义 OAuth2 密码流
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# 依赖项：获取当前用户
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(status_code=401, detail="Invalid token", headers={"WWW-Authenticate": "Bearer"})
    payload = decode_jwt(token)
    if not payload:
        raise credentials_exception

    username = payload.get("sub")
    if username is None:
        raise credentials_exception

    user = get_user_by_username(db, username)
    if user is None:
        raise credentials_exception

    return user