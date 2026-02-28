from config.settings import settings
from mem0 import Memory
import os
from langchain_openai import ChatOpenAI

from src.service.api.chat import itinerary_chat

os.environ["OPENAI_API_KEY"] = settings.OPENAI_API_KEY
config = {
    "vector_store": {
        "provider": "milvus",
        "config": {
            "collection_name": "chat_history",
            "url": "http://localhost:19530",
            "token": "8e4b8ca8cf2c67",
        }
    }
}
m = Memory.from_config(config)
Filter = {
  "itinerary_name": "意大利之旅"
}
memories = m.search("意大利之旅", user_id="alice", agent_id="Travel_assistant", filters=Filter)["results"]
print(memories)
# messages = [
#     {"role": "user", "content": "I'm planning to watch a movie tonight. Any recommendations?"},
#     {"role": "assistant", "content": "How about a thriller movies? They can be quite engaging."},
#     {"role": "user", "content": "I’m not a big fan of thriller movies but I love sci-fi movies."},
#     {"role": "assistant", "content": "Got it! I'll avoid thriller recommendations and suggest sci-fi movies in the future."}
# ]
# m.add(messages, user_id="john", agent_id="Travel_assistant", metadata={"itinerary_name": "movie_recommendation"})
#
# query = "What should I watch tonight?"

# result = m.search(query, user_id="john")
# print(result)
# QWEN_API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
# QWEN_API_KEY = settings.DASHSCOPE_API_KEY
#
# model = ChatOpenAI(
#     model="qwen-plus",
#     api_key=QWEN_API_KEY,
#     base_url=QWEN_API_URL
# )
# result = model.invoke("给我一个上海出发三日游的方案")
# print(result)

# client = MemoryClient(api_key=settings.MEM0_API_KEY)
# messages = [
#     {"role": "user", "content": "Hi, I'm Alex. I'm a vegetarian and I'm allergic to nuts."},
#     {"role": "assistant", "content": "Hello Alex! I've noted that you're a vegetarian and have a nut allergy. I'll keep this in mind for any food-related recommendations or discussions."}
# ]
# client.add(messages, user_id="alex", output_format="v1.0")
# query = "What should I cook for dinner today?"
#
# response = client.search(query, user_id="alex", output_format="v1.0")
# client.add(messages=messages, user_id="user1", agent_id="agent1")
# print(response)