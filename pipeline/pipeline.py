# omnirag/pipeline/pipeline.py
from typing import List
from omnirag.pipeline.models import Chunk
from omnirag.pipeline.multi_loader import MultiLoader
from omnirag.pipeline.splitter import RecursiveSplitter
from omnirag.utils.logger import logger


class DataPipeline:
    """数据处理管线：加载 → 分块"""

    def __init__(self, config: dict):
        self.config = config
        self.loader = MultiLoader()
        self.splitter = RecursiveSplitter(
            chunk_size=config["chunk"]["chunk_size"],
            chunk_overlap=config["chunk"]["chunk_overlap"]
        )

    def run(self, source: str) -> List[Chunk]:
        logger.info(f"开始处理: {source}")
        documents = self.loader.load(source)
        if not documents:
            logger.warning("未加载到任何文档")
            return []
        chunks = self.splitter.split(documents)
        logger.info(f"处理完成: {len(chunks)} 个分块")
        return chunks