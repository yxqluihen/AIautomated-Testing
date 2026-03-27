"""
测试点生成器 - 独立版本
用于生成测试点、统计分析和Xmind导出
"""
import json
import re
from typing import Dict, Any, List
from openai import OpenAI
import os


class TestPointGenerator:
    """测试点生成器"""
    
    # 测试类型定义
    TEST_CATEGORIES = {
        '功能测试': ['正向流程', '逆向流程', '边界值', '异常处理'],
        '性能测试': ['负载测试', '压力测试', '并发测试', '响应时间'],
        '安全测试': ['认证授权', '数据加密', '注入攻击', 'XSS防护'],
        '兼容性测试': ['浏览器兼容', '操作系统兼容', '分辨率适配', '设备兼容'],
        '易用性测试': ['界面友好', '操作简便', '提示清晰', '错误处理']
    }
    
    # 优先级定义
    PRIORITY_LEVELS = {
        'P0': '冒烟测试，核心功能必须通过',
        'P1': '高优先级，主要功能',
        'P2': '中优先级，重要功能',
        'P3': '低优先级，次要功能'
    }
    
    def __init__(self):
        self.api_key = os.environ.get('BAILIAN_API_KEY', '')
        self.endpoint = os.environ.get('BAILIAN_BASE_URL', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
        self.model = 'qwen-max'
        
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, base_url=self.endpoint)
        else:
            self.client = None
    
    def generate_testpoints(self, requirement_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成测试点"""
        prompt = self._build_professional_prompt(requirement_analysis)
        
        if self.client:
            response = self._call_ai(prompt)
            if response:
                testpoints = self._parse_response(response)
                if testpoints:
                    return self._enrich_testpoints(testpoints, requirement_analysis)
        
        return self._generate_mock_testpoints(requirement_analysis)
    
    def _build_professional_prompt(self, requirement: Dict[str, Any]) -> str:
        """构建专业测试点生成Prompt"""
        func_reqs = requirement.get('功能需求列表', requirement.get('functional_requirements', []))
        non_func_reqs = requirement.get('非功能需求', requirement.get('non_functional_requirements', []))
        business_flow = requirement.get('业务流程和用户故事', requirement.get('business_flow', ''))
        boundary = requirement.get('边界条件和约束', requirement.get('boundary_conditions', []))
        risks = requirement.get('潜在风险点', requirement.get('risks', []))
        
        # 格式化功能需求
        func_text = "\n".join([
            f"- {req.get('name', req.get('id', '未知'))}: {req.get('description', '')}"
            for req in func_reqs[:8]
        ]) if func_reqs else "暂无"
        
        # 格式化非功能需求
        non_func_text = "\n".join([
            f"- {req.get('type', '通用')}: {req.get('description', '')}"
            for req in non_func_reqs[:5]
        ]) if non_func_reqs else "暂无"
        
        # 格式化边界条件
        boundary_text = "\n".join([f"- {cond}" for cond in boundary[:8]]) if boundary else "暂无"
        
        prompt = f"""你是一位资深的软件测试专家，请根据以下需求分析，生成全面的测试点清单。

【功能需求】
{func_text}

【非功能需求】
{non_func_text}

【业务流程】
{business_flow[:500] if business_flow else '暂无'}

【边界条件】
{boundary_text}

请生成覆盖以下测试类型的测试点：
1. 功能测试（正向流程、逆向流程、边界值、异常处理）
2. 性能测试（负载测试、压力测试、并发测试）
3. 安全测试（认证授权、数据加密、注入防护）
4. 兼容性测试（浏览器、设备、分辨率）
5. 易用性测试（界面友好、操作简便、错误处理）

输出要求：
- 纯JSON数组格式
- 每个测试点包含：module(模块)、point_name(名称)、description(描述)、test_type(类型)、priority(优先级P0-P3)、test_scenario(测试场景)

示例：
[
  {{
    "module": "用户认证",
    "point_name": "正常登录验证",
    "description": "验证正确用户名密码登录",
    "test_type": "功能测试-正向流程",
    "priority": "P0",
    "test_scenario": "输入正确的用户名和密码，点击登录"
  }}
]

请生成至少15个测试点，覆盖所有测试类型。只返回JSON数组。"""
        
        return prompt
    
    def _call_ai(self, prompt: str) -> str:
        """调用AI"""
        try:
            messages = [
                {"role": "system", "content": "你是专业的软件测试工程师，擅长测试点设计和测试用例编写。"},
                {"role": "user", "content": prompt}
            ]
            
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                top_p=0.9
            )
            
            return completion.choices[0].message.content
        
        except Exception as e:
            print(f"AI调用失败: {e}")
            return None
    
    def _parse_response(self, response: str) -> List[Dict]:
        """解析AI响应"""
        try:
            # 清理响应
            cleaned = re.sub(r'```json\s*', '', response)
            cleaned = re.sub(r'```\s*', '', cleaned)
            cleaned = cleaned.strip()
            
            # 提取JSON数组
            json_match = re.search(r'\[[\s\S]*\]', cleaned)
            if json_match:
                testpoints = json.loads(json_match.group())
                return testpoints if isinstance(testpoints, list) else []
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
        
        return []
    
    def _enrich_testpoints(self, testpoints: List[Dict], requirement: Dict) -> List[Dict]:
        """丰富测试点信息"""
        enriched = []
        for i, tp in enumerate(testpoints, 1):
            enriched_tp = {
                'id': i,
                'module': tp.get('module', '其他'),
                'point_name': tp.get('point_name', f'测试点{i}'),
                'description': tp.get('description', ''),
                'test_type': tp.get('test_type', '功能测试'),
                'priority': tp.get('priority', 'P2'),
                'test_scenario': tp.get('test_scenario', ''),
                'status': 'pending'
            }
            enriched.append(enriched_tp)
        
        return enriched
    
    def _generate_mock_testpoints(self, requirement: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成模拟测试点（AI不可用时使用）"""
        func_reqs = requirement.get('功能需求列表', requirement.get('functional_requirements', []))
        
        testpoints = []
        base_id = 1
        
        # 基于功能需求生成测试点
        for req in func_reqs[:5]:
            req_name = req.get('name', f'功能{base_id}')
            
            # 正向测试
            testpoints.append({
                'id': base_id,
                'module': '核心功能',
                'point_name': f'{req_name}正常流程验证',
                'description': f'验证{req_name}正常使用场景',
                'test_type': '功能测试-正向流程',
                'priority': 'P0',
                'test_scenario': '按正常流程操作',
                'status': 'pending'
            })
            base_id += 1
            
            # 边界测试
            testpoints.append({
                'id': base_id,
                'module': '核心功能',
                'point_name': f'{req_name}边界值测试',
                'description': f'验证{req_name}的边界条件',
                'test_type': '功能测试-边界值',
                'priority': 'P1',
                'test_scenario': '输入边界值测试',
                'status': 'pending'
            })
            base_id += 1
            
            # 异常测试
            testpoints.append({
                'id': base_id,
                'module': '核心功能',
                'point_name': f'{req_name}异常处理验证',
                'description': f'验证{req_name}异常情况处理',
                'test_type': '功能测试-异常处理',
                'priority': 'P1',
                'test_scenario': '输入异常数据测试',
                'status': 'pending'
            })
            base_id += 1
        
        # 添加性能测试点
        testpoints.append({
            'id': base_id,
            'module': '系统性能',
            'point_name': '系统响应时间测试',
            'description': '验证系统响应时间是否符合要求',
            'test_type': '性能测试-响应时间',
            'priority': 'P2',
            'test_scenario': '模拟正常用户访问',
            'status': 'pending'
        })
        base_id += 1
        
        # 添加安全测试点
        testpoints.append({
            'id': base_id,
            'module': '系统安全',
            'point_name': '身份认证安全测试',
            'description': '验证身份认证机制安全性',
            'test_type': '安全测试-认证授权',
            'priority': 'P1',
            'test_scenario': '测试认证绕过场景',
            'status': 'pending'
        })
        base_id += 1
        
        # 添加兼容性测试点
        testpoints.append({
            'id': base_id,
            'module': '系统兼容性',
            'point_name': '浏览器兼容性测试',
            'description': '验证系统在不同浏览器上的兼容性',
            'test_type': '兼容性测试-浏览器兼容',
            'priority': 'P2',
            'test_scenario': '在不同浏览器上测试核心功能',
            'status': 'pending'
        })
        
        return testpoints
    
    def get_statistics(self, testpoints: List[Dict[str, Any]]) -> Dict[str, Any]:
        """获取测试点统计信息"""
        stats = {
            'total': len(testpoints),
            'by_type': {},
            'by_priority': {},
            'by_module': {}
        }
        
        for tp in testpoints:
            # 按类型统计
            test_type = tp.get('test_type', '其他').split('-')[0]
            stats['by_type'][test_type] = stats['by_type'].get(test_type, 0) + 1
            
            # 按优先级统计
            priority = tp.get('priority', 'P2')
            stats['by_priority'][priority] = stats['by_priority'].get(priority, 0) + 1
            
            # 按模块统计
            module = tp.get('module', '其他')
            stats['by_module'][module] = stats['by_module'].get(module, 0) + 1
        
        return stats