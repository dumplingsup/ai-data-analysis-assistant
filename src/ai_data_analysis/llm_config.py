"""LLM Configuration for DeepSeek API."""

import os
from typing import Optional
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load environment variables
load_dotenv()


def get_deepseek_config() -> dict:
    """Get DeepSeek API configuration."""
    return {
        "api_key": os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY"),
        "base_url": os.getenv("DEEPSEEK_BASE_URL") or "https://api.deepseek.com",
        "model": os.getenv("DEEPSEEK_MODEL") or "deepseek-chat"
    }


def create_llm(
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 2000,
    **kwargs
) -> ChatOpenAI:
    """
    Create LLM instance with DeepSeek API.

    Args:
        model: Model name (overrides env var if provided)
        temperature: Model temperature
        max_tokens: Max tokens in response
        **kwargs: Additional arguments for ChatOpenAI

    Returns:
        ChatOpenAI instance configured for DeepSeek
    """
    config = get_deepseek_config()

    return ChatOpenAI(
        model=model or config["model"],
        temperature=temperature,
        max_tokens=max_tokens,
        openai_api_key=config["api_key"],
        openai_api_base=config["base_url"],
        **kwargs
    )


def create_sql_llm() -> ChatOpenAI:
    """
    Create LLM instance optimized for SQL generation.
    
    SQL generation needs:
    - Low temperature for precision
    - Higher max_tokens for complex queries
    
    Returns:
        ChatOpenAI instance for SQL generation
    """
    return create_llm(
        temperature=0,  # SQL needs precision
        max_tokens=3000
    )


def create_analysis_llm() -> ChatOpenAI:
    """
    Create LLM instance optimized for data analysis.
    
    Analysis needs:
    - Medium temperature for balanced creativity/accuracy
    - Good max_tokens for detailed insights
    
    Returns:
        ChatOpenAI instance for analysis
    """
    return create_llm(
        temperature=0.7,
        max_tokens=2000
    )
