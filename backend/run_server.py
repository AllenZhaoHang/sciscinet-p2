#!/usr/bin/env python3
"""
Script to run the backend server
- Auto-load .env
- Generate sample data on first run
- Friendly messages for missing deps / missing API key
- Avoid duplicate warnings under uvicorn --reload
"""
import os
import sys
from pathlib import Path

# ---------- Load environment early ----------
try:
    from dotenv import load_dotenv, find_dotenv
    load_dotenv(find_dotenv(), override=False)
except Exception:
    # dotenv 可选，无则忽略（仍可通过外部环境变量传入）
    pass

# ---------- Resolve base dir & PATH ----------
BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)  # 确保相对路径（data/ 等）相对于 backend 目录
sys.path.insert(0, str(BASE_DIR))  # 让 "main:app" 与内部模块可被导入

# ---------- Helpers ----------
def is_reloader_subprocess() -> bool:
    """
    Try to detect uvicorn reload subprocess to avoid duplicate prints.
    Different reloaders set different env flags; we check a union.
    """
    flags = (
        "UVICORN_SUBPROCESS",
        "WATCHFILES_RELOADER",
        "RUN_MAIN",               # werkzeug-style
        "WERKZEUG_RUN_MAIN",
    )
    return any(os.environ.get(k) for k in flags)

def ensure_sample_data():
    data_path = BASE_DIR / "data" / "sample_papers.csv"
    if data_path.exists():
        return
    print("Generating sample data...")
    try:
        from data.sample_data import generate_sample_data, save_sample_data
    except Exception as e:
        print(f"ERROR: failed to import data.sample_data: {e}")
        print("Please ensure data/sample_data.py is available and importable.")
        return
    try:
        df = generate_sample_data(num_papers=2000)
        # 确保 data 目录存在
        data_path.parent.mkdir(parents=True, exist_ok=True)
        save_sample_data(df, str(data_path))
        print(f"Generated {len(df)} sample papers -> {data_path}")
    except Exception as e:
        print(f"ERROR: failed to generate or save sample data: {e}")

def warn_missing_api_key_once():
    # 仅在主进程（非 reload 子进程）下提示
    if not is_reloader_subprocess() and not os.getenv("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY not set in environment variables")
        print("Please set it in a .env file (OPENAI_API_KEY=...) or export it")

# ---------- Main ----------
if __name__ == "__main__":
    # 1) 准备数据（若不存在则自动生成）
    ensure_sample_data()

    # 2) 友好提示缺失的 API Key（只打印一次）
    warn_missing_api_key_once()

    # 3) 运行 uvicorn（带友好缺依赖信息）
    try:
        import uvicorn
    except ImportError:
        raise SystemExit(
            "Missing dependency: uvicorn\n"
            "Fix: pip install \"uvicorn[standard]\""
        )

    # 可通过环境变量覆盖 host/port/reload
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "true").lower() in ("1", "true", "yes")

    # 4) 启动服务
    uvicorn.run("main:app", host=host, port=port, reload=reload)
