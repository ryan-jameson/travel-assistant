from langgraph.graph import StateGraph
from datetime import datetime
from src.service.schemas.itinerary import ItineraryRequest
from src.service.workflow.node import (
    collect_user_requirements,
    recommend_destination,
    recommend_sights,
    generate_travel_plan,
    refine_itinerary,
    store_itinerary_in_rag,
    store_itinerary_in_db
)
from langgraph.graph import StateGraph
from sqlalchemy.orm import Session
from src.database import get_db
from langchain_openai import ChatOpenAI
from src.models import UserContext
import json
import os
from langgraph.graph import StateGraph, add_messages
from langgraph import checkpoint
from sqlalchemy.orm import Session
from schemas.itinerary import ItineraryRequest
from models import UserContext
from langchain.schema import AIMessage, HumanMessage
from langchain.chat_models import ChatOpenAI
import os
import json
from typing import TypedDict, Annotated


QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_API_KEY = os.getenv("DASHSCOPE_API_KEY")
# print(QWEN_API_KEY)
model = ChatOpenAI(
    model="qwen-plus",
    api_key=QWEN_API_KEY,
    base_url=QWEN_API_URL
)

# 定义行程状态
class ItineraryState:
    def __init__(self, request: ItineraryRequest, db: Session):
        self.user_id = request.user_id
        self.destination = request.destination or None
        self.departure = request.departure or None
        self.start_date = request.start_date or None
        self.end_date = request.end_date or None
        self.preferences = request.preferences or []
        self.itinerary_details = None
        self.db = db
        self.history_messages = self.load_user_context()  # 加载用户对话历史

    def load_user_context(self):
        """从 user_context 表加载用户历史对话"""
        user_context = self.db.query(UserContext).filter_by(user_id=self.user_id).first()
        if user_context:
            try:
                return json.loads(user_context.context_data)  # 解析 JSON 格式的历史记录
            except json.JSONDecodeError:
                return []  # JSON 解析失败则返回空列表
        return []  # 没有历史记录时返回空列表

    def save_user_context(self):
        """保存用户的对话历史到 user_context 表"""
        context_data = json.dumps(self.messages)  # 将对话记录转换为 JSON
        user_context = self.db.query(UserContext).filter_by(user_id=self.user_id).first()

        if user_context:
            try:
                old_context = json.loads(user_context.context_data)  # 解析旧的对话记录
            except json.JSONDecodeError:
                old_context = []  # 旧数据损坏时重置为空列表

                # **追加新记录**
            updated_context = old_context + self.messages
            user_context.context_data = json.dumps(updated_context)  # 转换为 JSON 存储
        else:
            user_context = UserContext(user_id=self.user_id, context_data=context_data)  # 创建新记录
            self.db.add(user_context)

        self.db.commit()

workflow = StateGraph(ItineraryState)

workflow.add_node("collect_requirements", collect_user_requirements)
workflow.add_node("recommend_destination", recommend_destination)
workflow.add_node("recommend_sights", recommend_sights)
workflow.add_node("generate_travel_plan", generate_travel_plan)
workflow.add_node("refine_itinerary", refine_itinerary)
workflow.add_node("store_itinerary_rag", store_itinerary_in_rag)
workflow.add_node("store_itinerary_db", store_itinerary_in_db)

workflow.set_entry_point("collect_requirements")
workflow.add_conditional_edges(
    "collect_requirements",
    lambda state: "recommend_destination" if not state.destination else "recommend_sights"
)
workflow.add_edge("recommend_destination", "recommend_sights")
workflow.add_edge("recommend_sights", "generate_travel_plan")
workflow.add_edge("generate_travel_plan", "refine_itinerary")
workflow.add_edge("refine_itinerary", "store_itinerary_rag")
workflow.add_edge("store_itinerary_rag", "store_itinerary_db")

graph_executor = workflow.compile()


def update_itinerary_state(user_message: str, state: ItineraryState):
    state.messages.append({"role": "user", "content": user_message})
    response = model({
        "messages": state.messages
    })

    agent_message = response["content"]
    state.messages.append({"role": "assistant", "content": agent_message})

    # 执行 LangGraph 更新状态
    final_state = graph_executor.invoke(state)

    # 存储更新后的对话历史
    final_state.save_user_context()

    return final_state, agent_message