import sys
import types
from functools import cache
from pathlib import Path
from typing import List
from langchain_core.embeddings import Embeddings


def ensure_chromadb_telemetry_disabled() -> None:
    """
    Avoid importing ChromaDB's unused OTLP gRPC telemetry exporter when
    grpcio native binaries are unavailable or restricted by host policy.
    """
    mod_name = "opentelemetry.exporter.otlp.proto.grpc.trace_exporter"
    if mod_name not in sys.modules:
        try:
            __import__(mod_name)
        except Exception:
            stub = types.ModuleType(mod_name)
            stub.OTLPSpanExporter = object
            sys.modules[mod_name] = stub


class ONNXMiniLMEmbeddings(Embeddings):
    """
    LangChain Embeddings wrapper around Chroma's ONNXMiniLM_L6_V2
    (all-MiniLM-L6-v2, 384-dimensional dense vectors via onnxruntime).
    """

    def __init__(self):
        ensure_chromadb_telemetry_disabled()
        from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
        self._ef = ONNXMiniLM_L6_V2()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        vecs = self._ef(texts)
        return [list(map(float, v)) for v in vecs]

    def embed_query(self, text: str) -> List[float]:
        vecs = self._ef([text])
        return list(map(float, vecs[0]))


@cache
def get_embedding_model() -> Embeddings:
    """
    Load the all-MiniLM-L6-v2 embedding model (HuggingFace PyTorch backend,
    with automatic fallback to ONNXRuntime MiniLM-L6-v2 if PyTorch DLLs are
    unavailable on the host).
    """
    try:
        from huggingface_hub import try_to_load_from_cache
        from langchain_huggingface import HuggingFaceEmbeddings
        model = "sentence-transformers/all-MiniLM-L6-v2"
        weights = try_to_load_from_cache(model, "model.safetensors")
        return HuggingFaceEmbeddings(
            model_name=str(Path(weights).parent) if isinstance(weights, str) else model,
            model_kwargs={"device": "cpu"}
        )
    except Exception:
        return ONNXMiniLMEmbeddings()
