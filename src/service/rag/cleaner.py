import hashlib
import re

def remove_markdown_syntax(text: str) -> str:
    """
    使用简单的正则去除markdown符号:
    1) 去除类似 ####、###、##、# 的标题标记
    2) 去除多余的换行
    3) 你也可以加入更多规则，例如去除 *** 分隔线、去除 > 引用符号 等
    """
    # 1) 移除 # 号标题，如 #### title、## title
    text = re.sub(r'#+\s*', '', text)
    # 2) 把连续换行转为一个空格，或者干脆去除
    text = re.sub(r'[\r\n]+', ' ', text)
    # 也可以清洗列表符号、特殊字符等，视实际需求增减
    return text.strip()

def generate_doc_id_from_text(clean_text: str) -> str:
    """
    对清洗后的文本生成一个MD5，用于标识文档唯一性
    """
    return hashlib.md5(clean_text.encode('utf-8')).hexdigest()