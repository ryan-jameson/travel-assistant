# from sqlalchemy.testing.suite.test_reflection import metadata
from config.settings import settings
from langchain_openai import ChatOpenAI
from langchain.schema import AIMessage, HumanMessage, SystemMessage
from src.service.workflow.state import State, create_state
import json
from src.service.prompt import main
from src.service.tools.generator import generate_itinerary
from src.service.tools.search import web_search
from mem0 import Memory
import os

os.environ["OPENAI_API_KEY"] = settings.OPENAI_API_KEY
config = {
    "vector_store": {
        "provider": "milvus",
        "config": {
            "collection_name": "chat_history",
            "url": os.getenv("MILVUS_URL", "http://localhost:19530"),
            "token": os.getenv("MILVUS_TOKEN", ""),
        }
    }
}
m = Memory.from_config(config)

tools = [web_search, generate_itinerary]

# ✅ 配置 Qwen 模型
QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_API_KEY = settings.DASHSCOPE_API_KEY
    # os.getenv("DASHSCOPE_API_KEY"))

model = ChatOpenAI(
    model="qwen-plus",
    api_key=QWEN_API_KEY,
    base_url=QWEN_API_URL
)
model = model.bind_tools(tools)

def extract_user_data_with_llm(user_message: str) -> dict:
    """
    通过 LLM 解析用户输入，并返回 JSON 格式的数据
    """
    prompt = f"""
    你是一个智能 AI 旅游助手，请从用户输入的旅游信息中提取结构化数据，并以 JSON 格式返回，格式如下：

    {{
      "destination": "用户的目的地（string）",
      "departure": "用户的出发地（string）",
      "start_date": "出发时间（YYYY-MM-DD）",
      "end_date": "返程时间（YYYY-MM-DD）",
      "time": "旅游时长（天数）",
      "preferences": "旅行偏好（string）",
      "partner": "同行人（string）",
    }}

    仅返回 JSON，不要输出额外文本。例如：
    用户输入："我想去北京旅行，从上海出发，5月10日走，5月20日回来，玩5天"
    你的输出应该是：
    {{
      "destination": "北京",
      "departure": "上海",
      "start_date": "2024-05-10",
      "end_date": "2024-05-20",
      "time": "5天",
      "preferences": "",
      "partner": "",
      "details": ""
    }}

    用户输入："我想改成去广州，出发地还是上海，5月15日出发。"
    你的输出：
    {{
      "destination": "广州",
      "departure": "上海",
      "start_date": "2024-05-15",
      "end_date": "",
      "time": "",
      "preferences": "",
      "partner": "",
      "details": ""
    }}

    现在请解析以下用户输入，并返回 JSON：
    {user_message}
    """

    response = model.invoke([SystemMessage(content=prompt)])  # 调用 LLM
    try:
        extracted_data = json.loads(response.content)  # 解析 LLM 输出的 JSON
        return extracted_data
    except json.JSONDecodeError:
        return {}  # 解析失败则返回空字典

# def generate_prompt(state: State) -> str:
#     prompt_parts = ["根据以下要求生成旅游攻略："]
#
#     # 定义需要检查的字段及其描述，确保键为字符串
#     fields = [
#         ("destination", "目的地"),
#         ("departure", "出发地"),
#         ("start_date", "游玩开始日期"),
#         ("end_date", "游玩结束日期"),
#         ("time", "游玩天数"),
#         ("preferences", "游玩喜好"),
#         ("partner", "同行人"),
#         ("details", "行程攻略")
#     ]
#
#     for field, description in fields:
#         value = state.get(field)  # 使用字符串作为键
#         if value and not isinstance(value, bool):  # 检查值是否非空且不是布尔类型
#             prompt_parts.append(f"{description}: {value}")
#     return "\n".join(prompt_parts)

def process_user_input(state: State) -> State:
    """处理用户输入，引导用户完善旅游需求，并确保消息列表格式正确"""
    # ✅ 解析用户最新输入，并调用 LLM 提取 JSON
    user_message = state["messages"][1].content
    extracted_data = extract_user_data_with_llm(user_message)
    # ✅ 更新 State（允许覆盖原有值）
    for key, value in extracted_data.items():
        if value.strip():
            state[key] = value.strip()

    Filter = {
        "itinerary_name": state["itinerary_name"],
    }
    memories = m.search(user_message, user_id=state["user_name"], agent_id="Travel_assistant", filters=Filter)["results"]
    # print(memories)
    context = "历史上下文记忆中的信息有：\n"
    for memory in memories:
        context += f"- {memory['memory']}\n"
    # print(context)
    # ✅ 1️⃣ 检查缺失的信息（必须字段 & 可选字段）
    prompt = main.agent_prompt_template + context
    # ✅ 2️⃣ 生成系统消息（SystemMessage）引导用户
    state["messages"][0] = SystemMessage(content=prompt) # 确保 SystemMessage 在第一位
    # print(state["messages"])

    # ✅ 3️⃣ 调用 Qwen 生成 AI 回复
    response = model.invoke(state["messages"])
    # print(response)
    # ✅ 4️⃣ 确保 AIMessage 在第三个位置
    state["messages"][2] = response
    message = [{"role": "user", "content": user_message}, {"role": "assistant", "content": response.content}]
    m.add(message, user_id=state["user_name"], agent_id="Travel_assistant", metadata={"itinerary_name": state["itinerary_name"]})
    return state

#
# state = create_state(
#     user_name="alice",
#     user_id=1,
#     itinerary_name="夏季游",
#     destination="",
#     departure="上海",
#     start_date="2024-05-10",
#     end_date="2024-05-20",
#     time="10天",
#     preferences="Museum, Cafe",
#     partner="朋友",
#     details="",
#     )
# state["messages"][1] = HumanMessage(content="给我一个上海出发三日游的方案")
# state = process_user_input(state)
# # state["messages"].append(SystemMessage(content="你是一个Ai旅游助手,在这一步中你需要帮助完善需求"))
# print(state)
# state = process_user_input(state)
# print(state)
# state["messages"][1] = HumanMessage(content="我希望与我的女朋友一起去玩")
# # print()
# state = process_user_input(state)
# print(state)