from sqlalchemy.orm import Session
from database import SessionLocal
from user_services import create_user, get_user_by_username
from src.service.schemas.user import UserCreate

db: Session = SessionLocal()

try:
    # 先检查用户是否存在
    existing_user = get_user_by_username(db, "test_user")
    if existing_user:
        print("❌ 用户已存在:", existing_user.username)
    else:
        # 创建新用户
        new_user = create_user(db, UserCreate(username="test_user", password="securepassword"))
        print("✅ 创建用户成功:", new_user.username)

    # 查询用户
    found_user = get_user_by_username(db, "test_user")
    print("✅ 查询用户成功:", found_user.username)

finally:
    db.close()