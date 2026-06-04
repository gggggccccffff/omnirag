# omnirag/utils/cache.py
import hashlib
import time
from typing import Optional, Dict, Any
from omnirag.utils.logger import logger


class SimpleCache:
    """简单内存缓存，带过期时间"""

    def __init__(self, max_size: int = 1000, ttl_seconds: int = 3600):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds  # 默认1小时过期

    def _make_key(self, query: str) -> str:
        """生成缓存键"""
        return hashlib.md5(query.encode('utf-8')).hexdigest()

    def get(self, query: str) -> Optional[Dict]:
        """获取缓存"""
        key = self._make_key(query)
        if key in self.cache:
            item = self.cache[key]
            # 检查是否过期
            if time.time() - item['timestamp'] < self.ttl_seconds:
                logger.info(f"缓存命中: {query[:30]}...")
                return item['data']
            else:
                del self.cache[key]
        return None

    def set(self, query: str, data: Dict):
        """设置缓存"""
        key = self._make_key(query)

        # 超出大小限制，删除最旧的
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k]['timestamp'])
            del self.cache[oldest_key]

        self.cache[key] = {
            'data': data,
            'timestamp': time.time()
        }
        logger.info(f"缓存已存储: {query[:30]}...")

    def clear(self):
        """清空缓存"""
        self.cache.clear()
        logger.info("缓存已清空")

    def stats(self) -> Dict:
        """缓存统计"""
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "ttl_seconds": self.ttl_seconds
        }