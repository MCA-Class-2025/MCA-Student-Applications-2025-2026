from langchain_community.document_loaders import PyPDFLoader
import os


def load_documents(folder_path):
    """
    Load all PDF documents from a folder.
    Returns a list of LangChain Document objects.
    """

    documents = []

    if not os.path.exists(folder_path):
        return documents

    for filename in os.listdir(folder_path):

        if filename.endswith(".pdf"):

            file_path = os.path.join(folder_path, filename)

            loader = PyPDFLoader(file_path)

            docs = loader.load()

            documents.extend(docs)

    return documents