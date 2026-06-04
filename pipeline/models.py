# omnirag/pipeline/models.py
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import uuid


@dataclass
class Document:
    """原始文档"""
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    doc_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])


@dataclass
class Chunk:
    """文档分块"""
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    chunk_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    doc_id: Optional[str] = None
    chunk_index: int = 0


@dataclass
class RetrievalResult:
    """检索结果"""
    chunk: Chunk
    score: float
    rank: int = 0


@dataclass
class GenerationResult:
    """生成结果"""
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float = 0.0


@dataclass
class QueryRequest:
    """查询请求"""
    question: str
    user_id: Optional[str] = None
    top_k: int = 5


@dataclass
class QueryResponse:
    """查询响应"""
    answer: str
    sources: List[Dict[str, Any]]
    query_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])