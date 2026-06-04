# omnirag/generation/generator.py
from typing import List
from omnirag.pipeline.models import RetrievalResult, GenerationResult
from omnirag.generation.llm import OpenAILLM, DummyLLM
from omnirag.generation.prompt import PromptBuilder
from omnirag.memory.long_term import LongTermMemory
from omnirag.utils.logger import logger


class Generator:
    """生成器：Prompt + LLM + 记忆"""

    def __init__(self, config: dict, embedder=None):
        self.config = config
        self.prompt_builder = PromptBuilder()
        self.memory = None

        # 长期记忆
        if embedder and config["memory"]["long_term_enabled"]:
            self.memory = LongTermMemory(
                embedder=embedder,
                persist_dir=config["memory"]["persist_directory"]
            )
            logger.info("长期记忆已启用")

        # LLM
        llm_config = config["llm"]
        if llm_config.get("api_key"):
            self.llm = OpenAILLM(
                api_key=llm_config["api_key"],
                model=llm_config["model_name"],
                temperature=llm_config["temperature"],
                base_url=llm_config.get("base_url", "")
            )
        else:
            self.llm = DummyLLM()

    def generate(self, query: str, results: List[RetrievalResult],
                 user_id: str = None) -> GenerationResult:
        """生成回答（带记忆）"""
        # 获取用户记忆
        user_context = ""
        if self.memory and user_id:
            memories = self.memory.recall(user_id, query, top_k=3)
            if memories:
                user_context = "用户历史信息：\n" + "\n".join(memories)
                logger.info(f"加载用户记忆: {len(memories)} 条")

        # 构建 Prompt
        prompt = self.prompt_builder.build(query, results, user_context)

        # 调用 LLM
        logger.info(f"生成回答: {query[:30]}...")
        answer = self.llm.generate(prompt, max_tokens=self.config["llm"]["max_tokens"])

        # 保存记忆
        if self.memory and user_id:
            self.memory.save(user_id, f"问: {query}\n答: {answer[:200]}")

        # 组装结果
        sources = []
        for r in results:
            sources.append({
                "source": r.chunk.metadata.get("source", ""),
                "score": round(r.score, 3),
                "content_preview": r.chunk.content[:100]
            })

        return GenerationResult(
            answer=answer,
            sources=sources,
            confidence=results[0].score if results else 0.0
        )