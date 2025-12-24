# 文件路径: main.py
# 文件名: main.py
# 创建时间: 2025-12-18 23:30:00
# 修改时间: 2025-12-25 19:15:00
# 作者: xiaobai-dev
# 文件版本: v5.0.3 (修复: 解决 StaticFiles 挂载时目录不存在导致的启动崩溃)

"""
项目主入口文件

为什么: 作为整个 FastAPI 应用的启动入口，需要统一管理应用生命周期、路由挂载和服务器启动
做什么: 创建 FastAPI 实例，接入 lifespan 生命周期管理，挂载中间件、静态文件、路由
如何做:
  - 执行结果: 项目启动前强制创建静态目录，防止 StaticFiles 报错；集成 AgnoClient 异步路由
  - 修改内容: v5.0.3 在 app.mount 之前添加 os.makedirs 检查；路由全面异步化
"""

import os
from typing import Dict, Any
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import text

from logger import system_logger  # 统一使用 system_logger 进行日志记录
from config import settings
from config.database import get_db
from config.redis_db import get_redis
from core.lifespan import lifespan

# [新增] 导入封装好的 Agno 客户端单例
# 为什么: 避免在每个请求中重复建立连接，复用底层连接池，并统一管理认证
from config.agno_client import agno_client

# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.project_name,
    description="AI 驱动的智能备考系统 - 小白上岸",
    version="0.1.0",
    lifespan=lifespan,  # 接入生命周期管理 (包含 AgnoClient 的启动与关闭)
    docs_url="/docs" if settings.debug else None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.debug else None
)

# =============================================================================
# 中间件配置
# =============================================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================================================================
# 静态文件挂载 (修复点)
# =============================================================================

# 为什么: StaticFiles 在初始化时会立即检查目录是否存在，若不存在会抛出 RuntimeError
# 做什么: 在挂载前检查并创建必要的目录
# 如何做: 使用 os.makedirs(exist_ok=True) 确保目录就绪
try:
    if not os.path.exists(settings.paths.static_dir):
        os.makedirs(settings.paths.static_dir, exist_ok=True)
        # 注意: 此时 logger 可能尚未完全初始化，仅在 debug 模式下尝试记录或忽略

    if not os.path.exists(settings.paths.upload_dir):
        os.makedirs(settings.paths.upload_dir, exist_ok=True)

except Exception as e:
    # 极端情况下（如权限不足），打印错误但尝试继续，让 StaticFiles 抛出更具体的错
    print(f"创建静态目录失败: {e}")

# 挂载静态资源和上传目录
app.mount("/static", StaticFiles(directory=settings.paths.static_dir), name="static")
app.mount("/uploads", StaticFiles(directory=settings.paths.upload_dir), name="uploads")


# =============================================================================
# 路由定义
# =============================================================================

@app.get("/health", tags=["系统"])
async def health_check(
        redis: Redis = Depends(get_redis),
        db_session: AsyncSession = Depends(get_db)
):
    """
    系统健康检查
    检查 Redis 和 PostgreSQL 连接状态
    """
    try:
        await redis.ping()
        await db_session.execute(text("SELECT 1"))
        return {"status": "healthy", "components": {"redis": "ok", "postgres": "ok"}}
    except Exception as e:
        system_logger.error(f"健康检查失败: {e}")
        return {"status": "unhealthy", "error": str(e)}


# [重构] 创建 Agno 任务 - 使用异步和单例客户端
@app.post("/create-task", tags=["Agno Agent"])
async def create_task(task_data: Dict[str, Any]):
    """
    通过 AgnoClient 创建任务

    - 使用 async/await 非阻塞调用
    - 自动处理认证和 HTTP 异常
    """
    # 直接使用封装好的 agno_client，它会自动处理认证和错误
    result = await agno_client.create_task(task_data)
    return {"status": "任务已创建", "task_id": result.get("id"), "data": result}


# [重构] 查询 Agno Agent 状态 - 使用异步和单例客户端
@app.get("/agents/{agent_id}", tags=["Agno Agent"])
async def get_agent_status(agent_id: str):
    """
    通过 AgnoClient 获取 Agent 状态
    """
    result = await agno_client.get_agent_status(agent_id)
    return {"agent_id": agent_id, "status": result}


# -----------------------------------------------------------------------------
# 启动入口
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    # 为什么: 本地调试入口，生产环境建议使用 gunicorn + uvicorn worker
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info",
        workers=1 if settings.debug else settings.server.workers
    )