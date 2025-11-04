# backend/llm_provider.py
import os
from langchain_openai import ChatOpenAI

def get_llm():
    """
    统一创建 LLM：
    - 模型默认 gpt-4o-mini（可用、便宜）
    - 可用 OPENAI_MODEL 覆盖，例如 gpt-4o
    - 必须设置 OPENAI_API_KEY
    - 可选 OPENAI_BASE_URL（代理/Azure 兼容）
    """
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")

    base_url = os.getenv("OPENAI_BASE_URL")
    kwargs = dict(model=model, temperature=0, api_key=api_key)
    if base_url:
        kwargs["base_url"] = base_url
    return ChatOpenAI(**kwargs)
