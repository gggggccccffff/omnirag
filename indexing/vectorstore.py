# omnirag/indexing/vectorstore.py
from typing import List, Optional
import os

from omnirag.pipeline.models import Chunk
from omnirag.utils.logger import logger


class ChromaStore:
    """Chroma 向量存储"""

    def __init__(self, persist_dir: str = "./data/chroma", collection_name: str = "omnirag"):
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        self.store = None

        try:
            import chromadb
            self.client = chromadb.PersistentClient(path=persist_dir)
        except ImportError:
            logger.error("请安装 chromadb: pip install chromadb")
            raise

    def add_chunks(self, chunks: List[Chunk], embeddings: List[List[float]]):
        """批量添加向量和文档"""
        # 获取或创建集合
        try:
            self.store = self.client.get_collection(self.collection_name)
        except Exception:
            self.store = self.client.create_collection(self.collection_name)

        # 准备数据
        ids = [c.chunk_id for c in chunks]
        documents = [c.content for c in chunks]
        metadatas = [c.metadata for c in chunks]

        # 分批添加
        batch_size = 200
        for i in range(0, len(ids), batch_size):
            self.store.add(
                ids=ids[i:i + batch_size],
                embeddings=embeddings[i:i + batch_size],
                documents=documents[i:i + batch_size],
                metadatas=metadatas[i:i + batch_size]
            )

        logger.info(f"已存储 {len(ids)} 条向量到 {self.collection_name}")

    def search(self, query_embedding: List[float], top_k: int = 5) -> dict:
        """搜索最相似的文档"""
        if self.store is None:
            self.store = self.client.get_collection(self.collection_name)

        results = self.store.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )

        return results

    def count(self) -> int:
        """返回存储的文档数"""
        if self.store is None:
            try:
                self.store = self.client.get_collection(self.collection_name)
            except Exception:
                return 0
        return self.store.count()

    def clear(self):
        """清空集合"""
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"已清空集合: {self.collection_name}")
        except Exception:
            pass