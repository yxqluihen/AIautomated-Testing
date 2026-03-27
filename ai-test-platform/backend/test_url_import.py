"""
测试 URL 导入功能
"""
import asyncio
import sys
sys.path.insert(0, '/Users/xiuquanyu/qoder-workspace/ai-quality/ai-test-platform/backend')

from app.services.requirement_service import RequirementService
from app.core.database import SessionLocal

async def test_url_import():
    """测试 URL 导入"""
    db = SessionLocal()
    service = RequirementService(db)
    
    # 测试 URL
    test_url = "https://baijiahao.baidu.com/s?id=1860625213327031402&wfr=spider&for=pc"
    
    print(f"开始测试 URL 导入：{test_url}")
    result = await service.import_requirement_url(test_url, "admin")
    
    print(f"\n导入结果：{result}")
    
    if result.get('success'):
        print(f"\n需求 ID: {result.get('requirement_id')}")
        print(f"分析结果：{result.get('analyzed_content', {})}")
    else:
        print(f"\n导入失败：{result.get('error')}")
    
    db.close()

if __name__ == "__main__":
    asyncio.run(test_url_import())
