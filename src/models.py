from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from src.database import Base, engine
from datetime import datetime, timezone

# 用户表
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关联行程和用户上下文
    itineraries = relationship("Itinerary", back_populates="user")
    contexts = relationship("UserContext", back_populates="user")

# 行程表
class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    destination = Column(String(100), nullable=False)
    details = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关联用户
    user = relationship("User", back_populates="itineraries")

# 用户上下文表（存储聊天历史、个性化偏好等）
class UserContext(Base):
    __tablename__ = "user_contexts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    context_data = Column(Text, nullable=False)  # 存储对话历史或个性化偏好
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关联用户
    user = relationship("User", back_populates="contexts")

if __name__ == "__main__":
    print("📢 正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("✅ 数据表创建完成！")