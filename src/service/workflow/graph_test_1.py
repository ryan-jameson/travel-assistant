from langgraph.graph import StateGraph, START, END

from src.service.tools.generator import generate_itinerary
from src.service.tools.search import web_search
from src.service.workflow.node_test_1 import process_user_input
from src.service.workflow.state import State, create_state
from langgraph.prebuilt import ToolNode, tools_condition
from datetime import datetime
from langchain.schema import AIMessage, HumanMessage, SystemMessage
from src.service.tools import *

tools = [web_search, generate_itinerary]

# ✅ 定义对话状态流程
workflow = StateGraph(State)

# ✅ 添加 AI 处理节点
workflow.add_node("user_input", process_user_input)
tool_node = ToolNode(tools)
workflow.add_node(tool_node)
# ✅ 进入下一步的路由逻辑
# def router(state: State) -> str:
#     """根据用户填写情况，决定流程跳转"""
#     destination_filled = bool(state.get("destination"))
#     departure_filled = bool(state.get("departure"))
#     user_decision = state.get("flag")  # 用户是否选择进入下一步
#
#     if not destination_filled or not departure_filled:
#         return "user_input"  # 🔄 继续完善信息
#
#     if user_decision == "next_step":
#         return "next_step"  # ✅ 用户选择进入下一步
#
#     return "user_input"  # 🔄 等待用户决定是否进入下一步
#
# # ✅ 设置流程入口
workflow.add_edge(START, "user_input")
workflow.add_conditional_edges("user_input", tools_condition)
workflow.add_edge("tools", "user_input")
#
# # ✅ 使用 `add_conditional_edges` 处理状态流转
# workflow.add_conditional_edges(
#     "user_input",  # 当前节点
#     router,  # 条件路由器
#     {
#         "next_step": END,  # 当 `router` 返回 "next_step"，结束流程
#         "user_input": "user_input",  # 否则继续用户输入
#     }
# )
graph_executor = workflow.compile()
# graph_executor = workflow.compile()


# state = create_state(
#     user_name="alice",
#     user_id=1,
#     itinerary_name="Spring Trip",
#     destination="Paris",
#     departure="New York",
#     start_date=datetime(2023, 4, 1),
#     end_date=datetime(2023, 4, 10),
#     time="10:00 AM",
#     preferences="Museum, Cafe",
#     partner="Bob",
#     details="A romantic trip to Paris",
#     # messages=[SystemMessage(content=""), HumanMessage(content=""), AIMessage(content="")]
#     )
# state["messages"][1] = HumanMessage(content="给我一个海口三日游的旅行方案")
# # state["messages"].append(SystemMessage(content="你是一个Ai旅游助手,在这一步中你需要帮助完善需求"))
# # print(state)
# # print(type(state))
# state = graph_executor.invoke(state)
# print(state)
# print(type(state))


