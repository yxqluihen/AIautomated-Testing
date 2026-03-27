"""
阿里云百炼配置
"""
import os
from typing import Optional

class BailianConfig:
    """阿里云百炼配置类"""
    
    # API配置
    API_KEY: str = os.getenv('BAILIAN_API_KEY', 'your-api-key-here')
    API_SECRET: str = os.getenv('BAILIAN_API_SECRET', 'your-secret-here')
    ENDPOINT: str = 'https://bailian.aliyuncs.com'
    
    # 模型配置
    MODELS = {
        'basic': 'qwen-plus',        # 基础任务
        'standard': 'qwen-max',      # 标准任务（推荐用于测试点和用例生成）
        'long': 'qwen-long',         # 长文档处理
        'fast': 'qwen-turbo',        # 快速任务
        'vision': 'qwen3-vl-plus'     # 视觉大模型（用于原型图片分析）
    }
    
    # Prompt模板路径
    PROMPT_TEMPLATES = {
        'requirement_parse': 'prompts/requirement_parse.txt',
        'testpoint_generate': 'prompts/testpoint_generate.txt',
        'testcase_generate': 'prompts/testcase_generate.txt'
    }
    
    # 缓存配置
    CACHE_TTL: int = 3600  # 缓存过期时间（秒）
    
    @classmethod
    def get_model(cls, task_type: str = 'standard') -> str:
        """获取模型ID"""
        return cls.MODELS.get(task_type, cls.MODELS['standard'])
    
    @classmethod
    def is_configured(cls) -> bool:
        """检查配置是否已设置"""
        return cls.API_KEY != 'your-api-key-here' and cls.API_KEY != ''
