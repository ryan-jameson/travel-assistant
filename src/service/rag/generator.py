import os
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from RAGmodule import RAGModule

def generate_answer(query: str, rag: RAGModule, top_k: int = 20) -> list:
    """
    1) 先从 Milvus 数据库检索相关文档；
    2) 使用 Qwen 大语言模型接口生成回答。
    """
    # 1. 从 Milvus 检索相关文档
    matching_results = rag.search(query, top_k=top_k)
    # 2. 拼接检索到的文档内容与查询文本作为 Qwen API 的输入
    context_text = "\n".join([doc["text"] for doc in matching_results])
    # 拼接 Prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", f"你是一个资深旅游助手。以下是用户问题的相关文档内容：{context_text},请参考相关文档内容，回答用户的问题，使用Markdown格式"),
        ("user", "{input}")
    ])
    QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    QWEN_API_KEY = os.getenv("DASHSCOPE_API_KEY")
    model = ChatOpenAI(
        model="qwen-plus",  # 参数名称修正为 "model"
        api_key=QWEN_API_KEY,
        base_url=QWEN_API_URL
    )
    Str = StrOutputParser()
    chain = prompt | model | Str
    chunks = []
    for chunk in chain.stream(query):
        chunks.append(chunk)
        print(chunk, end="", flush=True)
    return chunks

Rag = RAGModule(collection_name="travel_guides", openai_api_key=os.getenv("OPENAI_API_KEY"), embedding_dim=1536)
generate_answer("帮我写一个海口三日游的方案，情侣出游，预算在5000以内", Rag, top_k=10)





