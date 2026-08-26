"""
services/llm_service.py — Abstraction layer over LLM providers.
Supports OpenAI, Google Gemini, and Anthropic.
Swap provider by changing LLM_PROVIDER in .env.
"""
import json
import logging
from typing import Any, Optional, Union
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
try:
    from langchain_core.language_models.chat_models import BaseChatModel
except ImportError:
    from langchain_core.language_models import BaseChatModel

from backend.config import settings

logger = logging.getLogger(__name__)


def _build_llm() -> BaseChatModel:
    """Factory: build the appropriate LangChain LLM based on config."""
    provider = settings.LLM_PROVIDER.lower()

    if provider in ("openai", "local"):
        kwargs: dict[str, Any] = {
            "model": settings.LLM_MODEL,
            "temperature": settings.LLM_TEMPERATURE,
            "max_tokens": settings.LLM_MAX_TOKENS,
            "api_key": settings.LLM_API_KEY or "no-key",
        }
        if settings.LLM_BASE_URL:
            kwargs["base_url"] = settings.LLM_BASE_URL
        return ChatOpenAI(**kwargs)

    elif provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI  # type: ignore
        return ChatGoogleGenerativeAI(
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            google_api_key=settings.LLM_API_KEY,
        )

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic  # type: ignore
        return ChatAnthropic(
            model_name=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            anthropic_api_key=settings.LLM_API_KEY,
        )

    else:
        raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")


# Singleton instance (lazy-initialized)
_llm_instance: Optional[BaseChatModel] = None


def get_llm() -> BaseChatModel:
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = _build_llm()
    return _llm_instance


def _extract_text(content: Any) -> str:
    """
    Normalize LLM response content to a plain string.

    Different providers/versions return different types:
    - OpenAI / most providers: str
    - Google Gemini (newer langchain-google-genai): list of content parts
      e.g. [{'type': 'text', 'text': '...'}, ...]
      or   ['some text', ...]
    """
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict):
                # Standard content block: {'type': 'text', 'text': '...'}
                parts.append(part.get("text", ""))
            else:
                parts.append(str(part))
        return "".join(parts)
    # Fallback for unexpected types
    return str(content)


def call_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Simple wrapper: call the LLM with a system + user prompt.
    Returns the raw string response, always as a plain str.
    """
    llm = get_llm()
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ]
    try:
        response = llm.invoke(messages)
        return _extract_text(response.content)  # type: ignore[union-attr]
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        raise


def call_llm_json(system_prompt: str, user_prompt: str) -> dict:
    """
    Call the LLM and parse the response as JSON.
    Strips markdown fences if present.
    """
    raw = call_llm(system_prompt, user_prompt)
    # Strip ```json ... ``` fences
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1]) if len(lines) > 2 else text
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        logger.warning(f"Failed to parse LLM JSON response: {e}\nRaw:\n{raw[:500]}")
        # Return a best-effort extraction
        return {"raw_response": raw, "_parse_error": str(e)}

