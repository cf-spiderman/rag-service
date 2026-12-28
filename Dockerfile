FROM python:3.11-slim

WORKDIR /app

# 先装依赖，利用 Docker 缓存层
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 再复制代码和数据
COPY app.py rag_core.py ./
COPY my_knowledge.txt ./

# 创建日志目录
RUN mkdir -p logs

# 暴露端口
EXPOSE 8000

# 启动 FastAPI（生产环境可用 gunicorn，这里用 uvicorn 足够）
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]