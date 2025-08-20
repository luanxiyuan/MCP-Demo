"""前使用 chromadb 进行向量检索，但你遇到的是 Windows 下 chromadb 的底层 rust 库导致的崩溃（exit code -1073741819），这通常是 native 库兼容性或内存访问冲突问题。"""
import chromadb
import dashscope
import chunk
import os

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY") or "sk-d276064c8d6a4cc7bb6a6ca8509625cd"
dashscope.api_key = DASHSCOPE_API_KEY

EMBEDDING_DIM = 1536  # 通义千问 text-embedding-v1 默认维度

# 初始化 chromadb
chromadb_client = chromadb.PersistentClient(path="./chroma_db")
chromadb_collection = chromadb_client.get_or_create_collection(name="rag_demo")
chunk_texts = []  # 保存所有 chunk 文本，索引与 chromadb 一致


def get_embedding(text, model="text-embedding-v1"):
    """调用通义千问Embedding API生成向量"""
    try:
        response = dashscope.TextEmbedding.call(
            model=model,
            input=text
        )
        if response.status_code == 200:
            return response.output['embeddings'][0]['embedding']
        else:
            print(f"调用失败：{response.message}")
            return None
    except Exception as e:
        print(f"获取嵌入向量时发生错误：{type(e).__name__}: {str(e)}")
        return None


def create_db() -> None:
    embeddings = []
    for i, chunk_text in enumerate(chunk.read_story_chunks()):
        print(f"Processing chunk {i+1}: {chunk_text}")
        embedding = get_embedding(chunk_text)
        if embedding and isinstance(embedding, list) and len(embedding) == EMBEDDING_DIM:
            embeddings.append(embedding)
            chunk_texts.append(chunk_text)
        else:
            print(f"Failed to get valid embedding for chunk {i+1}")
    if embeddings:
        chromadb_collection.add(
            documents=chunk_texts,
            embeddings=embeddings,
            metadatas=[{"chunk_id": i} for i in range(len(embeddings))],
            ids=[str(i) for i in range(len(embeddings))]
        )
        print("All chunks processed and stored in chromadb collection.")
    else:
        print("No valid embeddings to build index.")


def query_db(query_text, top_k=5):
    query_embedding = get_embedding(query_text)
    if not query_embedding or len(query_embedding) != EMBEDDING_DIM:
        print("Failed to get valid embedding for the query.")
        return []
    results = chromadb_collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )
    return results["documents"][0]


def main():
    # embedding = get_embedding(text)

    # if embedding:
    #     print(f"向量维度：{len(embedding)}")  # text-embedding-v1 通常为 768 维
    #     print(f"前5个维度：{embedding[:5]}")  # 展示部分向量值

    # create_db()

    chunks = query_db('令狐冲领悟到了什么魔法？')
    for i, chunk in enumerate(chunks):
        print(f"Result {i+1}: {chunk}\n")
        print("-" * 40)


if __name__ == "__main__":
    main()