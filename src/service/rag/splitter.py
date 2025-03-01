from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from typing import List

def split_documents(documents: List[Document],
                    chunk_size: int = 1000,
                    chunk_overlap: int = 100) -> List[Document]:
    """
    将每个 Document 的 page_content 分割成更小的 chunk。
    每个 chunk 保留原始 metadata。
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    splitted_docs = []
    for doc in documents:
        chunks = splitter.split_text(doc.page_content)
        for chunk in chunks:
            splitted_docs.append(
                Document(
                    page_content=chunk,
                    metadata=doc.metadata
                )
            )
    return splitted_docs


def split_text(text: str, max_length: int = 1000, overlap: int = 200) -> list:
    """
    将文本拆分成多个块，每个块长度不超过 max_length 字符，
    并在相邻块之间保留 overlap 长度的重叠部分，以增强上下文连续性。

    拆分策略：
      1. 先按换行符拆分为段落。
      2. 对于单个段落，如果其长度超过 max_length，则采用滑动窗口方式拆分。
      3. 否则，尝试将多个段落聚合为一个块；若聚合后超过 max_length，则将当前块输出，并保留末尾 overlap 作为下一个块的开头。

    返回：
      - 一个字符串列表，每个字符串为一个文本块。
    """
    if not text:
        return []

    paragraphs = [para.strip() for para in text.split("\n") if para.strip()]
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        # 如果单个段落过长，则直接对该段落进行滑动窗口拆分
        if len(para) > max_length:
            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = ""
            start = 0
            while start < len(para):
                end = start + max_length
                chunk_piece = para[start:end]
                chunks.append(chunk_piece.strip())
                start = end - overlap  # 保留重叠部分
            continue

        # 聚合段落
        if not current_chunk:
            current_chunk = para
        else:
            candidate = current_chunk + "\n" + para
            if len(candidate) <= max_length:
                current_chunk = candidate
            else:
                chunks.append(current_chunk.strip())
                # 保留当前块的尾部 overlap 部分
                overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                current_chunk = overlap_text + "\n" + para
                # 如果新的 current_chunk 仍超长，则采用滑动窗口拆分
                if len(current_chunk) > max_length:
                    while len(current_chunk) > max_length:
                        chunk_piece = current_chunk[:max_length]
                        chunks.append(chunk_piece.strip())
                        current_chunk = current_chunk[max_length - overlap:]
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks

