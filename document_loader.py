import os
from langchain_community.document_loaders import PyPDFLoader, UnstructuredWordDocumentLoader, UnstructuredExcelLoader

def load_documents(folder_path):
    """Loads documents from a folder and returns LangChain Document objects."""
    docs = []
    for file in os.listdir(folder_path):
        file_path = os.path.join(folder_path, file)
        try:
            if file.lower().endswith(".pdf"):
                loader = PyPDFLoader(file_path)
            elif file.lower().endswith(".docx"):
                loader = UnstructuredWordDocumentLoader(file_path)
            elif file.lower().endswith(".xlsx"):
                loader = UnstructuredExcelLoader(file_path)
            else:
                continue
            loaded_docs = loader.load()
            for d in loaded_docs:
                d.metadata["file_path"] = file_path
            docs.extend(loaded_docs)
        except Exception as e:
            print(f"⚠️ Could not process {file}: {e}")
    return docs
