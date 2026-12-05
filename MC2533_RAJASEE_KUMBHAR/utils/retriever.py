from utils.embeddings import ensure_chromadb_telemetry_disabled, get_embedding_model
from uuid import uuid4

ensure_chromadb_telemetry_disabled()
from langchain_chroma import Chroma


VECTOR_DB_PATH = "vectorstore"


def create_vector_store(chunks, session_only=False):
    """
    Create a Chroma vector database for uploaded PDF notice chunks.
    """
    embedding_model = get_embedding_model()
    vectorstore = Chroma(
        collection_name=f"upload_{uuid4().hex}" if session_only else "noticesense_uploaded_pdf",
        embedding_function=embedding_model, persist_directory=None if session_only else VECTOR_DB_PATH,
    )
    previous = vectorstore.get()["ids"]
    vectorstore.add_documents(chunks)
    if previous:
        vectorstore.delete(ids=previous)
    return vectorstore


def load_vectorstore():
    """
    Load existing vector database.
    """
    embedding_model = get_embedding_model()
    return Chroma(
        persist_directory=VECTOR_DB_PATH,
        collection_name="noticesense_uploaded_pdf",
        embedding_function=embedding_model
    )


def get_retriever(store=None):
    vectorstore = store if store is not None else load_vectorstore()
    retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": 5,
            "fetch_k": 20,
            "lambda_mult": 0.5
        }
    )
    return retriever
