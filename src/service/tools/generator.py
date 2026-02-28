from src.service.rag.RAGmodule import RAGModule
import os
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from src.service.workflow.state import State
from typing import Annotated
from config.settings import settings
from src.service.workflow.state import create_state
from langchain.schema import AIMessage, HumanMessage, SystemMessage
from langchain_openai import OpenAIEmbeddings

from langchain_core.tools import tool

@tool
def generate_itinerary(query: Annotated[str, "用户输入的旅行需求描述"]) -> str:
    """在明确用户需求后，生成旅行行程方案，行程方案应该尽量详细且合理"""
    Rag = RAGModule(collection_name="travel_guides", openai_api_key=settings.OPENAI_API_KEY, embedding_dim=1536)
    matching_results = Rag.search(query, top_k=10)
    context_text = "\n".join([doc["text"] for doc in matching_results])
    # Prompt = generate_prompt(state)
    messages = [SystemMessage(content=f"你是一个资深旅游助手。以下是用户问题的相关文档内容：{context_text},请参考相关文档内容，为用户生成行程计划，使用Markdown格式"),
                HumanMessage(content=query)
    ]
    QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    QWEN_API_KEY = settings.DASHSCOPE_API_KEY
    model = ChatOpenAI(
        model="qwen-plus",  # 参数名称修正为 "model"
        api_key=QWEN_API_KEY,
        base_url=QWEN_API_URL
    )
    Str = StrOutputParser()
    chain = model | Str
    result = chain.invoke(messages)
    return result

# state = create_state(
#     user_name="alice",
#     user_id=1,
#     itinerary_name="夏季游",
#     destination="海口",
#     departure="上海",
#     start_date="2024-05-10",
#     end_date="2024-05-20",
#     time="10天",
#     preferences="Museum, Cafe",
#     partner="情侣",
#     details="",
#     )
# prompt = generate_prompt(state)
# itinerary = generate_itinerary("我想去海口玩十天", state)
# print(prompt)
# print(itinerary)