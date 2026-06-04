# scripts/test_retrieval.py
import sys
import os
# omnirag/retrieval/query_processor.py
import re
from typing import List
from omnirag.utils.logger import logger

# ... 后面代码不变 ...

# 当前文件所在目录: .../omnirag/scripts/
current_file = os.path.abspath(__file__)
scripts_dir = os.path.dirname(current_file)

# omnirag项目的根目录: .../omnirag/  （scripts的上一级）
project_root = os.path.dirname(scripts_dir)

# 把这个目录加入 sys.path
sys.path.insert(0, project_root)

# 验证（运行后看看打印的路径对不对）
print(f"项目根目录: {project_root}")


class QueryProcessor:
    """查询预处理器"""

    def __init__(self):
        pass

    def process(self, query: str) -> str:
        """处理查询：清洗 + 优化"""
        # 1. 去除多余空格
        query = re.sub(r'\s+', ' ', query).strip()

        # 2. 转小写（中文不变）
        # query = query.lower()

        # 3. 去除特殊符号（保留中文标点）
        query = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9，。？?！! ]', '', query)

        logger.info(f"查询处理: '{query}'")
        return query

    def extract_keywords(self, query: str) -> List[str]:
        """提取关键词"""
        # 简单版：按空格和标点分割，取长度>=2的词
        words = re.split(r'[，。？?！!\s]+', query)
        keywords = [w for w in words if len(w) >= 2]
        return keywords