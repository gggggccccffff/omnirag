# omnirag/generation/llm.py
import os
from omnirag.utils.logger import logger


class OpenAILLM:
    """大模型调用（OpenAI 兼容接口）"""

    def __init__(self, api_key: str = None, model: str = "qwen-plus",
                 temperature: float = 0.0, base_url: str = None):
        self.model = model
        self.temperature = temperature

        api_key = api_key or os.environ.get("OPENAI_API_KEY")
        base_url = base_url or "https://dashscope.aliyuncs.com/compatible-mode/v1"

        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key, base_url=base_url)
            logger.info(f"LLM 就绪: {model}")
        except ImportError:
            logger.error("请安装 openai: pip install openai")
            raise

    def generate(self, prompt: str, max_tokens: int = 2000) -> str:
        """生成回答"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content


class DummyLLM:
    """测试用LLM"""
    def generate(self, prompt: str, max_tokens: int = 2000) -> str:
        return "【测试回答】基于检索到的文档，我回答了你的问题。"