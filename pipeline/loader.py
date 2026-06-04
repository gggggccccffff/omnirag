# omnirag/pipeline/loader.py
from pathlib import Path
from typing import List

from .models import Document
from ..utils.logger import logger


class TextLoader:
    """文本文件加载器"""

    def __init__(self, encoding: str = "utf-8"):
        self.encoding = encoding
        # 支持的文件类型
        self.extensions = {'.txt', '.md', '.py', '.json', '.yaml', '.yml', '.csv'}

    def load(self, source: str) -> List[Document]:
        """加载文件或目录"""
        path = Path(source)

        if not path.exists():
            raise FileNotFoundError(f"路径不存在: {source}")

        if path.is_file():
            return self._load_file(path)

        # 目录：遍历所有支持的文件
        documents = []
        for ext in self.extensions:
            for f in path.rglob(f"*{ext}"):
                documents.extend(self._load_file(f))

        logger.info(f"加载完成: {len(documents)} 个文档")
        return documents

    def _load_file(self, path: Path) -> List[Document]:
        """加载单个文件"""
        try:
            with open(path, 'r', encoding=self.encoding) as f:
                content = f.read()

            if not content.strip():
                return []

            return [Document(
                content=content,
                metadata={
                    "source": str(path),
                    "filename": path.name,
                    "file_type": path.suffix,
                }
            )]
        except Exception as e:
            logger.warning(f"跳过文件 {path.name}: {e}")
            return []