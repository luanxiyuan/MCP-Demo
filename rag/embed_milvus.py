# 使用 Milvus Lite 替代 chromaDB 实现向量存储与检索
from pymilvus import connections, Collection, CollectionSchema, FieldSchema, DataType, utility
import chunk
import dashscope
import deepseek_tool

EMBEDDING_DIM = 1536  # 假设嵌入维度
COLLECTION_NAME = "rag_demo_milvus"

# 连接 Milvus Lite
connections.connect("default", host="127.0.0.1", port="19530")

# 定义 schema
fields = [
    FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=EMBEDDING_DIM),
    FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=2048)
]
schema = CollectionSchema(fields, description="RAG demo collection")

# 创建或获取 collection
if COLLECTION_NAME in utility.list_collections():
    collection = Collection(COLLECTION_NAME)
else:
    collection = Collection(COLLECTION_NAME, schema)
    # 创建索引（仅在新建集合时）
    index_params = {
        "index_type": "IVF_FLAT",
        "metric_type": "L2",
        "params": {"nlist": 128}
    }
    collection.create_index(field_name="embedding", index_params=index_params)

# 如果集合已存在但未创建索引，也需要补充索引创建
if not collection.has_index():
    index_params = {
        "index_type": "IVF_FLAT",
        "metric_type": "L2",
        "params": {"nlist": 128}
    }
    collection.create_index(field_name="embedding", index_params=index_params)


def get_embedding(text, model="text-embedding-v1"):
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


def create_db():
    embeddings = []
    texts = []
    for i, chunk_text in enumerate(chunk.read_story_chunks()):
        print(f"Processing chunk {i+1}: {chunk_text}")
        embedding = get_embedding(chunk_text)
        if embedding and isinstance(embedding, list) and len(embedding) == EMBEDDING_DIM:
            embeddings.append(embedding)
            texts.append(chunk_text)
        else:
            print(f"Failed to get valid embedding for chunk {i+1}")
    if embeddings:
        collection.insert([embeddings, texts])
        print(f"插入 {len(embeddings)} 条数据到 Milvus Lite")
    else:
        print("没有有效的嵌入向量，未插入数据")


def query_db(query_text, top_k=3):
    query_embedding = get_embedding(query_text)
    if not query_embedding:
        print("无法获取查询文本的嵌入向量")
        return []
    collection.load()
    search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
    results = collection.search(
        data=[query_embedding],
        anns_field="embedding",
        param=search_params,
        limit=top_k,
        output_fields=["text"]
    )
    return [hit.entity.get("text") for hit in results[0]]


if __name__ == "__main__":
    # create_db()
    question = "令狐冲领悟到了什么魔法？"
    res = query_db(question, top_k=3)
    prompt = "Please answer the question based on the following context:\n"
    prompt += "Question: " + question + "\n"
    prompt += "Context:\n"
    for text in enumerate(res):
        prompt += f"{text}\n"
    print(prompt)
    # 这里使用deepseek-chat模型进行问答
    chat_res = deepseek_tool.chat(prompt)
    print(chat_res)
