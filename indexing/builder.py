# omnirag/indexing/builder.py
from typing import List
from omnirag.pipeline.models import Chunk
from omnirag.utils.logger import logger
from omnirag.indexing.embedder import OpenAIEmbedder, DummyEmbedder
from omnirag.indexing.dashscope_embedder import DashScopeEmbedder
from omnirag.indexing.vectorstore import ChromaStore


class IndexBuilder:
    """索引构建器：嵌入 + 存储"""

    def __init__(self, config: dict):
        self.config = config

        # 判断用哪个嵌入器
        api_key = config["embedding"].get("api_key", "")
        base_url = config["embedding"].get("base_url", "")

        if api_key:
            if "dashscope" in base_url:
                logger.info(f"使用通义千问嵌入: {config['embedding']['model_name']}")
                self.embedder = DashScopeEmbedder(
                    api_key=api_key,
                    model=config["embedding"]["model_name"]
                )
            else:
                logger.info(f"使用 OpenAI 嵌入: {config['embedding']['model_name']}")
                self.embedder = OpenAIEmbedder(
                    api_key=api_key,
                    model=config["embedding"]["model_name"],
                    base_url=base_url
                )
        else:
            logger.info("使用测试嵌入器（无需API）")
            self.embedder = DummyEmbedder(dimension=128)

        # 向量存储
        self.vectorstore = ChromaStore(
            persist_dir=config["vectorstore"]["persist_directory"],
            collection_name=config["vectorstore"]["collection_name"]
        )

    def build(self, chunks: List[Chunk]):
        if not chunks:
            logger.warning("没有分块，跳过索引构建")
            return

        texts = [c.content for c in chunks]
        logger.info(f"开始向量化 {len(texts)} 个文本...")

        embeddings = self.embedder.embed(texts)
        logger.info("向量化完成")

        self.vectorstore.add_chunks(chunks, embeddings)
        logger.info(f"索引构建完成，共 {len(chunks)} 条记录")