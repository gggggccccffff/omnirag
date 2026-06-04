# omnirag/pipeline/multi_loader.py
from pathlib import Path
from typing import List
from omnirag.pipeline.models import Document
from omnirag.utils.logger import logger


class MultiLoader:
    """多格式文档加载器：支持 PDF/Word/HTML/TXT/MD"""

    def __init__(self):
        self.loaders = {
            '.txt': self._load_text,
            '.md': self._load_text,
            '.py': self._load_text,
            '.json': self._load_text,
            '.yaml': self._load_text,
            '.yml': self._load_text,
            '.csv': self._load_text,
            '.pdf': self._load_pdf,
            '.docx': self._load_docx,
            '.doc': self._load_docx,
            '.html': self._load_html,
            '.htm': self._load_html,
        }

    def load(self, source: str) -> List[Document]:
        path = Path(source)
        if not path.exists():
            raise FileNotFoundError(f"路径不存在: {source}")
        if path.is_file():
            return self._load_file(path)
        documents = []
        for f in path.rglob("*"):
            if f.suffix.lower() in self.loaders:
                docs = self._load_file(f)
                documents.extend(docs)
        logger.info(f"多格式加载完成: {len(documents)} 个文档")
        return documents

    def _load_file(self, path: Path) -> List[Document]:
        suffix = path.suffix.lower()
        loader = self.loaders.get(suffix)
        if not loader:
            return []
        try:
            return loader(path)
        except Exception as e:
            logger.warning(f"加载失败 {path.name}: {e}")
            return []

    def _load_text(self, path: Path) -> List[Document]:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(path, 'r', encoding='gbk') as f:
                content = f.read()
        if not content.strip():
            return []
        return [Document(content=content, metadata=self._meta(path))]

    def _load_pdf(self, path: Path) -> List[Document]:
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            parts = [page.extract_text() for page in reader.pages if page.extract_text()]
            content = "\n".join(parts)
            if not content.strip():
                return []
            return [Document(content=content, metadata={**self._meta(path), "pages": len(reader.pages)})]
        except Exception as e:
            logger.error(f"PDF解析失败 {path.name}: {e}")
            return []

    def _load_docx(self, path: Path) -> List[Document]:
        try:
            from docx import Document as DocxDocument
            doc = DocxDocument(str(path))
            parts = [para.text for para in doc.paragraphs if para.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join([cell.text for cell in row.cells])
                    if row_text.strip():
                        parts.append(row_text)
            content = "\n".join(parts)
            if not content.strip():
                return []
            return [Document(content=content, metadata=self._meta(path))]
        except Exception as e:
            logger.error(f"Word解析失败 {path.name}: {e}")
            return []

    def _load_html(self, path: Path) -> List[Document]:
        try:
            from bs4 import BeautifulSoup
            with open(path, 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f.read(), 'lxml')
            for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
                tag.decompose()
            content = soup.get_text()
            lines = [line.strip() for line in content.splitlines() if line.strip()]
            content = "\n".join(lines)
            if not content.strip():
                return []
            return [Document(content=content, metadata=self._meta(path))]
        except Exception as e:
            logger.error(f"HTML解析失败 {path.name}: {e}")
            return []

    def _meta(self, path: Path) -> dict:
        return {
            "source": str(path),
            "filename": path.name,
            "file_type": path.suffix,
        }