import pandas as pd

class FusedDatasetRAG:
    def __init__(self, api_key: str, embedding_model: str):
        self.api_key=api_key; self.embedding_model=embedding_model; self.vectorstore=None

    def build(self, df: pd.DataFrame):
        if df.empty or not self.api_key:
            self.vectorstore=None; return
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        from langchain_core.documents import Document
        from langchain_chroma import Chroma
        embeddings=GoogleGenerativeAIEmbeddings(model=self.embedding_model, google_api_key=self.api_key)
        docs=[]
        for _,r in df.iterrows():
            text=(f"Name: {r.name}. Type: {r.item_type}. Category: {r.category}. Subcategory: {r.subcategory}. "
                  f"Rating: {r.rating}. Price: {r.price_per_person} {r.price_unit}. Tags: {r.tags}. Address: {r.address}. "
                  f"Coordinates: {r.lat}, {r.lon}. Source: {r.source}.")
            docs.append(Document(page_content=text, metadata={'item_id':str(r.item_id),'item_type':str(r.item_type),'source':str(r.source)}))
        self.vectorstore=Chroma(collection_name='tripease_fused', embedding_function=embeddings)
        self.vectorstore.add_documents(docs)

    def retrieve(self, query: str, k: int=6):
        if self.vectorstore is None: return []
        return self.vectorstore.similarity_search(query,k=k)
