"""LLM answer generation from assembled context."""

from app.core.logging.setup import get_logger
from app.services.llm.base import LLMMessage
from app.services.llm.factory import get_llm_provider

logger = get_logger(__name__)


async def generate_answer(system: str, user_prompt: str) -> str:
    llm = get_llm_provider()
    response = await llm.chat(
        [
            LLMMessage(role="system", content=system),
            LLMMessage(role="user", content=user_prompt),
        ],
        temperature=0.2,
        max_tokens=2048,
    )
    logger.info("Generated answer via %s (%s)", response.provider, response.model)
    return response.content
