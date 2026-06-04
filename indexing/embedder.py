# omnirag/indexing/embedder.py
from typing import List
from omnirag.utils.logger import logger


class OpenAIEmbedder:
    """OpenAI 嵌入模型"""

    def __init__(self, api_key: str = None, model: str = "text-embedding-3-small",
                 base_url: str = None):
        self.model = model

        api_key = api_key or os.environ.get("OPENAI_API_KEY")
        base_url = base_url or os.environ.get("OPENAI_BASE_URL")

        try:
            from openai import OpenAI
            if base_url:
                self.client = OpenAI(api_key=api_key, base_url=base_url)
            else:
                self.client = OpenAI(api_key=api_key)
        except ImportError:
            logger.error("请安装 openai: pip install openai")
            raise

    def embed(self, texts: List[str]) -> List[List[float]]:
        """批量生成向量"""
        if isinstance(texts, str):
            texts = [texts]

        # 分批处理
        all_embeddings = []
        batch_size = 100

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            logger.info(f"向量化: {i+1}-{i+len(batch)}/{len(texts)}")

            response = self.client.embeddings.create(
                model=self.model,
                input=batch
            )
            all_embeddings.extend([d.embedding for d in response.data])

        return all_embeddings


class DummyEmbedder:
    """测试用嵌入器，不调用API"""

    def __init__(self, dimension: int = 128):
        self.dimension = dimension

    def embed(self, texts: List[str]) -> List[List[float]]:
        """返回随机向量（仅供测试）"""
        import random
        random.seed(42)

        if isinstance(texts, str):
            texts = [texts]

        logger.info(f"使用测试嵌入器，维度={self.dimension}")
        return [
            [random.random() for _ in range(self.dimension)]
            for _ in texts
        ]