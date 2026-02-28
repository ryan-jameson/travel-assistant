import json
from sqlalchemy.orm import Session
from src.models import UserContext, SessionLocal, User

# 依赖项：创建数据库 Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_user_context(db: Session, user_id: int):
    """获取用户的对话历史"""
    return db.query(UserContext).filter(UserContext.user_id == user_id).first()

def save_user_context(db: Session, user_id: int, context_data: dict):
    """存储或更新用户的对话历史"""
    context_json = json.dumps(context_data)  # 转换为 JSON 字符串

    existing_context = db.query(UserContext).filter(UserContext.user_id == user_id).first()

    if existing_context:
        existing_context.context_data = context_json  # ✅ 更新对话历史
    else:
        db.add(UserContext(user_id=user_id, context_data=context_json))  # ✅ 直接添加新记录

    db.commit()  # ✅ 统一提交事务

def delete_user_context(db: Session, user_id: int):
    """删除用户的对话历史"""
    db.query(UserContext).filter(UserContext.user_id == user_id).delete()
    db.commit()

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_name(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

if __name__ == "__main__":
    db = SessionLocal()
    print("✅ 数据库连接成功！")
    db.close()
