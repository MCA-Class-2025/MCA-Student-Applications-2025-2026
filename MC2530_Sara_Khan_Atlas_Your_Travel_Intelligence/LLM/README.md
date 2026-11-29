Atlas — LLM and AI Copilot

Overview
The LLM module powers Atlas's AI Copilot. It uses a hybrid approach combining Retrieval-Augmented Generation (RAG) with direct Pandas-based dataset analysis to answer travel and attraction questions.

Technologies
- Qwen 2.5 3B (Ollama): Generates natural-language answers from retrieved context.
- Sentence Transformers (all-MiniLM-L6-v2): Converts attraction records and questions into embeddings.
- FAISS: Retrieves semantically relevant attraction records.
- Pandas and NumPy: Handle filtering, counts, rankings and similarity scoring.

How It Works
1. Loads the enriched CSV, falling back to the master Excel workbook and then the original CSV.
2. Converts selected attraction fields into text records.
3. Generates normalized embeddings and stores them in a FAISS index.
4. Saves matching text and location metadata in data/rag_documents.json.
5. Detects explicitly mentioned countries and filters retrieval candidates when a country is specified.
6. Sends retrieved context and the question to Qwen through Ollama to generate a grounded response.

Hybrid Answering
- Structured answers: Pandas handles category/location lookups, category counts, country comparisons and country rankings directly from the dataset.

- RAG answers: FAISS retrieves relevant records for open-ended questions, and Qwen generates an answer using that context.

Main Files
- LLM/rag_engine.py — retrieval, structured analytics and response generation.
- data/faiss_attractions.index — vector index.
- data/rag_documents.json — indexed text and metadata.
- data/travel_attractions_enriched.csv — preferred dataset source.
- data/travel_attractions_master.xlsx — fallback workbook (Attractions sheet).
- data/travel_attractions_1500.csv — original dataset fallback.

Index Maintenance
The build_index() function creates or refreshes the FAISS index and JSON metadata. load_index_data() checks that the files exist and that the index count matches the metadata count, rebuilding when required. Rebuild the index after changing the source dataset.

Requirements
The module requires its Python dependencies, project dataset, FAISS index/metadata (or permission to build them), a running Ollama service and the qwen2.5:3b model.
Important Notes
- Responses are grounded in the curated project dataset, not a complete worldwide attraction inventory.
- Structured counts and rankings are calculated from the loaded dataset.
- Semantic retrieval can return imperfect matches; verify important answers against source records.
- The LLM module uses existing enrichment fields. It does not call the five Fusion APIs.