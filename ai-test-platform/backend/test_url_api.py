"""
测试 URL 导入 API 接口
"""
import requests
import json

# 测试 URL
test_url = "https://baijiahao.baidu.com/s?id=1860625213327031402&wfr=spider&for=pc"

# API 地址
api_url = "http://localhost:8000/api/requirements/import/url"

# 准备表单数据
files = {'url': (None, test_url)}

print(f"测试 URL 导入：{test_url}")
print(f"API 地址：{api_url}")
print("-" * 80)

try:
    response = requests.post(api_url, files=files)
    
    print(f"状态码：{response.status_code}")
    print(f"响应头：{dict(response.headers)}")
    print("-" * 80)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ 导入成功")
        print(f"完整响应：{json.dumps(result, ensure_ascii=False, indent=2)}")
        
        if result.get('success'):
            data = result.get('data', {})
            print(f"\n需求 ID: {data.get('requirement_id')}")
            print(f"分析结果预览:")
            analyzed = data.get('analyzed_content', {})
            if analyzed:
                print(f"  - 功能需求：{len(analyzed.get('功能需求列表', []))} 项")
                print(f"  - 非功能需求：{len(analyzed.get('非功能需求', []))} 项")
                print(f"  - 边界条件：{len(analyzed.get('边界条件和约束', []))} 项")
    else:
        print(f"✗ 导入失败")
        print(f"错误信息：{response.text}")
        
except Exception as e:
    print(f"✗ 请求失败：{e}")
