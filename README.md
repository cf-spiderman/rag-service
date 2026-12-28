# RAG 知识库问答服务

一个基于 LangChain + Chroma + FastAPI 的 RAG 问答系统，支持文档检索、问题测试和日志可观测。

## 架构

```mermaid
flowchart LR
    A["用户提问"] --> B["FastAPI /ask"]
    B --> C["Chroma 向量检索"]
    C --> D["Top-K 文档块"]
    D --> E["Prompt 拼接"]
    E --> F["通义千问 qwen-plus"]
    F --> G["回答 + 来源"]
    B --> H["retrieval.log"]
```

## 快速开始

### 本地虚拟环境运行

**1. 创建并激活虚拟环境**

```bash
python -m venv .venv
source .venv/bin/activate
```

**2. 安装依赖**

```bash
pip install -r requirements.txt
```

**3. 启动服务**

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

**4. 测试（另开一个终端）**

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "报销逾期了怎么办？"}'
```

### Docker 运行

**1. 构建镜像**

```bash
docker build -t rag-service .
```

**2. 启动容器**

```bash
sudo -E docker run -p 8000:8000 -e DASHSCOPE_API_KEY rag-service
```

**3. 测试（另开一个终端）**

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "远程办公日市内交通能报销吗？"}'
```

**4. 查看容器 ID**

```bash
sudo docker ps
```

**5. 查看容器日志**

```bash
sudo docker logs <container_id>
```

**6. 查看检索日志**

```bash
sudo docker exec <container_id> cat /app/logs/retrieval.log
```

详细演示见 [docs/demo.md](docs/demo.md)。