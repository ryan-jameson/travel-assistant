import os
import csv
import json
from langchain.schema import Document
from typing import List


def load_markdown_files(md_folder: str) -> List[Document]:
    """
    遍历指定文件夹下的 .md 文件，将其文本内容和基本 metadata 读取到 Document 对象中
    """
    md_docs = []
    for filename in os.listdir(md_folder):
        if filename.endswith(".md"):
            file_path = os.path.join(md_folder, filename)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            # 构建基础的 Document
            doc = Document(
                page_content=content,
                metadata={
                    "filename": filename,
                    "doc_type": "md"
                }
            )
            md_docs.append(doc)
    return md_docs


def load_csv_info(csv_path: str) -> dict:
    """
    读取 CSV 文件，返回一个 {md_filename: row_data} 的映射。
    假设 CSV 中有一列 'md_filename' 指向对应的 .md 文件
    """
    csv_data = {}
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            md_filename = row["标题"]  # 假设 CSV 有这个字段
            # 也可以把所有字段都存下来
            csv_data[md_filename] = {
                "location": row.get("\ufeff位置"),
                "play_method": row.get("玩法"),
                "days": row.get("天数"),
                "cost_per_person": row.get("花费（人均）"),
                "companion": row.get("同行人"),
                "link": row.get("链接"),
                # ... 视具体情况而定
            }
    return csv_data


def merge_md_and_csv(md_docs: List[Document], csv_map: dict) -> List[Document]:
    """
    将能够匹配的 .md 文档与 CSV 信息合并成一个 Document。
    如果没有匹配也保留独立的 Document。
    """
    merged_docs = []

    for doc in md_docs:
        filename = doc.metadata.get("filename")
        filename_without_ext = os.path.splitext(filename)[0]
        if filename_without_ext in csv_map.keys():
            # 找到对应的 CSV 信息
            csv_info = csv_map[filename_without_ext]
            # print(csv_info)
            # 合并 metadata
            merged_metadata = {
                **doc.metadata,
                **csv_info,  # 将 CSV 信息平铺或嵌套放进去
            }
            # 也可以考虑把 CSV 信息拼接进文本开头/结尾
            # e.g. 在文本前面插入一段描述
            merged_text = f"""
【攻略元信息】
- 位置: {csv_info.get('location')}
- 玩法: {csv_info.get('play_method')}
- 天数: {csv_info.get('days')}
- 人均花费: {csv_info.get('cost_per_person')}
- 同行人: {csv_info.get('companion')}

【攻略正文】
{doc.page_content}
"""
            merged_doc = Document(
                page_content=merged_text.strip(),
                metadata=merged_metadata
            )
            merged_docs.append(merged_doc)
        else:
            # 没有匹配到 CSV，就把原文档直接放入
            merged_docs.append(doc)

    # 还要检查有没有 CSV 行没有匹配到 .md
    # 如果 CSV 里有一些 filename 不存在于 md_docs
    # 你也可以把它们单独生成Document
    all_md_filenames = [doc.metadata.get("filename") for doc in md_docs]
    for csv_filename, csv_info in csv_map.items():
        if csv_filename not in all_md_filenames:
            # 创建一个只有CSV文本的Document
            doc_text = f"""
【攻略元信息】
- 位置: {csv_info.get('location')}
- 玩法: {csv_info.get('play_method')}
- 天数: {csv_info.get('days')}
- 人均花费: {csv_info.get('cost_per_person')}
- 同行人: {csv_info.get('companion')}

【正文缺失】
此条元信息没有对应的 .md 攻略文本。
"""
            doc = Document(
                page_content=doc_text.strip(),
                metadata={
                    "filename": csv_filename,
                    "doc_type": "csv_only",
                    **csv_info
                }
            )
            merged_docs.append(doc)

    return merged_docs

def save_merged_docs_to_json(merged_docs: List[Document], output_path: str):
    """
    将合并后的文档列表序列化为 JSON 文件保存到本地。
    """
    data_to_store = []
    for doc in merged_docs:
        data_to_store.append({
            "page_content": doc.page_content,
            "metadata": doc.metadata
        })
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data_to_store, f, ensure_ascii=False, indent=2)

def build_merged_docs(md_folder: str, csv_path: str, output_path: str):
    """
    读取并合并 .md 与 .csv，然后保存结果为 JSON。
    """
    # 1. 加载 .md
    md_docs = load_markdown_files(md_folder)
    # 2. 加载 CSV
    csv_map = load_csv_info(csv_path)
    # 3. 合并
    merged_docs = merge_md_and_csv(md_docs, csv_map)
    # 4. 保存为 JSON
    save_merged_docs_to_json(merged_docs, output_path)

if __name__ == "__main__":
    # 假设你的原始 .md 在 "data/raw/" 文件夹，csv 在 "data/raw/info.csv"
    # 输出保存到 "data/processed/merged_docs.json"
    build_merged_docs(
        md_folder="/Users/charon/Desktop/University/Python/travel_assistant/data/raw/Markdown_/",
        csv_path="/Users/charon/Desktop/University/Python/travel_assistant/data/processed/csv/merged_info.csv",
        output_path="/Users/charon/Desktop/University/Python/travel_assistant/data/processed/json/merged_docs.json"
    )

# mdFolder = '/Users/charon/Desktop/University/Python/travel_assistant/data/raw/Markdown_/'
# csvPath = '/Users/charon/Desktop/University/Python/travel_assistant/data/processed/csv/merged_info.csv'
# jsonPath = '/Users/charon/Desktop/University/Python/travel_assistant/data/processed/json/merged_docs.json'
# build_merged_docs(mdFolder, csvPath, jsonPath)
