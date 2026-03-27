"""
测试用例生成器 - 专业版
支持完整的测试用例设计和导出功能
"""
import json
import re
from typing import Dict, Any, List
from openai import OpenAI
import os


class TestCaseGenerator:
    """测试用例生成器"""
    
    # 用例状态定义
    CASE_STATUS = {
        'draft': '草稿',
        'reviewed': '已评审',
        'approved': '已通过',
        'rejected': '已拒绝'
    }
    
    # 用例等级定义
    CASE_PRIORITY = {
        'P0': '冒烟测试 - 核心功能，必须通过',
        'P1': '高优先级 - 主要功能',
        'P2': '中优先级 - 重要功能',
        'P3': '低优先级 - 次要功能'
    }
    
    # 用例类型定义
    CASE_TYPES = [
        '功能测试',
        '性能测试',
        '安全测试',
        '兼容性测试',
        '易用性测试',
        '接口测试'
    ]
    
    def __init__(self):
        self.api_key = os.environ.get('BAILIAN_API_KEY', '')
        self.endpoint = os.environ.get('BAILIAN_BASE_URL', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
        self.model = 'qwen-max'
        
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, base_url=self.endpoint)
        else:
            self.client = None
    
    def generate_testcases(self, testpoint: Dict[str, Any], requirement_context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """生成测试用例"""
        prompt = self._build_testcase_prompt(testpoint, requirement_context)
        
        if self.client:
            response = self._call_ai(prompt)
            if response:
                testcases = self._parse_response(response)
                if testcases:
                    return self._enrich_testcases(testcases, testpoint)
        
        return self._generate_mock_testcases(testpoint)
    
    def _build_testcase_prompt(self, testpoint: Dict[str, Any], requirement_context: Dict[str, Any] = None) -> str:
        """构建测试用例生成Prompt"""
        point_name = testpoint.get('point_name', '未知测试点')
        point_desc = testpoint.get('description', '')
        test_type = testpoint.get('test_type', '功能测试')
        test_scenario = testpoint.get('test_scenario', '')
        priority = testpoint.get('priority', 'P2')
        module = testpoint.get('module', '其他')
        
        # 添加需求上下文
        context_text = ""
        if requirement_context:
            func_reqs = requirement_context.get('功能需求列表', [])
            if func_reqs:
                context_text = "\n【相关需求】\n" + "\n".join([
                    f"- {req.get('name', '')}: {req.get('description', '')[:50]}"
                    for req in func_reqs[:3]
                ])
        
        prompt = f"""你是一位资深的软件测试工程师，请根据以下测试点设计详细的测试用例。

【测试点信息】
- 名称: {point_name}
- 描述: {point_desc}
- 类型: {test_type}
- 测试场景: {test_scenario}
- 优先级: {priority}
- 所属模块: {module}
{context_text}

请设计至少3个测试用例，包括：
1. 正向测试用例（正常流程）
2. 异常测试用例（错误处理）
3. 边界测试用例（边界条件）

每个测试用例必须包含以下字段：
- case_id: 用例编号（格式：TC_模块简写_序号，如TC_USER_001）
- module: 测试模块
- case_name: 用例名称（简洁明了，动词开头）
- precondition: 前置条件（执行此用例前需要的准备）
- steps: 测试步骤（详细、可执行的步骤，每步一行）
- test_data: 测试数据（具体的输入数据）
- expected_result: 预期结果（明确、可验证的结果）
- priority: 用例等级（P0/P1/P2/P3）
- case_type: 用例类型（正向/逆向/边界）
- is_reviewed: 是否已评审（true/false）

输出格式：JSON数组

示例：
[
  {{
    "case_id": "TC_USER_001",
    "module": "用户认证",
    "case_name": "验证正确的用户名密码登录成功",
    "precondition": "1. 用户已注册\\n2. 用户处于未登录状态",
    "steps": "1. 打开登录页面\\n2. 输入正确的用户名\\n3. 输入正确的密码\\n4. 点击登录按钮",
    "test_data": "用户名: test@example.com\\n密码: Test@123456",
    "expected_result": "1. 登录成功\\n2. 跳转到首页\\n3. 显示用户信息",
    "priority": "P0",
    "case_type": "正向",
    "is_reviewed": false
  }}
]

请生成详细的测试用例，确保步骤具体可执行，预期结果可验证。只返回JSON数组。"""
        
        return prompt
    
    def _call_ai(self, prompt: str) -> str:
        """调用AI"""
        try:
            messages = [
                {"role": "system", "content": "你是专业的软件测试工程师，擅长设计详细、可执行的测试用例。"},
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
                testcases = json.loads(json_match.group())
                return testcases if isinstance(testcases, list) else []
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
        
        return []
    
    def _enrich_testcases(self, testcases: List[Dict], testpoint: Dict) -> List[Dict]:
        """丰富测试用例信息"""
        enriched = []
        for i, tc in enumerate(testcases, 1):
            # 生成用例ID
            case_id = tc.get('case_id', f"TC_{i:03d}")
            
            enriched_tc = {
                'id': i,
                'case_id': case_id,
                'module': tc.get('module', testpoint.get('module', '其他')),
                'case_name': tc.get('case_name', f'测试用例{i}'),
                'precondition': tc.get('precondition', '无'),
                'steps': tc.get('steps', ''),
                'test_data': tc.get('test_data', ''),
                'expected_result': tc.get('expected_result', ''),
                'priority': tc.get('priority', testpoint.get('priority', 'P2')),
                'case_type': tc.get('case_type', '正向'),
                'status': 'draft',
                'is_reviewed': tc.get('is_reviewed', False),
                'testpoint_id': testpoint.get('id', 0),
                'testpoint_name': testpoint.get('point_name', '')
            }
            enriched.append(enriched_tc)
        
        return enriched
    
    def _generate_mock_testcases(self, testpoint: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成模拟测试用例（AI不可用时使用）"""
        point_name = testpoint.get('point_name', '测试点')
        module = testpoint.get('module', '其他')
        priority = testpoint.get('priority', 'P2')
        testpoint_id = testpoint.get('id', 1)
        
        testcases = [
            {
                'id': 1,
                'case_id': f'TC_{module[:3].upper()}_{testpoint_id:03d}_01',
                'module': module,
                'case_name': f'验证{point_name}正常流程',
                'precondition': '1. 系统运行正常\n2. 用户已登录',
                'steps': f'1. 进入{module}页面\n2. 执行正常操作\n3. 观察结果',
                'test_data': '正常测试数据',
                'expected_result': '操作成功，系统返回正确结果',
                'priority': priority,
                'case_type': '正向',
                'status': 'draft',
                'is_reviewed': False,
                'testpoint_id': testpoint_id,
                'testpoint_name': point_name
            },
            {
                'id': 2,
                'case_id': f'TC_{module[:3].upper()}_{testpoint_id:03d}_02',
                'module': module,
                'case_name': f'验证{point_name}异常处理',
                'precondition': '1. 系统运行正常\n2. 准备异常测试数据',
                'steps': f'1. 进入{module}页面\n2. 输入异常数据\n3. 执行操作',
                'test_data': '异常测试数据（空值、特殊字符、超长字符等）',
                'expected_result': '系统正确处理异常，给出友好提示',
                'priority': 'P1' if priority == 'P0' else priority,
                'case_type': '逆向',
                'status': 'draft',
                'is_reviewed': False,
                'testpoint_id': testpoint_id,
                'testpoint_name': point_name
            },
            {
                'id': 3,
                'case_id': f'TC_{module[:3].upper()}_{testpoint_id:03d}_03',
                'module': module,
                'case_name': f'验证{point_name}边界条件',
                'precondition': '1. 系统运行正常\n2. 了解系统边界值',
                'steps': f'1. 进入{module}页面\n2. 输入边界值数据\n3. 执行操作',
                'test_data': '边界值数据（最小值、最大值、临界值）',
                'expected_result': '系统正确处理边界情况',
                'priority': 'P2',
                'case_type': '边界',
                'status': 'draft',
                'is_reviewed': False,
                'testpoint_id': testpoint_id,
                'testpoint_name': point_name
            }
        ]
        
        return testcases
    
    def batch_generate_testcases(self, testpoints: List[Dict[str, Any]], 
                                 requirement_context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """批量生成测试用例"""
        all_testcases = []
        
        for testpoint in testpoints:
            testcases = self.generate_testcases(testpoint, requirement_context)
            all_testcases.extend(testcases)
        
        return all_testcases
    
    def get_statistics(self, testcases: List[Dict[str, Any]]) -> Dict[str, Any]:
        """获取测试用例统计信息"""
        stats = {
            'total': len(testcases),
            'by_module': {},
            'by_priority': {},
            'by_type': {},
            'by_status': {},
            'reviewed_count': 0
        }
        
        for tc in testcases:
            # 按模块统计
            module = tc.get('module', '其他')
            stats['by_module'][module] = stats['by_module'].get(module, 0) + 1
            
            # 按优先级统计
            priority = tc.get('priority', 'P2')
            stats['by_priority'][priority] = stats['by_priority'].get(priority, 0) + 1
            
            # 按类型统计
            case_type = tc.get('case_type', '正向')
            stats['by_type'][case_type] = stats['by_type'].get(case_type, 0) + 1
            
            # 按状态统计
            status = tc.get('status', 'draft')
            stats['by_status'][status] = stats['by_status'].get(status, 0) + 1
            
            # 统计已评审数量
            if tc.get('is_reviewed'):
                stats['reviewed_count'] += 1
        
        return stats
    
    def export_to_excel_format(self, testcases: List[Dict[str, Any]]) -> List[List]:
        """导出为Excel格式（二维数组）"""
        headers = ['用例ID', '测试模块', '用例名称', '前置条件', '测试步骤', 
                   '测试数据', '预期结果', '优先级', '用例类型', '状态', '是否评审']
        
        rows = [headers]
        
        for tc in testcases:
            row = [
                tc.get('case_id', ''),
                tc.get('module', ''),
                tc.get('case_name', ''),
                tc.get('precondition', ''),
                tc.get('steps', ''),
                tc.get('test_data', ''),
                tc.get('expected_result', ''),
                tc.get('priority', 'P2'),
                tc.get('case_type', '正向'),
                self.CASE_STATUS.get(tc.get('status', 'draft'), '草稿'),
                '是' if tc.get('is_reviewed') else '否'
            ]
            rows.append(row)
        
        return rows
    
    def validate_testcase(self, testcase: Dict[str, Any]) -> Dict[str, Any]:
        """验证测试用例完整性"""
        required_fields = ['case_id', 'case_name', 'steps', 'expected_result']
        missing_fields = []
        
        for field in required_fields:
            if not testcase.get(field):
                missing_fields.append(field)
        
        validation_result = {
            'is_valid': len(missing_fields) == 0,
            'missing_fields': missing_fields,
            'errors': []
        }
        
        # 检查步骤是否详细
        steps = testcase.get('steps', '')
        if steps and len(steps.split('\n')) < 2:
            validation_result['errors'].append('测试步骤过于简单，建议细化')
        
        # 检查预期结果是否明确
        expected = testcase.get('expected_result', '')
        if expected and len(expected) < 10:
            validation_result['errors'].append('预期结果不够详细')
        
        return validation_result