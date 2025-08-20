# MCP-Demo

本项目为基于向量数据库的 RAG（Retrieval Augmented Generation）示例，支持多种向量数据库后端（如 ChromaDB、Milvus Lite）。

## 目录结构
```
main.py                # 主入口
rag/
  chunk.py             # 文本分块工具
  embed.py             # ChromaDB 版本嵌入与检索
  embed_milvus.py      # Milvus Lite 版本嵌入与检索
  story.md             # 示例文本
  chroma_db/           # ChromaDB 本地数据库文件
```

## 依赖安装
推荐使用 Anaconda 或 venv 管理环境。

```bash
pip install -r requirements.txt
```

主要依赖：
- pymilvus
- dashscope
- chromadb

## Milvus Lite 启动（Docker）
```bash
docker pull mbackes/milvus-lite:latest
docker run -d --name milvus-lite -p 19530:19530 mbackes/milvus-lite:2.2.12
```

## 用法示例
- `rag/embed.py`：使用 ChromaDB 进行嵌入和检索
- `rag/embed_milvus.py`：使用 Milvus Lite 进行嵌入和检索

## 说明
- 推荐在 Linux/WSL 环境下运行，Windows 下部分库可能有兼容性问题。
- 向量数据库数据文件建议加入 `.gitignore`，避免提交。

## License
MIT

