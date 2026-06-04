# omnirag/pipeline/ocr_tool.py
import os
import io
from omnirag.utils.logger import logger


class OCRTool:
    """OCR 识别工具（使用 EasyOCR）"""

    _instance = None
    _ocr = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _init_ocr(self):
        if self._ocr is None:
            try:
                import easyocr
                logger.info("正在加载 OCR 模型（首次较慢，约1-2分钟）...")
                self._ocr = easyocr.Reader(['ch_sim', 'en'], gpu=False)
                logger.info("OCR 模型加载完成")
            except ImportError:
                logger.error("请安装 easyocr: pip install easyocr")
                raise
        return self._ocr

    def image_to_text(self, image_bytes: bytes) -> str:
        try:
            from PIL import Image
            ocr = self._init_ocr()

            img = Image.open(io.BytesIO(image_bytes))

            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                img.save(tmp.name)
                temp_path = tmp.name

            result = ocr.readtext(temp_path)

            try:
                os.unlink(temp_path)
            except Exception:
                pass

            texts = [text for _, text, conf in result if conf > 0.5]
            return "\n".join(texts)

        except Exception as e:
            logger.warning(f"OCR 识别失败: {e}")
            return ""