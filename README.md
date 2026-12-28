# RAG 知识库问答服务

一个基于 LangChain + Chroma + FastAPI 的 RAG 问答系统，支持文档检索、问题测试和日志可观测

## 架构

```mermaid
flowchart LR
    A[用户提问] --> B[FastAPI /ask]
    B --> C[Chroma 向量检索]
    C --> D[Top-K 文档块]
    D --> E[Prompt 拼接]
    E --> F[通义千问 qwen-plus]
    F --> G[回答 + 来源]
    B --> H[retrieval.log]
```


## 快速开始
（文档检索）：

#本地虚拟环境运行方式：
    #创建虚拟环境
    python -m venv .venv
    #激活虚拟环境
    source .venv/bin/activate
    #安装依赖
    pip install -r requirements.txt
    #运行程序
    uvicorn app:app --host 0.0.0.0 --port 8000
    #测试(重新打开一个终端)
    curl -X POST http://localhost:8000/ask \
    -H "Content-Type: application/json" \
    -d '{"question": "报销逾期了怎么办？"}'

#docker运行方式：
    #创建rag-serviceg镜像服务
    docker build -t rag-service .
    #使用镜像创建一个容器
    sudo -E docker run -p 8000:8000 -e DASHSCOPE_API_KEY rag-service
    #测试(重新打开一个终端)
    curl -X POST http://localhost:8000/ask \
    -H "Content-Type: application/json" \
    -d '{"question": "远程办公日市内交通能报销吗？"}'

    #查看容器id
    sudo docker ps 
    
    # 容器内日志
    sudo docker logs <container_id>

    # 检索日志（如果挂载了卷，或进入容器查看）
    sudo docker exec <container_id> cat /app/logs/retrieval.log


详细演示见 [docs/demo.md]