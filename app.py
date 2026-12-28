"""
FastAPI 封装 RAG 服务
接口：POST /ask
日志：每次检索记录到 logs/retrieval.log
"""

import json
import logging
import os
import time
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from rag_core import init_rag, ask

# ========== 日志配置 ==========
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "retrieval.log"

# 创建检索专用 logger
retrieval_logger = logging.getLogger("retrieval")
retrieval_logger.setLevel(logging.INFO)

# 文件处理器：每条日志一行 JSON，方便后续分析
file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
file_handler.setFormatter(logging.Formatter("%(message)s"))
retrieval_logger.addHandler(file_handler)

# 控制台处理器：方便调试时直接看
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter("%(asctime)s - %(message)s"))
retrieval_logger.addHandler(console_handler)


# ========== FastAPI 应用 ==========
app = FastAPI(title="RAG Service", version="1.0")


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str
    sources: list[str]
    scores: list[float]
    latency_ms: float


@app.on_event("startup")
def startup():
    """服务启动时初始化 RAG（建库、加载模型）"""
    print("正在初始化 RAG...")
    init_rag()
    print("RAG 初始化完成")


@app.post("/ask", response_model=AskResponse)
def ask_endpoint(req: AskRequest):
    """
    问答接口。
    每次调用都会记录检索日志：问题、检索到的块数、分数、耗时。
    """
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="问题不能为空")

    start = time.perf_counter()

    try:
        result = ask(req.question)
    except Exception as e:
        retrieval_logger.error(json.dumps({
            "timestamp": datetime.now().isoformat(),
            "question": req.question,
            "error": str(e),
        }, ensure_ascii=False))
        raise HTTPException(status_code=500, detail=f"RAG 调用失败: {str(e)}")

    latency_ms = (time.perf_counter() - start) * 1000

    # 记录检索日志（核心可观测性）
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "question": req.question,
        "num_sources": len(result["sources"]),
        "scores": result["scores"],
        "latency_ms": round(latency_ms, 2),
        "answer_preview": result["answer"][:100],
    }
    retrieval_logger.info(json.dumps(log_entry, ensure_ascii=False))

    return AskResponse(
        answer=result["answer"],
        sources=result["sources"],
        scores=result["scores"],
        latency_ms=round(latency_ms, 2),
    )


@app.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}