"""
数据库配置
"""
import os
import sys
from pathlib import Path

# 加载 .env 文件
env_path = Path(__file__).parent.parent.parent / '.env'
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(env_path)

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 数据库配置
# 使用pymysql作为MySQL驱动（比MySQLdb更易安装）
import pymysql
pymysql.install_as_MySQLdb()

DATABASE_URL = os.getenv('DATABASE_URL', 'mysql://root:password@localhost:3306/ai_test_platform')

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL,
    echo=False,  # 关闭调试模式，提升性能
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
    pool_recycle=1800,
    pool_pre_ping=True  # 添加连接健康检查
)

# 创建会话
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()

# 获取数据库会话
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
