# omnirag/gateway/api.py
"""
OmniRAG API 服务
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import time
import uuid
import os

from omnirag.config.settings import get_config
from omnirag.pipeline.pipeline import DataPipeline
from omnirag.indexing.builder import IndexBuilder
from omnirag.retrieval.retriever import VectorRetriever
from omnirag.retrieval.query_processor import QueryProcessor
from omnirag.generation.generator import Generator
from omnirag.utils.cache import SimpleCache

# ========== 加载配置 ==========
config = get_config()

# ========== 数据模型 ==========

class AskRequest(BaseModel):
    question: str
    user_id: Optional[str] = None
    top_k: int = 5

class AskResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float
    processing_time: float
    query_id: str

class IngestRequest(BaseModel):
    source_path: str

class IngestResponse(BaseModel):
    message: str
    document_count: int
    chunk_count: int

# ========== 初始化应用 ==========

app = FastAPI(
    title="OmniRAG API",
    description="通用RAG框架 - 知识问答接口",
    version="0.1.0"
)

GATEWAY_DIR = os.path.dirname(os.path.abspath(__file__))

# 全局组件
pipeline = DataPipeline(config)
indexer = None
retriever = None
generator = None
query_processor = QueryProcessor()
cache = SimpleCache(
    max_size=config["cache"]["max_size"],
    ttl_seconds=config["cache"]["ttl_seconds"]
) if config["cache"]["enabled"] else None

@app.on_event("startup")
async def startup():
    """服务启动时初始化"""
    global indexer, retriever, generator

    indexer = IndexBuilder(config)
    retriever = VectorRetriever(
        vectorstore=indexer.vectorstore,
        embedder=indexer.embedder
    )
    generator = Generator(config, embedder=indexer.embedder)
    print("🚀 OmniRAG API 启动完成")


# ========== 接口 ==========

@app.get("/")
async def root():
    return {
        "name": "OmniRAG API",
        "version": "0.1.0",
        "status": "running",
        "model": config["llm"]["model_name"],
        "memory": config["memory"]["long_term_enabled"]
    }

@app.get("/chat", response_class=HTMLResponse)
async def chat_page():
    """返回聊天页面"""
    chat_path = os.path.join(GATEWAY_DIR, "chat.html")
    if os.path.exists(chat_path):
        with open(chat_path, 'r', encoding='utf-8') as f:
            return f.read()
    return HTMLResponse(content="<h1>chat.html 未找到</h1>", status_code=404)

@app.post("/ingest", response_model=IngestResponse)
async def ingest(request: IngestRequest):
    """摄入文档，构建知识库"""
    try:
        # 如果没传路径，用配置文件里的默认路径
        source_path = request.source_path or config["documents"]["source_path"]

        chunks = pipeline.run(source_path)

        if not chunks:
            return IngestResponse(
                message="未找到文档",
                document_count=0,
                chunk_count=0
            )

        indexer.build(chunks)

        return IngestResponse(
            message="文档摄入完成",
            document_count=len(set(c.doc_id for c in chunks)),
            chunk_count=len(chunks)
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest):
    """问答接口（带缓存 + 记忆）"""
    # 检查知识库是否为空
    try:
        indexer.vectorstore.store = indexer.vectorstore.client.get_collection(
            config["vectorstore"]["collection_name"]
        )
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="知识库为空，请先调用 /ingest 导入文档"
        )

    # 查缓存
    if cache:
        cached = cache.get(request.question)
        if cached:
            return AskResponse(**cached)

    start_time = time.time()
    query_id = str(uuid.uuid4())[:8]

    try:
        # 1. 查询处理
        processed_query = query_processor.process(request.question)

        # 2. 检索
        results = retriever.retrieve(processed_query, top_k=request.top_k)

        if not results:
            response = AskResponse(
                answer="未找到相关信息",
                sources=[],
                confidence=0.0,
                processing_time=(time.time() - start_time) * 1000,
                query_id=query_id
            )
            if cache:
                cache.set(request.question, response.model_dump())
            return response

        # 3. 生成回答
        result = generator.generate(request.question, results, user_id=request.user_id)

        processing_time = (time.time() - start_time) * 1000

        response = AskResponse(
            answer=result.answer,
            sources=result.sources,
            confidence=result.confidence,
            processing_time=round(processing_time, 2),
            query_id=query_id
        )

        # 存缓存
        if cache:
            cache.set(request.question, response.model_dump())

        return response

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    """健康检查"""
    chunk_count = 0
    if indexer:
        try:
            chunk_count = indexer.vectorstore.count()
        except Exception:
            pass

    return {
        "status": "healthy",
        "chunks": chunk_count,
        "model": config["llm"]["model_name"],
        "memory_enabled": config["memory"]["long_term_enabled"]
    }

@app.post("/cache/clear")
async def clear_cache():
    """清空缓存"""
    if cache:
        cache.clear()
        return {"message": "缓存已清空"}
    return {"message": "缓存未启用"}

@app.get("/cache/stats")
async def cache_stats():
    """缓存统计"""
    if cache:
        return cache.stats()
    return {"message": "缓存未启用"}

@app.get("/config")
async def view_config():
    """查看当前配置（隐藏敏感信息）"""
    safe_config = config.copy()
    if "llm" in safe_config:
        safe_config["llm"]["api_key"] = safe_config["llm"].get("api_key", "")[:10] + "****"
    if "embedding" in safe_config:
        safe_config["embedding"]["api_key"] = safe_config["embedding"].get("api_key", "")[:10] + "****"
    return safe_config