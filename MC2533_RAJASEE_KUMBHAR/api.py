import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi import FastAPI, Security, HTTPException, status, Depends, UploadFile, File
from fastapi.security.api_key import APIKeyHeader
from pydantic import BaseModel
from typing import List

from utils.api_keys import validate_api_key, log_api_request
from utils.rag_pipeline import ask_question
from utils.loader import load_documents
from utils.chunker import split_documents
from utils.retriever import create_vector_store
from utils.metadata import extract_metadata
from api_fusion import create_fused_dataset

app = FastAPI(
    title="NoticeSenseAI REST API",
    description="Programmatic access endpoints for NoticeSenseAI, secured via custom API Keys.",
    version="1.0.0"
)

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


async def get_api_key(api_key: str = Security(api_key_header)):
    """
    Dependency to validate the X-API-Key header.
    """
    if not api_key or not validate_api_key(api_key):
        log_api_request(None, "/unauthorized", "ANY", 401)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API Key. Please provide a valid 'X-API-Key' in the header."
        )
    return api_key


class AskRequest(BaseModel):
    question: str


@app.get("/")
async def root():
    """
    Welcome and API health check endpoint.
    """
    return {
        "name": "NoticeSenseAI API Gateway",
        "version": "1.0.0",
        "status": "online",
        "documentation": "/docs"
    }


@app.post("/api/ask")
async def api_ask_question(req: AskRequest, api_key: str = Security(get_api_key)):
    """
    Ask a question against uploaded notices using the LLM + RAG pipeline.
    """
    try:
        answer, docs = ask_question(req.question)
        sources = []
        for doc in docs:
            sources.append({
                "source": os.path.basename(doc.metadata.get("source", "Unknown")),
                "page": doc.metadata.get("page", 0) + 1,
                "content": doc.page_content
            })
        log_api_request(api_key, "/api/ask", "POST", 200)
        return {
            "question": req.question,
            "answer": answer,
            "sources": sources
        }
    except Exception as e:
        log_api_request(api_key, "/api/ask", "POST", 500)
        raise HTTPException(status_code=500, detail=f"Operation failed ({type(e).__name__}).")


@app.post("/api/fused-ask")
async def api_fused_ask_question(req: AskRequest, api_key: str = Security(get_api_key)):
    """
    Query the reviewed fused notice index.
    """
    try:
        from src.llm_rag import FusedRAGSystem
        rag = FusedRAGSystem()
        answer, docs, latency = rag.query(req.question)
        sources = []
        for doc in docs:
            sources.append({
                "source": doc.metadata.get("source", "Fused Notice"),
                "institution": doc.metadata.get("institution", "Unknown"),
                "category": doc.metadata.get("category", "General"),
                "notice_id": doc.metadata.get("notice_id"),
                "api_record_id": doc.metadata.get("api_record_id"),
                "source_url": doc.metadata.get("source_url"),
                "deadline": doc.metadata.get("deadline", "N/A"),
                "content_preview": doc.page_content[:300] + "..."
            })
        log_api_request(api_key, "/api/fused-ask", "POST", 200)
        return {
            "question": req.question,
            "answer": answer,
            "latency_ms": latency,
            "sources": sources
        }
    except Exception as e:
        log_api_request(api_key, "/api/fused-ask", "POST", 500)
        raise HTTPException(status_code=500, detail=f"Operation failed ({type(e).__name__}).")


@app.get("/api/fused-master-dataset")
async def api_get_master_fused_dataset(api_key: str = Security(get_api_key)):
    """
    Fetch the current fused notices and return missing values as JSON null.
    """
    try:
        csv_path = "data/fused_dataset.csv"
        if not os.path.exists(csv_path):
            raise FileNotFoundError("data/fused_dataset.csv does not exist.")
        import pandas as pd
        df = pd.read_csv(csv_path)
        records = df.astype(object).where(df.notna(), None).to_dict(orient="records")
        log_api_request(api_key, "/api/fused-master-dataset", "GET", 200)
        return {
            "total_records": len(records),
            "total_attributes": len(df.columns),
            "data": records
        }
    except Exception as e:
        log_api_request(api_key, "/api/fused-master-dataset", "GET", 500)
        raise HTTPException(status_code=500, detail=f"Operation failed ({type(e).__name__}).")


@app.get("/api/evaluation-results")
async def api_get_evaluation_results(api_key: str = Security(get_api_key)):
    """
    Fetch the empirical benchmark evaluation results (Set 1 & Set 2) and computed accuracy.
    """
    try:
        eval_csv = "report/llm_evaluation_results.csv"
        if not os.path.exists(eval_csv):
            raise FileNotFoundError("Evaluation CSV not found.")
        import pandas as pd
        df = pd.read_csv(eval_csv, keep_default_na=False)
        if len(df) != 20 or "Correctness" not in df:
            raise HTTPException(status_code=503, detail="The current benchmark has not been fully reviewed.")
        accuracy = {
            name: f"{group['Correctness'].eq('Correct').mean():.1%}"
            for name, group in df.groupby("System")
        }
        log_api_request(api_key, "/api/evaluation-results", "GET", 200)
        return {"total_queries_tested": df["Question_ID"].nunique(),
                "total_responses": len(df), "baseline_accuracy": accuracy.get("Original-only"),
                "enhanced_accuracy": accuracy.get("Fused"), "results": df.to_dict(orient="records")}
    except HTTPException:
        raise
    except Exception as e:
        log_api_request(api_key, "/api/evaluation-results", "GET", 500)
        raise HTTPException(status_code=500, detail=f"Operation failed ({type(e).__name__}).")


@app.get("/api/fused-data")
async def api_get_fused_data(locations: str, api_key: str = Security(get_api_key)):
    """
    Generate and fetch the fused 5-API geographic, weather, and university dataset.
    Provide locations as a comma-separated list.
    """
    loc_list = [loc.strip() for loc in locations.split(",") if loc.strip()]
    if not loc_list:
        log_api_request(api_key, "/api/fused-data", "GET", 400)
        raise HTTPException(status_code=400, detail="Invalid location list provided.")
    try:
        df = create_fused_dataset(loc_list)
        records = df.to_dict(orient="records")
        import math
        for record in records:
            for key, value in record.items():
                if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
                    record[key] = None
        log_api_request(api_key, "/api/fused-data", "GET", 200)
        return records
    except Exception as e:
        log_api_request(api_key, "/api/fused-data", "GET", 500)
        raise HTTPException(status_code=500, detail=f"Operation failed ({type(e).__name__}).")


@app.post("/api/upload")
async def api_upload_notice(file: UploadFile = File(...), api_key: str = Security(get_api_key)):
    """
    Upload a new PDF notice to rebuild the vector database and extract metadata.
    """
    if not file.filename or not Path(file.filename).suffix.lower() == ".pdf":
        log_api_request(api_key, "/api/upload", "POST", 400)
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    try:
        name = Path(file.filename).name
        with TemporaryDirectory(prefix="noticesense-api-upload-") as directory:
            path = Path(directory, name)
            with path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            documents = load_documents(directory)
        for doc in documents:
            doc.metadata["source"] = name
        if not documents:
            log_api_request(api_key, "/api/upload", "POST", 422)
            raise HTTPException(status_code=422, detail="No readable content found in PDF.")
            
        chunks = split_documents([doc for doc in documents if doc.page_content.strip()])
        if not chunks:
            log_api_request(api_key, "/api/upload", "POST", 422)
            raise HTTPException(status_code=422, detail="PDF has no selectable text.")
            
        create_vector_store(chunks)
        
        # Parse metadata
        meta_records = []
        for doc in documents:
            meta = extract_metadata(doc)
            meta_records.append({
                "source": os.path.basename(meta.get("source", "Unknown")),
                "page": meta.get("page", 0) + 1,
                "category": meta.get("category", "General"),
                "contains_deadline": meta.get("contains_deadline", False),
                "deadline": meta.get("deadline", None)
            })
            
        log_api_request(api_key, "/api/upload", "POST", 200)
        return {
            "message": f"Successfully processed '{file.filename}' and rebuilt vector store.",
            "notice_metadata": meta_records
        }
    except HTTPException:
        raise
    except Exception as e:
        log_api_request(api_key, "/api/upload", "POST", 500)
        raise HTTPException(status_code=500, detail=f"Operation failed ({type(e).__name__}).")
