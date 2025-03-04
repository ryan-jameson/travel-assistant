from src.service.rag.RAGmodule import RAGModule
from langchain_openai import ChatOpenAI

from src.service.schemas.itinerary import ItineraryRequest
from src.models import Itinerary
from sqlalchemy.orm import Session
from datetime import datetime
import os

# 初始化 Qwen API
QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
# QWEN_API_KEY = "sk-02e37102b799427c86375cabaa9a2017"

qwen_model = ChatOpenAI(
    model="qwen-plus",
    api_key="sk-02e37102b799427c86375cabaa9a2017",
    base_url=QWEN_API_URL
)

### 📌 1. 收集用户需求（智能体引导对话）
def collect_user_requirements(state):

    print(f"📌 用户输入: {state.user_input}")
    if not state.destination:
        print("❓ 目的地未填写，建议推荐")
    if not state.departure:
        print("❓ 出发地未填写，提示用户输入")
    return state


### 📌 2. 推荐目的地（RAG 检索）
def recommend_destination(state):
    if state.destination:
        return state  # 用户已输入目的地，跳过推荐

    rag = RAGModule()
    recommended_destinations = rag.search(state.user_input, top_k=3)
    state.destination = recommended_destinations[0]  # 默认选第一个
    print(f"🌍 推荐目的地: {state.destination}")
    return state


### 📌 3. 推荐景点（RAG 检索）
def recommend_sights(state):
    if state.preferences:
        return state  # 用户已输入景点偏好，跳过推荐

    rag = RAGModule()
    sights = rag.search(f"{state.destination} 旅游景点", top_k=5)
    state.preferences = sights[:3]  # 选择前三个
    print(f"🏞 推荐景点: {state.preferences}")
    return state


### 📌 4. 生成初步旅行攻略（Qwen 生成）
def generate_travel_plan(state):
    prompt = f"请为 {state.destination} 生成一份适合 {', '.join(state.preferences)} 的旅行攻略，包含每日行程、景点推荐、交通建议。"

    response = qwen_model({"messages": [{"role": "user", "content": prompt}]})
    state.travel_plan = response["content"]

    print(f"📝 预生成旅行方案: {state.travel_plan}")
    return state


### 📌 5. 生成最终行程（Qwen 规划）
def refine_itinerary(state):
    prompt = f"请优化 {state.destination} 的旅行计划，并确保行程合理，每天不超过 3 个景点，包含用餐建议。"

    response = qwen_model({"messages": [{"role": "user", "content": prompt}]})
    state.itinerary_details = response["content"]

    print(f"✅ 生成最终行程: {state.itinerary_details}")
    return state


### 📌 6. 存储行程到向量数据库（RAG）
def store_itinerary_in_rag(state):
    rag = RAGModule()
    document = {
        "user_id": state.user_id,
        "destination": state.destination,
        "preferences": state.preferences,
        "summary": state.itinerary_details
    }
    rag.store_document(document)
    print("✅ 行程存入 RAG 向量数据库")
    return state


### 📌 7. 存储行程到 MySQL 数据库
def store_itinerary_in_db(state):
    db_itinerary = Itinerary(
        user_id=state.user_id,
        destination=state.destination,
        details=state.itinerary_details,
        created_at=datetime.utcnow()
    )
    state.db.add(db_itinerary)
    state.db.commit()
    state.db.refresh(db_itinerary)
    print("✅ 行程存入 MySQL 数据库")
    return state