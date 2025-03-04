import json
import time
import os
import glob

from pymilvus import (
    connections,
    FieldSchema,
    CollectionSchema,
    Collection,
    DataType,
    utility
)
from langchain_openai import OpenAIEmbeddings
from src.service.rag.splitter import split_text

os.environ['TERM'] = 'xterm-256color'

def embed_documents_with_retry(embedding_obj, texts, max_retries=3, delay=2.0):
    """
    调用 embeddings.embed_documents(texts) 并进行多次重试，防止因网络或 API 限流导致的异常。

    参数：
      - embedding_obj: OpenAIEmbeddings 对象
      - texts: 待生成 embedding 的文本列表
      - max_retries: 最大重试次数
      - delay: 每次重试的基础等待时间，可根据 attempt 累乘
    返回：
      - 所有文本块的 embedding 结果列表
    """
    for attempt in range(max_retries):
        try:
            return embedding_obj.embed_documents(texts)
        except Exception as e:
            print(f"[embed_documents] 第 {attempt + 1} 次调用出错：{e}")
            # 这里可以根据实际情况捕获特定异常，比如 openai.error.RateLimitError
            # 或 openai.error.APIConnectionError，然后进行区分处理
            if attempt < max_retries - 1:
                # 等待一段时间后重试
                sleep_time = delay * (attempt + 2)
                print(f"等待 {sleep_time} 秒后重试...")
                time.sleep(sleep_time)
            else:
                raise Exception("多次重试后 embed_documents 仍然失败")


def embed_query_with_retry(embedding_obj, query, max_retries=3, delay=2.0):
    """
    调用 embeddings.embed_query(query) 并进行多次重试。
    """
    for attempt in range(max_retries):
        try:
            return embedding_obj.embed_query(query)
        except Exception as e:
            print(f"[embed_query] 第 {attempt + 1} 次调用出错：{e}")
            if attempt < max_retries - 1:
                sleep_time = delay * (attempt + 2)
                print(f"等待 {sleep_time} 秒后重试...")
                time.sleep(sleep_time)
            else:
                raise Exception("多次重试后 embed_query 仍然失败")


class RAGModule:
    def __init__(self, collection_name: str, openai_api_key: str, milvus_host="localhost", milvus_port="19530",
                 embedding_dim=1536):
        self.collection_name = collection_name
        self.embedding_dim = embedding_dim
        # 初始化 OpenAI Embeddings 模型，使用 text-embedding-ada-002 返回 1536 维向量
        self.embeddings = OpenAIEmbeddings(model="text-embedding-ada-002", openai_api_key=openai_api_key)

        # 连接 Milvus
        connections.connect("default", host=milvus_host, port=milvus_port)

        # 如果集合不存在则创建集合，否则加载已存在的集合
        if not utility.has_collection(collection_name):
            fields = [
                FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
                FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=5000),
                FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=embedding_dim),
                FieldSchema(name="doc_id", dtype=DataType.VARCHAR, max_length=128)
            ]
            schema = CollectionSchema(fields, description="RAG vector store for travel guides")
            self.collection = Collection(name=collection_name, schema=schema)
            print(f"集合 {collection_name} 已创建。")
        else:
            self.collection = Collection(collection_name)
            print(f"集合 {collection_name} 已加载。")
        print(f"当前集合任务量: {self.collection.num_entities} 个实体")

        # 检查集合中是否存在索引，若无则创建索引
        indexes = self.collection.indexes
        if not indexes:
            print("索引不存在，正在创建索引...")
            self.collection.create_index("embedding", index_params={
                "index_type": "IVF_FLAT",
                "metric_type": "L2",
                "params": {"nlist": 128}
            })
        # 加载集合到内存
        self.collection.load()
        print(f"集合 {collection_name} 已加载到内存。")

    def is_duplicate(self, doc_id: str) -> bool:
        """
        根据文档的 doc_id 判断该文档是否已存在于集合中。
        如果查询时提示集合未加载，则进行重试加载。
        """
        expr = f"doc_id == '{doc_id}'"
        for attempt in range(3):
            try:
                results = self.collection.query(expr=expr, output_fields=["doc_id"])
                return len(results) > 0
            except Exception as e:
                print(f"查询 doc_id 时出错（第 {attempt + 1} 次）：{e}")
                print("重新加载集合...")
                self.collection.load()
        raise Exception("查询重复文档失败，多次尝试后集合仍未加载。")

    def update_from_json(self, json_path: str):
        """
        从 JSON 文件中加载文档，进行文本分割和去重后导入 Milvus。
        JSON 文件格式要求：
          - 每个文档包含 "page_content" 和 "metadata" 字段
          - metadata 中必须包含 "doc_id"（存放 MD 标记，用于唯一标识文档）
        """
        flag = 0
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            count = len(data)
        for doc in data:
            doc_id = doc.get("metadata", {}).get("doc_id")
            if not doc_id:
                flag += 1
                print("文档缺少 metadata 中的 doc_id，跳过。")
                os.system('clear')
                continue

            if self.is_duplicate(doc_id):
                flag += 1
                print(f"文档{flag}/{count} doc_id {doc_id} 已存在，跳过。")
                os.system('clear')
                continue

            text = doc.get("page_content", "")
            if not text:
                flag += 1
                print(f"文档{flag}/{count} page_content 为空，跳过。")
                os.system('clear')
                continue

            chunks = split_text(text)
            if not chunks:
                flag += 1
                print(f"文档{flag}/{count} 文本分割后无有效内容，跳过。")
                os.system('clear')
                continue

            # 使用带重试的 embed_documents 调用
            embeddings = embed_documents_with_retry(self.embeddings, chunks, max_retries=3, delay=2.0)

            # 组织数据，每个文本块对应一条记录
            rows = []
            for chunk, emb in zip(chunks, embeddings):
                rows.append({
                    "text": chunk,
                    "embedding": emb,
                    "doc_id": doc_id
                })
            self.collection.insert(rows)
            flag += 1
            print(f"文档{flag}/{count} doc_id {doc_id} 已插入，共 {len(chunks)} 个文本块。")
            self.collection.flush()
            self.collection.load()

    def search(self, query: str, top_k=50):
        """
        根据查询文本进行向量检索，返回具有相同 doc_id 的所有文本块。
        """
        # 使用带重试的 embed_query 调用
        query_embedding = embed_query_with_retry(self.embeddings, query, max_retries=3, delay=2.0)

        # 设置检索参数
        search_params = {"metric_type": "L2", "params": {"nprobe": 10}}

        # 进行向量检索
        results = self.collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            output_fields=["text", "doc_id"]
        )

        # 获取所有的 doc_id（从结果中提取第一个匹配的 doc_id）
        doc_ids = [result.entity.doc_id for result in results[0]]
        if not doc_ids:
            return []

        # 根据 doc_id 查询所有匹配的文本块
        expr = f"doc_id in {str(doc_ids)}"  # 构造查询条件
        matching_results = self.collection.query(expr=expr, output_fields=["text", "doc_id"])

        return matching_results

if __name__ == "__main__":

    openai_api_key = os.environ.get("OPENAI_API_KEY")
    rag = RAGModule(collection_name="travel_guides", openai_api_key=openai_api_key, embedding_dim=1536)

    # 指定 JSON 文件目录（确保该目录下每个 JSON 文件包含 "page_content" 和 metadata 中的 "doc_id" 字段）
    json_dir = "/Users/charon/Desktop/University/Python/travel_assistant/data/processed/json/travel_guide"

    # 遍历目录下所有 .json 文件
    json_files = glob.glob(os.path.join(json_dir, "*.json"))
    for json_path in json_files:
        print(f"正在处理文件：{json_path}")
        rag.update_from_json(json_path)

    # 测试搜索功能
    query = "情侣出游"
    search_results = rag.search(query)
    print("搜索结果：", search_results)