# backend/main.py
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# 1) 启动前加载 backend/.env（必须在 get_llm 调用之前）
load_dotenv(dotenv_path=Path(__file__).with_name(".env"))

from llm_provider import get_llm
from agents.orchestrator import MultiAgentOrchestrator

app = FastAPI(title="SciSciNet Demo API")

# 如需前端本地联调，放开 CORS（按需调整来源）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # 开发期可开放；生产环境请列白名单
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 启动时创建 orchestrator（冷启动校验更容易发现问题）
orchestrator: MultiAgentOrchestrator | None = None


class ChatRequest(BaseModel):
    message: str


@app.on_event("startup")
def on_startup():
    global orchestrator
    try:
        llm = get_llm()  # 读取 OPENAI_API_KEY / OPENAI_MODEL / OPENAI_BASE_URL
        orchestrator = MultiAgentOrchestrator(llm)
    except Exception as e:
        # 把启动异常记在环境变量里，/health 会暴露出来便于排查
        os.environ["APP_STARTUP_ERROR"] = str(e)
        # 也可选择直接抛出让 Uvicorn 失败退出：
        # raise


@app.get("/health")
def health():
    """健康检查 + 关键配置探针（不回显敏感值，仅指示是否存在）"""
    return {
        "ok": "APP_STARTUP_ERROR" not in os.environ,
        "startup_error": os.environ.get("APP_STARTUP_ERROR", ""),
        "has_key": bool(os.getenv("OPENAI_API_KEY")),
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "base_url": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        "data_path": os.getenv("SCISCINET_DATA_PATH", str(Path(__file__).with_name("data"))),
    }


@app.post("/api/chat")
def chat(req: ChatRequest):
    if orchestrator is None:
        # 将启动时的错误一并返回，避免前端只看到 500
        raise HTTPException(
            status_code=500,
            detail=f"Orchestrator not ready: {os.environ.get('APP_STARTUP_ERROR','')}",
        )
    try:
        result = orchestrator.process_query(req.message)
        return result
    except HTTPException:
        raise
    except Exception as e:
        # 统一把内部异常转成 500 JSON，便于前端展示
        raise HTTPException(status_code=500, detail=str(e))
