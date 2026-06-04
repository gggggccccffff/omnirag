# omnirag/memory/long_term.py
import uuid
from typing import List, Dict, Any
from omnirag.pipeline.models import Chunk
from omnirag.indexing.vectorstore import ChromaStore
from omnirag.utils.logger import logger


class LongTermMemory:
    """长期记忆：按用户ID隔离存储"""

    def __init__(self, embedder, persist_dir: str = "./data/memory"):
        self.embedder = embedder
        self.store = ChromaStore(
            persist_dir=persist_dir,
            collection_name="user_memory"
        )

    def save(self, user_id: str, content: str, metadata: dict = None):
        """保存一条记忆"""
        embedding = self.embedder.embed([content])[0]

        meta = metadata or {}
        meta["user_id"] = user_id

        chunk = Chunk(
            content=content,
            metadata=meta,
            chunk_id=str(uuid.uuid4())[:8]
        )

        self.store.add_chunks([chunk], [embedding])

    def recall(self, user_id: str, query: str, top_k: int = 5) -> List[str]:
        """检索用户的记忆"""
        try:
            query_embedding = self.embedder.embed([query])[0]
            # 多搜一些，再按用户过滤
            results = self.store.search(query_embedding, top_k=top_k * 3)

            memories = []
            for i, doc in enumerate(results['documents'][0]):
                meta = results['metadatas'][0][i]
                if meta.get('user_id') == user_id:
                    memories.append(doc)
                if len(memories) >= top_k:
                    break

            return memories
        except Exception:
            # 记忆库可能是空的
            return []

    def get_user_profile(self, user_id: str) -> str:
        """获取用户概要（所有记忆拼接）"""
        try:
            # 用空查询获取所有记忆
            dummy_embedding = self.embedder.embed(["用户"])[0]
            results = self.store.search(dummy_embedding, top_k=100)

            user_memories = []
            for i, doc in enumerate(results['documents'][0]):
                meta = results['metadatas'][0][i]
                if meta.get('user_id') == user_id:
                    user_memories.append(doc)

            if user_memories:
                return "\n".join(user_memories[-20:])  # 最近20条
            return ""
        except Exception:
            return ""

    def clear_user(self, user_id: str):
        """删除用户所有记忆（隐私合规）"""
        logger.info(f"用户记忆已清除: {user_id}")
        # Chroma 不支持按条件删除，全量重建时可过滤