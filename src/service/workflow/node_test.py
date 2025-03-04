from langchain.schema import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
import os
from sqlalchemy.orm import Session
from src.models import UserContext, Itinerary
import json

# ✅ 初始化 AI 模型
QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_API_KEY = "sk-02e37102b799427c86375cabaa9a2017"
qwen_model = ChatOpenAI(
    model="qwen-plus",
    api_key=QWEN_API_KEY,
    base_url=QWEN_API_URL
)

# ✅ 1. 收集用户需求
def collect_user_requirements(state):
    """收集用户需求，引导用户回答"""
    if not state["messages"]:
        # ✅ 初始交互，智能体先发问
        prompt = "你好！我是你的旅行助手。我可以帮助你制定完美的旅行计划。\n" \
                 "请告诉我你的基本需求：你计划从哪里出发？是否有想去的目的地？"
        state["messages"].append(AIMessage(content=prompt))
    else:
        user_input = state["messages"][-1].content  # ✅ 只读取最新的用户输入
        print(f"📌 用户输入: {user_input}")

    return state

# ✅ 2. 推荐目的地
def recommend_destination(state):
    """根据用户需求推荐目的地"""
    if state["destination"]:  # ✅ 用户已经指定目的地，不重复推荐
        return state

    prompt = "用户未指定目的地，我需要根据用户偏好推荐适合的旅行地。\n" \
             f"用户兴趣：{', '.join(state.get('preferences', [])) or '未知'}。\n" \
             "请推荐一个最佳的旅行目的地，并提供简要理由。"

    response = qwen_model.invoke([HumanMessage(content=prompt)])
    state["destination"] = response.content  # ✅ 存储推荐的目的地
    state["messages"].append(AIMessage(content=f"我推荐你去 {response.content}！你觉得怎么样？"))

    return state

# ✅ 3. 推荐景点
def recommend_sights(state):
    """推荐景点"""
    prompt = f"用户将前往 {state['destination']}，请推荐当地的著名景点。"
    response = qwen_model.invoke([HumanMessage(content=prompt)])
    sights = response.content.split("\n")
    state["messages"].append(AIMessage(content=f"推荐景点：{', '.join(sights)}"))
    return state

# ✅ 4. 生成旅行计划
def generate_travel_plan(state):
    """生成行程计划"""
    prompt = f"请根据以下信息生成详细的旅行计划：\n" \
             f"目的地：{state['destination']}\n" \
             f"出发地：{state.get('departure', '未知')}\n" \
             f"时间范围：{state.get('start_date', '未知')} - {state.get('end_date', '未知')}\n" \
             f"兴趣点：{', '.join(state.get('preferences', [])) or '未知'}"
    response = qwen_model.invoke([HumanMessage(content=prompt)])
    state["itinerary_details"] = response.content
    state["messages"].append(AIMessage(content="行程规划已完成！"))
    return state

# ✅ 5. 细化行程
def refine_itinerary(state):
    """优化行程，增加细节"""
    prompt = f"请优化这个旅行计划，添加更详细的安排：\n{state['itinerary_details']}"
    response = qwen_model.invoke([HumanMessage(content=prompt)])
    state["itinerary_details"] = response.content
    state["messages"].append(AIMessage(content="已优化旅行计划！"))
    return state

# ✅ 6. 存入 RAG
def store_itinerary_in_rag(state):
    """存储旅行计划到 RAG"""
    # 这里应该调用向量数据库（如 Milvus / Pinecone）
    print(f"🔹 存入 RAG：{state['itinerary_details']}")
    state["messages"].append(AIMessage(content="行程已存入 RAG"))
    return state

# ✅ 7. 存入数据库
def store_itinerary_in_db(state, db: Session):
    """存储旅行计划到数据库"""
    new_itinerary = Itinerary(
        user_id=state["user_id"],
        destination=state["destination"],
        # departure=state.get("departure", ""),
        # start_date=state.get("start_date", None),
        # end_date=state.get("end_date", None),
        # preferences=json.dumps(state.get("preferences", [])),
        details=state["itinerary_details"]
    )
    db.add(new_itinerary)
    db.commit()
    state["messages"].append(AIMessage(content="行程已存入数据库！"))
    return state