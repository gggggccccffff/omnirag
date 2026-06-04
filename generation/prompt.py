# omnirag/generation/prompt.py
from typing import List
from omnirag.pipeline.models import RetrievalResult


class PromptBuilder:
    """Prompt 构建器"""

    def __init__(self):
        self.system_template = """你是一个智能助手。请基于以下参考信息回答用户问题。

要求：
1. 只使用参考信息中的内容回答
2. 如果参考信息不足，明确说"未找到相关信息"
3. 回答简洁清晰，使用中文
4. 如果有用户历史信息，可以结合理解用户意图"""

    def build(self, query: str, results: List[RetrievalResult],
              user_context: str = "") -> str:
        """构建完整的Prompt"""
        # 拼接检索结果
        context_parts = []
        for r in results:
            source = r.chunk.metadata.get('source', '未知来源')
            context_parts.append(f"[来源: {source}]\n{r.chunk.content}")

        context = "\n\n".join(context_parts)

        # 记忆部分
        memory_section = ""
        if user_context:
            memory_section = f"\n{user_context}\n"

        # 组装最终 Prompt
        prompt = f"""{self.system_template}

{memory_section}
参考信息：
{context}

用户问题：{query}

回答："""

        return prompt