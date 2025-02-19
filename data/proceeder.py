import pandas as pd

def clean_csv(csv_path: str) -> pd.DataFrame:
    """
    清理 CSV 文件，去除空行、重复行，并重置索引。

    :param csv_path: CSV 文件路径
    :return: 清理后的 DataFrame
    """
    # 1. 读取 CSV 文件
    df = pd.read_csv(csv_path, header=None)
    # print(df)

    # 2. 去除空行
    df.dropna(thresh=2)

    # 3. 去除重复行
    df.drop_duplicates(inplace=True)

    # 4. 去除含有列名的行
    df = df[~df[0].astype(str).str.contains("column1", na=False)]

    return df

info_0_path = "/Users/charon/Desktop/University/Python/travel_assistant/data/raw/csv/info_0.csv"
info_1_path = "/Users/charon/Desktop/University/Python/travel_assistant/data/raw/csv/info_1.csv"
info_0 = clean_csv(info_0_path)
info_1 = clean_csv(info_1_path)

merged_df = pd.concat([info_0, info_1], axis=0, join='outer', ignore_index=True)
merged_df.drop_duplicates(inplace=True)
# print(merged_df)
merged_df.dropna(thresh=2, inplace=True)
merged_df.to_csv("/Users/charon/Desktop/University/Python/travel_assistant/data/processed/csv/merged_info.csv", encoding='utf_8_sig', index=False, header=False)