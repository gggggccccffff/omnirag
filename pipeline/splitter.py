# omnirag/pipeline/splitter.py
from typing import List

from .models import Document, Chunk
from ..utils.logger import logger


class RecursiveSplitter:
    """递归文本分块器"""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        # 分隔符优先级：从大到小
        self.separators = ["\n\n", "\n", "。", ".", "；", ";", "，", ",", " ", ""]

    def split(self, documents: List[Document]) -> List[Chunk]:
        """分块"""
        all_chunks = []
        for doc in documents:
            chunks = self._split_text(doc)
            all_chunks.extend(chunks)

        logger.info(f"分块完成: {len(documents)} 文档 -> {len(all_chunks)} 分块")
        return all_chunks

    def _split_text(self, doc: Document) -> List[Chunk]:
        """对单个文档分块"""
        text = doc.content

        # 如果文本长度不超过chunk_size，直接返回
        if len(text) <= self.chunk_size:
            return [Chunk(
                content=text,
                metadata=doc.metadata,
                doc_id=doc.doc_id,
                chunk_index=0
            )]

        # 找到可用的分隔符
        separator = None
        for sep in self.separators:
            if sep and sep in text:
                separator = sep
                break

        # 如果没找到分隔符，强制切分
        if separator is None:
            return self._force_split(doc)

        # 按分隔符切分
        parts = text.split(separator)
        chunks = []
        current = ""
        chunk_index = 0

        for part in parts:
            # 加上分隔符
            piece = part + separator

            if len(current) + len(piece) <= self.chunk_size:
                current += piece
            else:
                if current.strip():
                    chunks.append(self._make_chunk(current, doc, chunk_index))
                    chunk_index += 1

                # 重叠部分
                if self.chunk_overlap > 0 and current:
                    overlap = current[-self.chunk_overlap:]
                    current = overlap + piece
                else:
                    current = piece

        # 最后一块
        if current.strip():
            chunks.append(self._make_chunk(current, doc, chunk_index))

        return chunks

    def _force_split(self, doc: Document) -> List[Chunk]:
        """强制按字符数切分"""
        text = doc.content
        chunks = []
        for i in range(0, len(text), self.chunk_size - self.chunk_overlap):
            chunk_text = text[i:i + self.chunk_size]
            chunks.append(Chunk(
                content=chunk_text,
                metadata=doc.metadata,
                doc_id=doc.doc_id,
                chunk_index=i // (self.chunk_size - self.chunk_overlap)
            ))
        return chunks

    def _make_chunk(self, text: str, doc: Document, index: int) -> Chunk:
        return Chunk(
            content=text.strip(),
            metadata={**doc.metadata, "chunk_index": index},
            doc_id=doc.doc_id,
            chunk_index=index
        )