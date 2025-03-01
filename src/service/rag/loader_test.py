import os
import csv
import json
from typing import List, Dict
from langchain.schema import Document


############################################
# 1) 去除 Markdown 符号 + 2) 生成 doc_id
############################################
def clean_text_and_set_doc_id(md_text: str) -> (str, str):
    """
    对Markdown文本做清洗，并根据结果生成 doc_id
    返回 (clean_text, doc_id)
    """
    from cleaner import remove_markdown_syntax  # 你可以把 remove_markdown_syntax 放到一个 cleaner.py
    from cleaner import generate_doc_id_from_text

    clean_text = remove_markdown_syntax(md_text)
    doc_id = generate_doc_id_from_text(clean_text)
    return clean_text, doc_id


############################################
# 2) 加载 CSV 映射
############################################
def load_csv_info(csv_path: str) -> Dict[str, dict]:
    """
    读取 CSV 文件，返回 {md_filename: row_data} 的映射.
    假设 CSV 里有列'标题' 与 .md 文件名对应
    """
    csv_data = {}
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            md_filename = row["标题"]  # 这里要和你的 CSV 中真实列名一致
            csv_data[md_filename] = {
                "location": row.get("\ufeff位置"),
                "play_method": row.get("玩法"),
                "days": row.get("天数"),
                "cost_per_person": row.get("花费（人均）"),
                "companion": row.get("同行人"),
                "link": row.get("链接")
            }
            # print(csv_data)
    return csv_data


############################################
# 3) 合并 .md 与 CSV
############################################
def merge_md_and_csv(md_folder: str, csv_path: str) -> List[Document]:
    """
    读取 md_folder 下的所有 .md 文件 + csv_path,
    对 md 文本做markdown清洗 + doc_id 生成,
    最终合并信息到 Document 列表
    """
    # 1) 获取 CSV 映射
    csv_map = load_csv_info(csv_path)

    # 2) 扫描 .md 文件
    md_docs = []
    for filename in os.listdir(md_folder):
        if filename.endswith(".md"):
            file_path = os.path.join(md_folder, filename)
            with open(file_path, 'r', encoding='utf-8') as f:
                original_md_text = f.read()

            # -- (a) 清洗 & 生成 doc_id
            clean_text, doc_id = clean_text_and_set_doc_id(original_md_text)

            # -- (b) 根据 filename 查找 CSV 信息
            # 有时 .md filename = "xxx.md", CSV 里记录的是 "xxx"
            # print(csv_key)
            # 如果CSV存的是不带.md,
            csv_key = filename.replace(".md","") #视具体情况
            # print(csv_key)

            # 取出 CSV row_data
            row_data = csv_map.get(csv_key, None)
            # print(row_data)
            if row_data:
                # 拼合: CSV 信息 + 清洗后正文
                merged_page_content = f"""
【攻略元信息】
- 位置: {row_data.get('location')}
- 玩法: {row_data.get('play_method')}
- 天数: {row_data.get('days')}
- 人均花费: {row_data.get('cost_per_person')}
- 同行人: {row_data.get('companion')}
- 链接: {row_data.get('link')}

【攻略正文】
{clean_text}
"""
                # print(merged_page_content)
                # 合并 metadata
                merged_metadata = {
                    "filename": filename,
                    "doc_type": "md",
                    "doc_id": doc_id,  # 将doc_id写入metadata
                    **row_data
                }
            else:
                # 没有找到对应 CSV 行
                merged_page_content = clean_text
                merged_metadata = {
                    "filename": filename,
                    "doc_type": "md",
                    "doc_id": doc_id
                }

            md_docs.append(Document(
                page_content=merged_page_content.strip(),
                metadata=merged_metadata
            ))

#     # 3) 对 CSV 中没有匹配到 .md 的部分，也生成独立 Document
#     all_md_filenames = set(os.listdir(md_folder))
#     for key, row_data in csv_map.items():
#         # 视情况看 key 里有没有 ".md"
#         if key not in all_md_filenames:
#             # 可能 .md 不存在, 也要做成一个doc
#             # doc_id 可用 row_data 的拼合hash:
#             row_text = f"""
# 【攻略元信息】
# - 位置: {row_data.get('location')}
# - 玩法: {row_data.get('play_method')}
# - 天数: {row_data.get('days')}
# - 人均花费: {row_data.get('cost_per_person')}
# - 同行人: {row_data.get('companion')}
# - 链接: {row_data.get('link')}
#
# 【正文缺失】.md 文件不存在
# """
#             clean_text, doc_id = clean_text_and_set_doc_id(row_text)
#             doc = Document(
#                 page_content=clean_text,
#                 metadata={
#                     "filename": key,
#                     "doc_type": "csv_only",
#                     "doc_id": doc_id,
#                     **row_data
#                 }
#             )
#             md_docs.append(doc)

    return md_docs


############################################
# 4) 保存到 JSON
############################################
def save_merged_docs_to_json(docs: List[Document], output_path: str):
    data_to_store = []
    for doc in docs:
        data_to_store.append({
            "page_content": doc.page_content,
            "metadata": doc.metadata
        })
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data_to_store, f, ensure_ascii=False, indent=2)


############################################
# 5) 整合的主函数
############################################
def build_cleaned_and_merged_docs(md_folder: str, csv_path: str, output_path: str):
    merged_docs = merge_md_and_csv(md_folder, csv_path)
    save_merged_docs_to_json(merged_docs, output_path)


if __name__ == "__main__":
    # 在你的终端或脚本中执行:
    build_cleaned_and_merged_docs(
        md_folder="/Users/charon/Desktop/University/Python/travel_assistant/data/raw/Markdown_2025.2.25",
        csv_path="/Users/charon/Desktop/University/Python/travel_assistant/data/raw/csv/info_2025.2.25.csv",
        output_path="/Users/charon/Desktop/University/Python/travel_assistant/data/processed/json/travel_guide/travel_guide_2025.2.25.json"
    )