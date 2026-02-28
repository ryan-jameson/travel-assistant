import os
from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime, create_engine
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import relationship
from sqlalchemy import UniqueConstraint
from datetime import datetime, timezone
from sqlalchemy.orm import sessionmaker, declarative_base

# 从环境变量读取 MySQL 连接信息
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost/user_data")

# 创建数据库引擎
engine = create_engine(DATABASE_URL, echo=False)

# 创建数据库会话
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()


# 用户表
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, nullable=False)
    username = Column(String(50), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # 关联行程和用户上下文
    itineraries = relationship("Itinerary", back_populates="user", cascade="all, delete-orphan")
    contexts = relationship("UserContext", back_populates="user")

# 行程表
class Itinerary(Base):
    __tablename__ = "itineraries"
    id = Column(Integer, primary_key=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    itinerary_name = Column(String(50), nullable=False, unique=True)
    destination = Column(String(100), nullable=True)
    departure = Column(String(100), nullable=True)
    start_date = Column(String(100), nullable=True)
    end_date = Column(String(100), nullable=True)
    time = Column(String(50), nullable=True)
    preferences = Column(Text, nullable=True)
    partner = Column(String(50), nullable=True)
    details = Column(LONGTEXT, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=True)

    # 关联用户
    user = relationship("User", back_populates="itineraries")

# 用户上下文表（存储聊天历史、个性化偏好等）
class UserContext(Base):
    __tablename__ = "user_contexts"

    id = Column(Integer, primary_key=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    itinerary_id = Column(Integer, ForeignKey("itineraries.id"), nullable=False)
    system_text = Column(LONGTEXT, nullable=True, default="[]")
    human_text = Column(LONGTEXT, nullable=True)  # 存储用户输入文本
    AI_text = Column(LONGTEXT, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=True)

    # 修改 UniqueConstraint，使 user_id 和 itinerary_id 组合可以重复
    __table_args__ = (
        UniqueConstraint("user_id", "itinerary_id", "created_at", name="_user_itinerary_time_uc"),
    )

    # 关联用户
    user = relationship("User", back_populates="contexts")
#
# Base.metadata.drop_all(bind=engine)
# Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    print("📢 正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("✅ 数据表创建完成！")