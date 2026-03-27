"""
Redis缓存配置
"""
import redis
import os
from typing import Optional

class RedisCache:
    """Redis缓存服务"""
    
    def __init__(self):
        self.host = os.getenv('REDIS_HOST', 'localhost')
        self.port = int(os.getenv('REDIS_PORT', 6379))
        self.db = int(os.getenv('REDIS_DB', 0))
        self.password = os.getenv('REDIS_PASSWORD', None)
        
        self.pool = redis.ConnectionPool(
            host=self.host,
            port=self.port,
            db=self.db,
            password=self.password,
            decode_responses=True
        )
        self.client = redis.Redis(connection_pool=self.pool)
    
    def get(self, key: str) -> Optional[str]:
        """获取缓存值"""
        return self.client.get(key)
    
    def set(self, key: str, value: str, ttl: int = 3600) -> bool:
        """设置缓存值，ttl单位：秒"""
        return self.client.setex(key, ttl, value)
    
    def delete(self, key: str) -> bool:
        """删除缓存"""
        return self.client.delete(key)
    
    def exists(self, key: str) -> bool:
        """检查缓存是否存在"""
        return self.client.exists(key)
    
    def cache_result(self, key_prefix: str, ttl: int = 3600):
        """缓存装饰器"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                # 生成缓存key
                cache_key = f"{key_prefix}:{str(args)}:{str(sorted(kwargs.items()))}"
                
                # 尝试从缓存获取
                cached = self.get(cache_key)
                if cached:
                    return cached
                
                # 执行函数并缓存结果
                result = func(*args, **kwargs)
                self.set(cache_key, result, ttl)
                return result
            
            return wrapper
        return decorator

# 全局缓存实例
cache = RedisCache()
