"""
AI分析服务 - 集成阿里云百炼（使用 OpenAI SDK）
"""
import json
import re
import os
from typing import Dict, Any, List
from pathlib import Path

from app.utils.file_processor import FileProcessor
from app.utils.原型_crawler import PrototypeCrawler
from app.utils.prototype_crawler_enhanced import PrototypeCrawlerEnhanced

# 加载 .env 文件
env_path = Path(__file__).parent.parent.parent / '.env'
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(env_path)

# 导入 OpenAI SDK
from openai import OpenAI


class BailianAnalyzer:
    """阿里云百炼分析器（使用 OpenAI 兼容接口）"""

    def __init__(self):
        self.file_processor = FileProcessor()
        self.prototype_crawler = PrototypeCrawler()
        self.prototype_crawler_enhanced = PrototypeCrawlerEnhanced()
        self._init_bailian_client()

    def _init_bailian_client(self):
        """初始化百炼客户端"""
        # 从环境变量读取配置
        self.api_key = os.environ.get('BAILIAN_API_KEY', '')
        self.endpoint = os.environ.get('BAILIAN_BASE_URL', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
        # 使用 qwen-max 作为文本模型
        self.model = 'qwen3.5-plus'
        # 使用 qwen3-vl-plus 作为视觉模型
        self.vision_model = 'qwen3-vl-plus'
        self.use_real_ai = self._check_bailian_config()

        # 初始化 OpenAI 客户端
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.endpoint
        ) if self.use_real_ai else None

    def _check_bailian_config(self) -> bool:
        """检查百炼配置是否有效"""
        if not self.api_key or self.api_key == 'your-api-key-here':
            return False
        return True

    def _call_bailian_api(self, prompt: str, model: str = None, use_vl: bool = False) -> str:
        """调用百炼 API 获取 AI 分析结果"""
        if not self.use_real_ai or not self.client:
            return None

        if model is None:
            # 根据是否需要视觉能力选择模型
            model = self.vision_model if use_vl else self.model

        try:
            messages = [
                {"role": "system", "content": "你是一位专业的软件测试工程师，擅长需求分析、测试点设计和测试用例编写。请按照要求分析需求内容，并以JSON格式输出结果。"},
                {"role": "user", "content": prompt}
            ]

            completion = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,  # 增加一定的创造性
                top_p=0.9
            )

            return completion.choices[0].message.content

        except Exception as e:
            print(f"百炼 API 调用失败: {str(e)}")
            return None

    def _parse_ai_response(self, response_text: str) -> Dict[str, Any]:
        """解析 AI 响应文本为 JSON"""
        if not response_text:
            return {}

        try:
            # 移除可能的 Markdown 代码标记
            cleaned = re.sub(r'```json\s*', '', response_text)
            cleaned = re.sub(r'```\s*', '', cleaned)
            cleaned = cleaned.strip()

            # 尝试提取 JSON 对象
            json_match = re.search(r'\{[\s\S]*\}', cleaned)
            if json_match:
                data = json.loads(json_match.group())

                # 统一键名为中文（处理英文键名的情况）
                return self._normalize_keys(data)
        except json.JSONDecodeError:
            pass

        return {}

    def _normalize_keys(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """将英文键名转换为中文键名"""
        # 键名映射
        key_mapping = {
            'functional_requirements': '功能需求列表',
            'function_requirements': '功能需求列表',
            'functional_requirements_list': '功能需求列表',
            '功能需求': '功能需求列表',
            '非功能需求': '非功能需求',
            'non_functional_requirements': '非功能需求',
            'non_functional': '非功能需求',
            'business_flow': '业务流程和用户故事',
            'business_processes': '业务流程和用户故事',
            '业务流程': '业务流程和用户故事',
            'boundary_conditions': '边界条件和约束',
            '边界条件': '边界条件和约束',
            'constraints': '边界条件和约束',
            '潜在风险': '潜在风险点',
            'potential_risks': '潜在风险点',
            'risks': '潜在风险点',
        }

        result = {}
        for key, value in data.items():
            # 转换当前键
            normalized_key = key_mapping.get(key.lower(), key)
            result[normalized_key] = value

            # 递归处理嵌套字典
            if isinstance(value, dict):
                result[normalized_key] = self._normalize_keys(value)
            elif isinstance(value, list):
                result[normalized_key] = [
                    self._normalize_keys(item) if isinstance(item, dict) else item
                    for item in value
                ]

        return result

    def parse_requirement_file(self, file_path: str) -> Dict[str, Any]:
        """解析需求文件并调用AI模型"""
        content = self.file_processor.read_file(file_path)
        prompt = self._build_requirement_prompt(content, is_prototype=False)

        ai_response = self._call_bailian_api(prompt, self.model)

        if ai_response:
            result = self._parse_ai_response(ai_response)
            if not result:
                result = self._mock_ai_response(content)
        else:
            result = self._mock_ai_response(content)

        return result

    def parse_requirement_url(self, url: str) -> Dict[str, Any]:
        """从URL解析需求并调用AI模型"""
        try:
            # 使用增强版爬取器
            if self.prototype_crawler_enhanced.is_prototype_url(url):
                print(f"检测到原型URL: {url}")
                page_data = self.prototype_crawler_enhanced.fetch_prototype(url)
                
                # 构建包含截图信息的Prompt
                prompt = self._build_prototype_prompt(
                    page_data.get('text_content', ''),
                    page_data.get('ui_elements', []),
                    page_data.get('screenshot') is not None
                )
                
                # 使用视觉AI模型分析
                ai_response = self._call_bailian_api(prompt, self.vision_model, use_vl=True)
            else:
                # 普通网页
                print(f"检测到普通网页: {url}")
                content = self.prototype_crawler_enhanced.fetch_web_content(url)
                prompt = self._build_requirement_prompt(content, is_prototype=False)
                ai_response = self._call_bailian_api(prompt, self.model)

            if ai_response:
                result = self._parse_ai_response(ai_response)
                if result:
                    result['source_url'] = url
                    return result

            # 如果AI分析失败，返回模拟数据
            return self._mock_ai_response(url)
            
        except Exception as e:
            print(f"URL解析失败: {e}")
            return self._mock_ai_response(url)

    def generate_testpoints(self, requirement_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """根据需求分析生成测试点"""
        prompt = self._build_testpoint_prompt(requirement_analysis)
        ai_response = self._call_bailian_api(prompt, self.model)

        if ai_response:
            try:
                cleaned = re.sub(r'```json\s*', '', ai_response)
                cleaned = re.sub(r'```\s*', '', cleaned)
                cleaned = cleaned.strip()

                json_match = re.search(r'\[[\s\S]*\]', cleaned)
                if json_match:
                    testpoints = json.loads(json_match.group())
                    return testpoints if isinstance(testpoints, list) else []
            except json.JSONDecodeError:
                pass

        return self._mock_testpoint_response(requirement_analysis)

    def generate_testcase(self, testpoint: Dict[str, Any], requirement_context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """根据测试点生成测试用例"""
        prompt = self._build_testcase_prompt(testpoint, requirement_context)
        ai_response = self._call_bailian_api(prompt, self.model)

        if ai_response:
            try:
                cleaned = re.sub(r'```json\s*', '', ai_response)
                cleaned = re.sub(r'```\s*', '', cleaned)
                cleaned = cleaned.strip()

                json_match = re.search(r'\[[\s\S]*\]', cleaned)
                if json_match:
                    testcases = json.loads(json_match.group())
                    return testcases if isinstance(testcases, list) else []
            except json.JSONDecodeError:
                pass

        return self._mock_testcase_response(testpoint)

    def _build_requirement_prompt(self, content: str, is_prototype: bool = False,
                                  prototype_info: Dict = None) -> str:
        """构建需求解析Prompt"""
        base_prompt = """请深入分析以下需求文档/原型内容，提取完整的需求信息：

**分析要求：**
1. 功能需求列表：根据文档中的"需求目录/章节标题/功能模块"提取，不限制数量，尽可能完整提取所有功能需求点
2. 每个功能需求下的描述需列出具体的"需求规则点"（1、2、3等编号），包含具体的业务规则、校验规则、操作逻辑
3. 非功能需求：提取性能、安全、兼容性等非功能性需求
4. 业务流程：描述完整的业务流程和用户故事
5. 边界条件：提取所有边界值和约束条件
6. 风险点：识别潜在的风险和问题"""

        if is_prototype:
            base_prompt += """

**原型分析特殊要求：**
- 识别每个页面的功能模块（根据页面标题/导航栏）
- 解析每个功能模块下的UI元素（按钮、输入框、下拉框、表格等）
- 提取每个UI元素的校验规则、交互逻辑、跳转关系
- 分析页面间的流转逻辑和数据传递"""

        base_prompt += f"""

**输出JSON格式：**
{{
  "功能需求列表": [
    {{
      "id": 1,
      "name": "功能名称（从文档目录/章节标题提取）",
      "description": "功能概述",
      "rules": [
        "1. 具体需求规则点描述",
        "2. 具体需求规则点描述",
        "3. 具体需求规则点描述"
      ]
    }}
  ],
  "非功能需求": [
    {{
      "type": "类型（性能/安全/兼容性/可用性等）",
      "description": "具体需求描述"
    }}
  ],
  "业务流程和用户故事": "详细的业务流程描述和用户故事",
  "边界条件和约束": ["条件1", "条件2"],
  "潜在风险点": ["风险1", "风险2"]
}}

**原始内容：**
{content}

**重要提示：**
1. 功能需求数量不设上限，根据文档内容完整提取所有功能模块
2. 每个功能需求的rules数组必须包含具体的需求规则点，不能为空
3. rules中的规则点要详细、具体，包含业务规则、校验逻辑、操作流程
4. 非功能需求根据文档内容提取，不限制数量
5. 只返回JSON格式，不要包含其他文字说明"""

        return base_prompt

    def _build_testpoint_prompt(self, requirement_analysis: Dict[str, Any]) -> str:
        """构建测试点生成Prompt"""
        analysis_text = json.dumps(requirement_analysis, ensure_ascii=False, indent=2)

        prompt = f"""根据以下需求分析结果，生成完整的测试点清单。

**需求分析内容：**
{analysis_text}

**测试点生成规则：**
1. 测试模块(module)：对应功能需求列表中的每个功能需求点名称
2. 测试点名称(point_name)：对应功能需求下的每个需求规则点，一个规则点对应一个或多个测试点
3. 测试点描述(description)：根据规则点的具体内容设计测试场景
4. 测试点类型(point_type)：根据规则内容选择（正常场景/边界值/异常场景/兼容性/安全性/性能）
5. 优先级(priority)：根据业务重要性选择（high/medium/low）

**生成要求：**
- 每个功能需求点都要生成对应的测试模块
- 每个需求规则点都要生成对应的测试点
- 对于复杂的规则点，需要拆分成多个测试点（正向、逆向、边界值等）
- 测试点要覆盖所有功能需求点

**输出格式：** JSON数组
[
  {{
    "module": "功能需求名称（对应需求点）",
    "point_name": "规则点摘要（对应需求规则点）",
    "description": "测试点详细描述",
    "point_type": "正常场景/边界值/异常场景/兼容性/安全性",
    "priority": "high/medium/low"
  }}
]

注意：只返回JSON数组，不要包含其他文字说明。"""

        return prompt

    def _build_testcase_prompt(self, testpoint: Dict[str, Any], requirement_context: Dict[str, Any] = None) -> str:
        """构建测试用例生成Prompt"""
        # 获取相关功能需求的上下文
        module_name = testpoint.get('module', '')
        context_text = ""
        
        if requirement_context:
            func_reqs = requirement_context.get('功能需求列表', [])
            for req in func_reqs:
                if req.get('name') == module_name:
                    rules = req.get('rules', [])
                    context_text = f"""
**所属功能需求：** {req.get('name', '')}
**功能概述：** {req.get('description', '')}
**需求规则点：**
{chr(10).join(['- ' + r for r in rules])}
"""
                    break
            
            # 添加业务流程上下文
            business_flow = requirement_context.get('业务流程和用户故事', '')
            if business_flow:
                context_text += f"""
**业务流程：** {business_flow[:500]}...
"""

        prompt = f"""根据以下测试点信息，设计详细的测试用例。

**测试点信息：**
- 测试模块：{testpoint.get('module', '')}
- 测试点名称：{testpoint.get('point_name', '')}
- 测试点描述：{testpoint.get('description', '')}
- 测试点类型：{testpoint.get('point_type', '')}
{context_text}

**用例设计要求：**
1. 前置条件：明确执行该用例前需要的准备工作
2. 测试步骤：详细的操作步骤，每步一个动作，编号1、2、3...
3. 测试数据：具体的输入数据，包括正常值、边界值、异常值
4. 预期结果：明确、可验证的预期结果
5. 用例类型：正向/逆向/边界值
6. 优先级：high/medium/low

**上下文考虑：**
- 考虑该功能点的完整业务流程
- 考虑与其他功能模块的关联关系
- 考虑数据的前置状态和后置状态
- 考虑异常情况的处理逻辑

**输出格式：** JSON数组
[
  {{
    "case_id": "TC_模块缩写_序号",
    "module": "测试模块",
    "case_name": "用例名称（动词开头，简洁明了）",
    "precondition": "前置条件",
    "steps": "1. 步骤一\\n2. 步骤二\\n3. 步骤三",
    "test_data": "具体的测试数据",
    "expected_result": "预期结果",
    "priority": "high/medium/low",
    "case_type": "正向/逆向/边界值"
  }}
]

注意：只返回JSON数组，不要包含其他文字说明。"""

        return prompt

    def _build_prototype_prompt(self, text_content: str, ui_elements: List[Dict], has_screenshot: bool) -> str:
        """构建原型分析Prompt"""
        ui_elements_text = "\n".join([
            f"- {elem.get('type', 'unknown')}: {elem.get('text', elem.get('placeholder', '未知'))}"
            for elem in ui_elements[:20]
        ])
        
        prompt = f"""请分析以下原型设计，提取需求和功能点：

【页面文本内容】
{text_content[:2000]}

【UI元素列表】
{ui_elements_text}

{'【说明】已获取页面截图，可通过视觉AI进一步分析布局和交互' if has_screenshot else ''}

请以JSON格式输出：
{{
  "功能需求列表": [
    {{"id": 1, "name": "功能名称", "description": "功能描述"}}
  ],
  "非功能需求": [
    {{"type": "类型", "description": "描述"}}
  ],
  "业务流程和用户故事": "流程描述",
  "边界条件和约束": ["条件1", "条件2"],
  "潜在风险点": ["风险1", "风险2"],
  "UI布局分析": "布局描述"
}}

要求：
1. 功能需求至少5项
2. 非功能需求至少3项
3. 业务流程详细描述
4. 只返回JSON格式数据"""
        
        return prompt

    def _mock_ai_response(self, content: str) -> Dict[str, Any]:
        """模拟AI响应（当AI未配置时使用）"""
        return {
            "title": self._extract_title(content),
            "功能需求列表": [
                {
                    "id": 1,
                    "name": "用户登录",
                    "description": "用户可以通过用户名和密码登录系统"
                },
                {
                    "id": 2,
                    "name": "用户注册",
                    "description": "新用户可以通过邮箱或手机号注册账号"
                }
            ],
            "非功能需求": [
                {
                    "type": "性能",
                    "description": "系统应支持1000用户并发登录"
                },
                {
                    "type": "安全",
                    "description": "用户密码应加密存储"
                }
            ],
            "业务流程和用户故事": "用户打开登录页面 -> 输入用户名密码 -> 点击登录 -> 验证成功 -> 跳转首页",
            "边界条件和约束": ["用户名为空", "密码错误", "账户锁定"],
            "潜在风险点": ["密码明文传输风险", "暴力破解风险"]
        }

    def _extract_title(self, content: str) -> str:
        """从内容中提取标题"""
        lines = content.strip().split('\n')
        for line in lines[:10]:
            line = line.strip()
            if line and len(line) < 100:
                return line
        return "需求标题"

    def _mock_testpoint_response(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """模拟测试点生成响应"""
        return [
            {
                "id": 1,
                "module": "用户认证",
                "point_name": "正常登录场景",
                "description": "验证用户使用正确的用户名和密码可以成功登录",
                "type": "功能",
                "priority": "high"
            },
            {
                "id": 2,
                "module": "用户认证",
                "point_name": "密码错误场景",
                "description": "验证用户输入错误密码时系统应提示错误",
                "type": "功能",
                "priority": "high"
            },
            {
                "id": 3,
                "module": "用户认证",
                "point_name": "性能压力测试",
                "description": "验证系统支持的并发登录用户数",
                "type": "性能",
                "priority": "medium"
            },
            {
                "id": 4,
                "module": "用户认证",
                "point_name": "边界值测试",
                "description": "验证用户名和密码长度边界条件",
                "type": "功能",
                "priority": "medium"
            },
            {
                "id": 5,
                "module": "用户认证",
                "point_name": "安全测试",
                "description": "验证密码是否加密传输",
                "type": "安全",
                "priority": "high"
            }
        ]

    def _mock_testcase_response(self, testpoint: Dict[str, Any]) -> List[Dict[str, Any]]:
        """模拟测试用例生成响应"""
        return [
            {
                "id": 1,
                "module": testpoint.get('module', ''),
                "case_name": f"验证{testpoint.get('point_name', '')}",
                "steps": "1. 打开登录页面\n2. 输入正确的用户名\n3. 输入正确的密码\n4. 点击登录按钮",
                "expected_result": "成功登录，跳转到首页",
                "priority": testpoint.get('priority', 'medium'),
                "status": "draft"
            },
            {
                "id": 2,
                "module": testpoint.get('module', ''),
                "case_name": f"验证{testpoint.get('point_name', '')}异常场景",
                "steps": "1. 打开登录页面\n2. 输入错误的用户名或密码\n3. 点击登录按钮",
                "expected_result": "系统提示错误信息，登录失败",
                "priority": testpoint.get('priority', 'medium'),
                "status": "draft"
            }
        ]
