from langchain_community.document_loaders import DirectoryLoader, UnstructuredMarkdownLoader, CSVLoader


def load_markdown_files(file_path: str):
    # 定义加载器
    loader = DirectoryLoader(
        file_path,
        glob='**/*.md',
        loader_cls=UnstructuredMarkdownLoader,
        show_progress=True,
        use_multithreading = True,
        silent_errors=True
    )

    # 加载文档
    documents = loader.load()

    return documents

def load_csv_files(file_path: str):
    # 定义加载器
    loader = CSVLoader(file_path)

    # 加载文档
    documents = loader.load()

    return documents
Markdown_file_path = '/Users/charon/Desktop/University/Python/travel_assistant/data/raw/Markdown_/'
csv_file_path = '/Users/charon/Desktop/University/Python/travel_assistant/data/raw/csv/merged_info.csv'
Documents_markdown = load_markdown_files(Markdown_file_path)
Documents_csv = load_csv_files(csv_file_path)
print(len(Documents_csv))
