# omnirag/indexing/dashscope_embedder.py
import os
from typing import List
from omnirag.utils.logger import logger


class DashScopeEmbedder:
    """通义千问嵌入模型（OpenAI 兼容接口）"""

    def __init__(self, api_key: str = None, model: str = "text-embedding-v3"):
        self.model = model
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
            logger.info(f"嵌入模型就绪: {model}")
        except ImportError:
            logger.error("请安装 openai: pip install openai")
            raise

    def embed(self, texts: List[str]) -> List[List[float]]:
        if isinstance(texts, str):
            texts = [texts]
        all_embeddings = []
        batch_size = 10
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            logger.info(f"向量化: {i+1}-{min(i+batch_size, len(texts))}/{len(texts)}")
            try:
                response = self.client.embeddings.create(model=self.model, input=batch)
                all_embeddings.extend([d.embedding for d in response.data])
            except Exception as e:
                logger.error(f"嵌入失败: {e}")
                raise
        return all_embeddings