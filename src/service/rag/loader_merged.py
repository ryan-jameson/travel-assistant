import json
from typing import List
from langchain.schema import Document

def load_merged_docs(json_path: str) -> List[Document]:
    """
    从 merged_docs.json 中读取并构造 Document 列表。
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    docs = []
    for item in data:
        docs.append(Document(
            page_content=item["page_content"],
            metadata=item["metadata"]
        ))
    return docs

jsonPath = '/Users/charon/Desktop/University/Python/travel_assistant/data/processed/json/travel_guide_2025.2.25.json'
# print(load_merged_docs(jsonPath))