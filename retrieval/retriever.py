# omnirag/retrieval/retriever.py
from typing import List
from omnirag.pipeline.models import Chunk, RetrievalResult
from omnirag.indexing.vectorstore import ChromaStore
from omnirag.indexing.embedder import DummyEmbedder
from omnirag.utils.logger import logger


class VectorRetriever:
    """向量检索器"""

    def __init__(self, vectorstore: ChromaStore, embedder):
        self.vectorstore = vectorstore
        self.embedder = embedder

    def retrieve(self, query: str, top_k: int = 5) -> List[RetrievalResult]:
        """检索最相关的文档"""
        # 1. 将查询转为向量
        query_embedding = self.embedder.embed([query])[0]

        # 2. 搜索
        results = self.vectorstore.search(query_embedding, top_k=top_k)

        # 3. 包装成 RetrievalResult
        retrieval_results = []
        for i in range(len(results['documents'][0])):
            doc = results['documents'][0][i]
            metadata = results['metadatas'][0][i]
            distance = results['distances'][0][i]

            chunk = Chunk(
                content=doc,
                metadata=metadata,
                doc_id=metadata.get('doc_id', ''),
                chunk_id=results['ids'][0][i]
            )

            retrieval_results.append(RetrievalResult(
                chunk=chunk,
                score=1 - distance,  # 距离转相似度
                rank=i + 1
            ))

        logger.info(f"检索完成: 查询='{query[:30]}...' → 找到{len(retrieval_results)}条")
        return retrieval_results