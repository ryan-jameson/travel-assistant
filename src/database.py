from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 从 .env 读取 MySQL 连接信息
DATABASE_URL = "mysql+pymysql://root:9152812Bd@localhost/user_data"

# 创建数据库引擎
engine = create_engine(DATABASE_URL, echo=True)  # echo=True 会打印 SQL 语句，便于调试

# 创建数据库会话
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()

# 依赖项：创建数据库 Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    db = SessionLocal()
    print("✅ 数据库连接成功！")
    db.close()
