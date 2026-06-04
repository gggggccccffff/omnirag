# omnirag/config/settings.py
"""
统一配置管理 - 从 config.yaml 读取
"""
import os
import yaml
from pathlib import Path
from typing import Optional


class ConfigLoader:
    """配置文件加载器"""

    _instance = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self, config_path: str = None) -> dict:
        """加载配置文件"""
        if self._config is not None:
            return self._config

        # 查找配置文件
        if config_path is None:
            # 优先级: 命令行参数 > 项目根目录 > 环境变量
            search_paths = [
                Path.cwd() / "config.yaml",
                Path(__file__).parent.parent.parent / "config.yaml",
                Path(os.environ.get("OMNIRAG_CONFIG", ""))
            ]
            for path in search_paths:
                if path.exists():
                    config_path = str(path)
                    break

        if config_path and Path(config_path).exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f)
            print(f"✅ 已加载配置: {config_path}")
        else:
            print("⚠️ 未找到 config.yaml，使用默认配置")
            self._config = self._default_config()

        # 环境变量覆盖（优先级最高）
        self._apply_env_overrides()

        return self._config

    def _default_config(self) -> dict:
        """默认配置"""
        return {
            "llm": {
                "provider": "openai",
                "model_name": "qwen-plus",
                "api_key": os.environ.get("OPENAI_API_KEY", ""),
                "base_url": os.environ.get("OPENAI_BASE_URL", ""),
                "temperature": 0.0,
                "max_tokens": 2000,
            },
            "embedding": {
                "model_name": "text-embedding-v3",
                "api_key": os.environ.get("OPENAI_API_KEY", ""),
                "base_url": os.environ.get("OPENAI_BASE_URL", ""),
                "batch_size": 100,
            },
            "chunk": {"chunk_size": 1000, "chunk_overlap": 200},
            "retrieval": {"top_k": 5, "similarity_threshold": -1.0, "use_hybrid": False, "use_reranker": False},
            "vectorstore": {"provider": "chroma", "persist_directory": "./data/chroma", "collection_name": "omnirag"},
            "memory": {"short_term_max_turns": 10, "long_term_enabled": True, "persist_directory": "./data/memory"},
            "cache": {"enabled": True, "max_size": 1000, "ttl_seconds": 3600},
            "server": {"host": "0.0.0.0", "port": 8000, "debug": True},
            "documents": {"source_path": "data/test_docs"},
        }

    def _apply_env_overrides(self):
        """环境变量覆盖配置"""
        if os.environ.get("OPENAI_API_KEY"):
            self._config["llm"]["api_key"] = os.environ["OPENAI_API_KEY"]
            self._config["embedding"]["api_key"] = os.environ["OPENAI_API_KEY"]
        if os.environ.get("OPENAI_BASE_URL"):
            self._config["llm"]["base_url"] = os.environ["OPENAI_BASE_URL"]
            self._config["embedding"]["base_url"] = os.environ["OPENAI_BASE_URL"]
        if os.environ.get("OMNIRAG_MODEL"):
            self._config["llm"]["model_name"] = os.environ["OMNIRAG_MODEL"]


# 全局配置实例
config_loader = ConfigLoader()
config = None


def get_config(config_path: str = None) -> dict:
    """获取配置（单例）"""
    global config
    if config is None:
        config = config_loader.load(config_path)
    return config


def reload_config(config_path: str = None):
    """重新加载配置"""
    global config
    config_loader._config = None
    config = config_loader.load(config_path)