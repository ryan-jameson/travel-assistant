from config.settings import settings
import os
from typing_extensions import Any
from langchain_core.tools import tool
from typing import Annotated
from langchain_community.tools import TavilySearchResults
os.environ["TAVILY_API_KEY"] = settings.TAVILY_API_KEY

@tool
def web_search(
        keywords: Annotated[str, "要搜索的关键词，根据你当前的任务目标确定，尽量精确和详细"],
        max_results: Annotated[int, "最多返回多少条搜索结果。如果返回的搜索结果没有太多有用信息，可以指定返回更多搜索结果"] = 10
)-> dict[str, Any]:
    """网络搜索工具。在搜索引擎上搜索关键词，返回指定数目的搜索结果，每个结果包含网页的标题、链接和开头内容。"""
    Tool = TavilySearchResults(
        max_results=max_results,
        include_answer=True,
        include_raw_content=True,
        include_images=True,
        search_depth="advanced",
    )
    result = Tool.invoke({'query': keywords})
    return {"messages" : result}

# result = web_search.invoke("巴黎旅游攻略")
# print(result)