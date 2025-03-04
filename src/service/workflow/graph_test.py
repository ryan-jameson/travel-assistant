from langgraph.graph import StateGraph
from sqlalchemy.orm import Session
from src.service.schemas.itinerary import ItineraryRequest
from src.models import UserContext
from langchain.schema import BaseMessage, AIMessage, HumanMessage
from langchain_openai import ChatOpenAI
import os
import json
from typing import TypedDict, Annotated
from src.service.workflow.node_test import (
    collect_user_requirements,
    recommend_destination,
    recommend_sights,
    generate_travel_plan,
    refine_itinerary,
    store_itinerary_in_rag,
    store_itinerary_in_db
)

# 初始化 Qwen AI
QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_API_KEY = "sk-02e37102b799427c86375cabaa9a2017"

qwen_model = ChatOpenAI(
    model="qwen-plus",
    api_key=QWEN_API_KEY,
    base_url=QWEN_API_URL
)

# ✅ 定义 ItineraryState，存储用户状态 & 对话
class ItineraryState(TypedDict):
    messages: Annotated[list, AIMessage | HumanMessage]
    destination: str | None
    departure: str | None
    start_date: str | None
    end_date: str | None
    preferences: list[str] | None
    time: str | None
    partner: str | None
    itinerary_details: str | None

# ✅ 从数据库加载历史对话
def load_user_context(user_id: int, db: Session) -> list:
    """从数据库加载用户历史对话"""
    user_context = db.query(UserContext).filter_by(user_id=user_id).first()
    if user_context and isinstance(user_context.context_data, str):
        try:
            messages = json.loads(user_context.context_data)
            return [
                HumanMessage(content=msg["content"]) if msg["role"] == "user"
                else AIMessage(content=msg["content"]) for msg in messages
            ]
        except json.JSONDecodeError:
            print("⚠️ JSON 解析失败，返回空历史记录")
            return []
    return []

# ✅ 追加 & 存储对话历史
def save_user_context(user_id: int, db: Session, messages: list):
    """追加用户对话历史到数据库"""
    user_context = db.query(UserContext).filter_by(user_id=user_id).first()

    message_data = [{"role": "user" if isinstance(msg, HumanMessage) else "assistant", "content": msg.content} for msg in messages]

    if user_context:
        try:
            old_context = json.loads(user_context.context_data)
        except json.JSONDecodeError:
            old_context = []

        updated_context = old_context + message_data  # **追加新记录**
        user_context.context_data = json.dumps(updated_context)
    else:
        user_context = UserContext(user_id=user_id, context_data=json.dumps(message_data))
        db.add(user_context)

    db.commit()

# ✅ 生成默认用户对话
def initialize_messages(request: ItineraryRequest, db: Session) -> ItineraryState:
    """生成带有默认行程信息的对话"""
    history = load_user_context(request.user_id, db)  # 加载历史对话
    system_prompt = AIMessage(content=f"你好！你正在与 AI 旅行助手对话。当前行程：\n"
                                      f"出发地: {request.departure or '未知'}\n"
                                      f"目的地: {request.destination or '未选择'}\n"
                                      f"偏好: {', '.join(request.preferences) if request.preferences else '无'}\n"
                                      f"时间安排: {request.time or '未填写'}\n"
                                      f"同行伙伴: {request.partner or '未填写'}\n"
                                      f"请告诉我你的需求，我会帮助你优化旅行计划。")
    return {
        "messages": [system_prompt] + history,
        "destination": request.destination,
        "departure": request.departure,
        "start_date": str(request.start_date),
        "end_date": str(request.end_date),
        "preferences": request.preferences,
        "time": str(request.time),  # ✅ 兼容可选字段
        "partner": request.partner,  # ✅ 兼容可选字段
        "itinerary_details": None
    }

# ✅ 运行 LangGraph 工作流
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
    lambda state: "recommend_destination" if not state["destination"] else "recommend_sights"
)
workflow.add_edge("recommend_destination", "recommend_sights")
workflow.add_edge("recommend_sights", "generate_travel_plan")
workflow.add_edge("generate_travel_plan", "refine_itinerary")
workflow.add_edge("refine_itinerary", "store_itinerary_rag")
workflow.add_edge("store_itinerary_rag", "store_itinerary_db")

graph_executor = workflow.compile()

# ✅ 交互模式：每次用户发送消息，更新状态 & 持久化

def update_itinerary_state(user_message: str, request: ItineraryRequest, db: Session):
    """处理用户输入，更新状态"""
    state = initialize_messages(request, db)  # 初始化用户对话
    state["messages"].append(HumanMessage(content=user_message))  # ✅ 直接追加 HumanMessage

    # ✅ 确保 API 发送的 `messages` 是 `list[BaseMessage]`
    formatted_messages = [
        HumanMessage(content=msg.content) if isinstance(msg, HumanMessage)
        else AIMessage(content=msg.content)
        for msg in state["messages"]
    ]

    # ✅ 使用 `.invoke()` 替代 `.call()`
    response = qwen_model.invoke(formatted_messages)

    agent_message = AIMessage(content=response.content)  # ✅ 确保返回正确的 AIMessage
    state["messages"].append(agent_message)

    # ✅ 确保 `state["messages"]` 类型正确
    assert isinstance(state["messages"], list) and all(isinstance(m, BaseMessage) for m in state["messages"]), \
        "错误：state['messages'] 必须是 list[BaseMessage]"

    # 运行 LangGraph 处理旅行规划
    final_state = graph_executor.invoke(state)

    # ✅ 持久化对话历史，转换成 JSON 格式存储
    save_user_context(request.user_id, db, [
        {"role": "user" if isinstance(msg, HumanMessage) else "assistant", "content": msg.content}
        for msg in final_state["messages"]
    ])

    return final_state, final_state["messages"][-1].content

# ✅ 测试代码
if __name__ == "__main__":
    from src.database import SessionLocal
    from src.service.schemas.itinerary import ItineraryRequest

    db = SessionLocal()

    # 创建测试数据
    test_request = ItineraryRequest(
        user_id=1,
        departure="北京",
        destination="",
        start_date="2024-06-01T10:00:00",
        end_date="2024-06-07T18:00:00",
        preferences=["美食", "文化"]
    )

    # 运行测试
    user_input = "推荐一个适合春季旅行的地方"
    final_state, ai_reply = update_itinerary_state(user_input, test_request, db)

    print("✅ 测试完成，最终行程状态如下：")
    print(f"📝 AI 回复: {ai_reply}")
    print(f"💬 对话历史: {final_state['messages']}")

    db.close()