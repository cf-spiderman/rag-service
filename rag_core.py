"""
RAG 核心逻辑：加载文档 → 切分 → 向量化 → 检索 → 生成回答
"""

import os
import shutil
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.chat_models import ChatTongyi
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

DOC_PATH = os.getenv("DOC_PATH", "./my_knowledge.txt")
CHROMA_DIR = os.getenv("CHROMA_DIR", "./my_chroma_db")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
TOP_K = int(os.getenv("TOP_K", "3"))

# 全局缓存：避免每次请求都重新建库
_vectorstore = None
_llm = None
_prompt = None


def init_rag(force_rebuild: bool = False):
    """初始化 RAG 组件。force_rebuild=True 时强制重建向量库。"""
    global _vectorstore, _llm, _prompt

    if _vectorstore is not None and not force_rebuild:
        return

    # 加载并切分文档
    loader = TextLoader(DOC_PATH, encoding="utf-8")
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "？", "！", " ", ""],
        length_function=len,
    )
    chunks = splitter.split_documents(documents)

    print(type(chunks))
    print(f"\n{chunks}")

    # 重建向量库
    if force_rebuild and os.path.exists(CHROMA_DIR):
        shutil.rmtree(CHROMA_DIR)

    embeddings = DashScopeEmbeddings(model="text-embedding-v4")
    _vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR,
    )

    # 构建 prompt 和 llm
    _llm = ChatTongyi(model="qwen-plus", temperature=0)
    _prompt = ChatPromptTemplate.from_messages([
        ("system", "请严格根据以下参考资料回答问题。如果资料中没有相关信息，请直接回答“不知道”，不要编造。\n\n参考资料：\n{context}"),
        ("human", "{question}"),
    ])


def ask(question: str) -> dict:
    """
    执行一次 RAG 问答。
    返回 dict：answer, sources（检索到的文档块列表）, scores
    """
    global _vectorstore, _llm, _prompt

    if _vectorstore is None:
        init_rag()

    # 检索
    docs_with_scores = _vectorstore.similarity_search_with_score(question, k=TOP_K)

    docs = [doc for doc, _ in docs_with_scores]
    scores = [float(score) for _, score in docs_with_scores]

    # 拼上下文
    context = "\n\n".join(doc.page_content for doc in docs)

    # 生成
    response = (_prompt | _llm).invoke({"context": context, "question": question})

    return {
        "answer": response.content,
        "sources": [doc.page_content[:200] for doc in docs],  # 截断避免响应过大
        "scores": scores,
    }