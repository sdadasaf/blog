@echo off
title 🚀 xiaobai项目完整启动 (threads池方案)
color 0B

echo ========================================
echo     🚀 xiaobai项目完整启动 (threads池)
echo ========================================
echo.

echo [1] 启动Redis容器...
docker ps | findstr redis >nul
if %errorlevel% neq 0 (
    echo     正在启动Redis...
    docker run -d --name redis -p 6379:6379 redis:alpine
    timeout /t 3 >nul
)
echo ✅ Redis服务就绪

echo [2] 启动Celery Worker (threads池)...
start cmd /k "cd /d D:\Desktop\one\xiaobai && title 🐰 Celery Worker (threads) && call conda activate xiaobai && uv run celery -A config.celery_app.c_app worker --loglevel=info -P threads --concurrency=12"

echo [3] 等待Worker启动...
timeout /t 5 >nul

echo [4] 启动FastAPI应用...
start cmd /k "cd /d D:\Desktop\one\xiaobai && title 🌐 FastAPI && call conda activate xiaobai && uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo [5] 等待API启动...
timeout /t 3 >nul

echo [6] 检查邮件队列状态...
start cmd /k "cd /d D:\Desktop\one\xiaobai && title 📊 邮件队列监控 && call conda activate xiaobai && uv run python -c "
echo import redis
echo try:
echo     r = redis.Redis(host='localhost', port=6379, db=1)
echo     count = r.llen('celery')
echo     if count ^> 0:
echo         print(f'📊 队列中有 {count} 个邮件任务')
echo         print('启动Worker后会自动处理...')
echo     else:
echo         print('✅ 邮件队列为空')
echo except Exception as e:
echo     print(f'❌ 检查失败: {e}')
echo ""

echo.
echo ✅ 所有服务已启动！
echo.
echo 🌐 FastAPI: http://localhost:8000
echo 📊 API文档: http://localhost:8000/docs
echo 🐰 Celery: 查看Worker窗口 (threads池)
echo.
echo 📧 积压的邮件会自动发送，请检查收件箱
echo.
echo 按任意键打开浏览器...
pause >nul

start http://localhost:8000
start http://localhost:8000/docs