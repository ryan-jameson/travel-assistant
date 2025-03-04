from sqlalchemy.orm import Session
from src.models import User
from src.service.utils.security import hash_password
from src.service.schemas.user import UserCreate

# 创建用户
def create_user(db: Session, user: UserCreate):
    hashed_pw = hash_password(user.password)  # 哈希密码
    db_user = User(username=user.username, hashed_password=hashed_pw)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# 通过用户名获取用户
def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()