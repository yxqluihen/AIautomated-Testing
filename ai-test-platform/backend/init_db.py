"""
数据库初始化脚本
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, Base
from app.models import requirement, test_point, test_case

def init_database():
    """初始化数据库，创建所有表"""
    try:
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        
        print("✅ 数据库初始化成功！")
        print("✅ 创建了以下表：")
        print("   - requirements (需求表)")
        print("   - test_points (测试点表)")
        print("   - test_cases (测试用例表)")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库初始化失败: {str(e)}")
        return False

if __name__ == "__main__":
    init_database()
