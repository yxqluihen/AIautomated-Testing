"""
测试AI分析能力
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.ai_analyzer import BailianAnalyzer

def test_ai_integration():
    """测试AI集成"""
    analyzer = BailianAnalyzer()
    
    # 测试1：检查AI配置
    print("=" * 50)
    print("测试1: 检查AI配置")
    print(f"API Key已配置: {bool(analyzer.api_key)}")
    print(f"API Key: {analyzer.api_key[:10]}..." if analyzer.api_key else "未配置")
    print(f"Endpoint: {analyzer.endpoint}")
    print(f"文本模型: {analyzer.model}")
    print(f"视觉模型: {analyzer.vision_model}")
    print(f"AI已启用: {analyzer.use_real_ai}")
    print()
    
    # 测试2：简单需求分析
    print("=" * 50)
    print("测试2: 简单需求分析")
    test_content = """
    用户登录功能需求
    
    1. 用户可以通过用户名和密码登录系统
    2. 支持记住密码功能
    3. 支持验证码登录
    4. 支持第三方登录（微信、QQ）
    5. 登录失败次数超过5次锁定账号
    """
    
    result = analyzer.parse_requirement_file("test.txt")
    if result:
        print("✓ 需求分析成功")
        print(f"功能需求数量: {len(result.get('功能需求列表', []))}")
        print(f"非功能需求数量: {len(result.get('非功能需求', []))}")
        print(f"业务流程: {result.get('业务流程和用户故事', '')[:50]}...")
    else:
        print("✗ 需求分析失败")
    print()
    
    # 测试3：测试点生成
    print("=" * 50)
    print("测试3: 测试点生成")
    if result:
        testpoints = analyzer.generate_testpoints(result)
        if testpoints:
            print(f"✓ 测试点生成成功，共 {len(testpoints)} 个测试点")
            for i, tp in enumerate(testpoints[:3], 1):
                print(f"  {i}. {tp.get('point_name', '')}")
        else:
            print("✗ 测试点生成失败")
    print()
    
    # 测试4：测试用例生成
    print("=" * 50)
    print("测试4: 测试用例生成")
    if testpoints:
        testcases = analyzer.generate_testcase(testpoints[0])
        if testcases:
            print(f"✓ 测试用例生成成功，共 {len(testcases)} 个用例")
            for i, tc in enumerate(testcases, 1):
                print(f"  {i}. {tc.get('case_name', '')}")
        else:
            print("✗ 测试用例生成失败")
    print()
    
    print("=" * 50)
    print("测试完成！")

if __name__ == "__main__":
    # 先创建测试文件
    with open("test.txt", "w", encoding="utf-8") as f:
        f.write("""
用户登录功能需求

1. 用户可以通过用户名和密码登录系统
2. 支持记住密码功能
3. 支持验证码登录
4. 支持第三方登录（微信、QQ）
5. 登录失败次数超过5次锁定账号

非功能需求：
- 性能：系统应支持1000用户并发登录
- 安全：密码需加密传输和存储
- 兼容性：支持主流浏览器
        """)
    
    try:
        test_ai_integration()
    finally:
        # 清理测试文件
        if os.path.exists("test.txt"):
            os.remove("test.txt")