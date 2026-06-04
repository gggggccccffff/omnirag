# omnirag/utils/registry.py
from typing import Dict, Any


class Registry:
    """通用注册表 - 让组件可替换"""

    def __init__(self, name: str):
        self.name = name
        self._items: Dict[str, Any] = {}

    def register(self, name: str = None):
        """装饰器：注册一个组件"""
        def decorator(obj):
            key = name or obj.__name__
            self._items[key] = obj
            return obj
        return decorator

    def get(self, name: str):
        """获取注册的组件"""
        if name not in self._items:
            available = list(self._items.keys())
            raise KeyError(f"'{name}' 未注册。可用: {available}")
        return self._items[name]

    def list(self):
        return list(self._items.keys())