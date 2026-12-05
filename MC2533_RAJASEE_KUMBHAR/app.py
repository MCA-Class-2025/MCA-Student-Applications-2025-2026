"""
=============================================================================
Module: app.py
Project: NoticeSenseAI
Description: Streamlit interactive web application integrating Dual-Mode RAG
             (PDF circulars & Fused Knowledge Base), Dataset Fusion Explorer,
             Interactive EDA Visualizations Dashboard, and LLM Evaluation Matrix.
=============================================================================
"""

import os
import re
import json
import time
import pandas as pd
import streamlit as st
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib

from utils.loader import load_documents
from utils.chunker import split_documents
from utils.retriever import create_vector_store
from utils.rag_pipeline import ask_question
from utils.metadata import extract_metadata
from utils.api_keys import (
    load_api_keys,
    generate_api_key,
    revoke_api_key,
    load_analytics
)




# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="NoticeSenseAI - College Circular & Deadline Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================
if "history" not in st.session_state:
    st.session_state.history = []
if "fused_history" not in st.session_state:
    st.session_state.fused_history = []
if "processed" not in st.session_state:
    st.session_state.processed = False
if "last_files" not in st.session_state:
    st.session_state.last_files = []
if "notices_metadata" not in st.session_state:
    st.session_state.notices_metadata = []


# =============================================================================
# PROCESS UPLOADED PDF NOTICES
# =============================================================================
def process_uploaded_files(uploaded_files):
    with TemporaryDirectory(prefix="noticesense-upload-") as directory:
        for uploaded_file in uploaded_files:
            Path(directory, Path(uploaded_file.name).name).write_bytes(uploaded_file.getvalue())
        documents = load_documents(directory)
    for doc in documents:
        doc.metadata["source"] = Path(doc.metadata["source"]).name
    chunks = split_documents([doc for doc in documents if doc.page_content.strip()])
    if not chunks:
        st.error("No selectable PDF text found.")
        return False
    st.session_state.upload_store = create_vector_store(chunks, session_only=True)
    st.session_state.notices_metadata = [
        {**extract_metadata(doc), "text": doc.page_content} for doc in documents
    ]
    return True


# =============================================================================
# SIDEBAR
# =============================================================================
with st.sidebar:
    st.title("🎓 NoticeSenseAI")
    st.caption("AI-Powered College Circular & Deadline Assistant")
    st.markdown("---")

    st.header("📂 Upload PDF Circulars")
    uploaded_files = st.file_uploader(
        "Upload one or more PDF notices",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:
        current_files = sorted((file.name, hashlib.sha256(file.getvalue()).hexdigest()) for file in uploaded_files)
        if current_files != st.session_state.last_files:
            st.session_state.last_files = current_files
            st.session_state.processed = False

        if not st.session_state.processed:
            with st.spinner("Processing uploaded notices..."):
                try:
                    success = process_uploaded_files(uploaded_files)
                except Exception as error:
                    st.error(f"Could not process the uploaded PDFs ({type(error).__name__}).")
                    success = False
            if success:
                st.session_state.processed = True
                st.success("✅ Notices processed successfully!")

    st.markdown("---")
    st.header("📌 Project Details")
    st.write("**Candidate:** Rajasee Kumbhar (MCA)")
    st.write("**Institution:** SNDT Women's University, Mumbai")
    st.write("**Architecture:** Dual-mode RAG with four data sources")
    
    st.markdown("---")
    st.info("""
    **Technology Stack:**
    • LangChain & ChromaDB
    • HuggingFace Embeddings
    • Groq LLM Inference
    • Streamlit & FastAPI
    • Nominatim & Open-Meteo
    • Hipo Universities
    """)


# =============================================================================
# MAIN NAVIGATION TABS (5 TABS COVERING COMPLETE SYLLABUS)
# =============================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎓 NoticeSenseAI Assistant",
    "🔗 Dataset Fusion & Validation",
    "📊 EDA & Visualizations",
    "🔬 LLM Evaluation Benchmark",
    "🔑 API Key & Playground"
])


# =============================================================================
# TAB 1: NOTICESENSEAI ASSISTANT (DUAL-MODE RAG)
# =============================================================================
with tab1:
    st.title("🎓 NoticeSenseAI: Intelligent Academic Assistant")
    st.markdown("Ask about your uploaded PDFs or use the reviewed notice corpus with campus-date API context.")
    st.markdown("---")

    # Mode Selector
    rag_mode = st.radio(
        "Select Knowledge Retrieval Mode:",
        ["🔍 Search Fused Notice Knowledge Base",
         "📄 Query Uploaded PDF Notice(s)"],
        horizontal=True
    )

    if "Fused" in rag_mode:
        st.subheader("🌐 Fused Multi-API Academic Knowledge Base")
        st.write("Includes reviewed notices from SNDT Women’s University, VJTI and IIT Bombay.")
        
        from src.llm_evaluation import build_benchmark_questions

        sample_questions = build_benchmark_questions()["Question"].tolist()

        selected_sample = st.selectbox("💡 Select a sample evaluation query (or type below):", ["-- Select a sample question --"] + sample_questions)
        default_q = selected_sample if selected_sample != "-- Select a sample question --" else ""
        
        fused_query = st.text_input("Ask a question on circulars, deadlines, fees, weather, or campus profiles:", value=default_q, placeholder="e.g. What documents do I need for MCA admission at SNDT?")
        
        if st.button("🚀 Ask Fused AI Assistant", type="primary"):
            if not fused_query.strip():
                st.warning("Please enter a question.")
            else:
                try:
                    with st.spinner("Searching Fused ChromaDB Vector Store & Querying LLM..."):
                        from src.llm_rag import FusedRAGSystem
                        fused_rag = FusedRAGSystem()
                        ans, docs, latency = fused_rag.query(fused_query)
                        # Clean think traces if any
                        clean_ans = re.sub(r"<think>.*?</think>", "", ans, flags=re.DOTALL).strip()

                    st.markdown("### 🤖 Grounded AI Response")
                    st.success(clean_ans)
                    st.caption(f"⚡ Retrieval & Inference Latency: **{latency} ms**")

                    # Download button
                    st.download_button(
                        label="⬇ Download Response",
                        data=clean_ans,
                        file_name="NoticeSenseAI_Response.txt",
                        mime="text/plain"
                    )

                    # Source Citations Expander
                    st.markdown("---")
                    st.markdown("#### 📚 Retrieved Source Knowledge Documents")
                    for idx, doc in enumerate(docs, start=1):
                        with st.expander(f"📄 Source Record {idx}: {doc.metadata.get('source', 'Fused Notice')} ({doc.metadata.get('institution', 'University')})"):
                            st.write(f"**Category:** {doc.metadata.get('category', 'General')} | **Deadline:** {doc.metadata.get('deadline', 'N/A')}")
                            st.text(doc.page_content)

                    st.session_state.fused_history.append({"question": fused_query, "answer": clean_ans})

                except Exception as e:
                    st.error(f"Fused Q&A failed ({type(e).__name__}). Check the local model and Groq configuration.")

        # Fused History
        if st.session_state.fused_history:
            st.markdown("---")
            st.markdown("#### 🕒 Conversation History")
            for h_idx, item in enumerate(reversed(st.session_state.fused_history), start=1):
                with st.expander(f"Query {h_idx}: {item['question']}"):
                    st.write(item['answer'])

    else:
        # Uploaded PDF Query Mode
        st.subheader("📄 Uploaded PDF Notice Q&A")
        
        # Display notice metadata dashboard if processed
        if st.session_state.processed and st.session_state.notices_metadata:
            st.markdown("#### 📊 Extracted Notice Insights")
            c1, c2 = st.columns(2)
            with c1:
                categories = [m["category"] for m in st.session_state.notices_metadata]
                st.write("**Notice Categories Distribution**")
                st.bar_chart(pd.Series(categories).value_counts())
            with c2:
                deadlines_list = [
                    {"Source": m["source"], "Deadline": m["deadline"], "Snippet": m["text"][:120] + "..."}
                    for m in st.session_state.notices_metadata if m["contains_deadline"] and m["deadline"]
                ]
                st.write("**Detected Deadlines**")
                if deadlines_list:
                    st.dataframe(pd.DataFrame(deadlines_list), width="stretch", hide_index=True)
                else:
                    st.info("No explicit deadlines found in uploaded PDF.")

        pdf_query = st.text_input("Ask a question about your uploaded PDF notice:", placeholder="e.g. What documents are required for admission?")
        if st.button("📄 Ask PDF AI"):
            if not pdf_query.strip():
                st.warning("Please enter a question.")
            elif not uploaded_files or not st.session_state.processed:
                st.warning("Please upload and process a PDF notice first via the sidebar.")
            else:
                try:
                    with st.spinner("Searching document chunks..."):
                        answer, docs = ask_question(pdf_query, store=st.session_state.upload_store)
                    st.markdown("### 🤖 Response")
                    st.success(answer)
                    st.markdown("#### 📄 Supporting Chunks")
                    for i, doc in enumerate(docs, start=1):
                        with st.expander(f"Source Chunk {i} (Page {doc.metadata.get('page', 0)+1})"):
                            st.write(doc.page_content)
                except Exception as e:
                    st.error(f"Error querying notice PDF: {e}")


# =============================================================================
# TAB 2: DATASET FUSION & VALIDATION EXPLORER
# =============================================================================
with tab2:
    st.title("🔗 Multi-Source Dataset Fusion & Validation Explorer")
    st.markdown("Inspect the **Original Academic Notices Dataset**, **API Dataset**, and **Master Fused Dataset**.")
    st.markdown("---")

    fused_csv = "data/fused_dataset.csv"
    orig_csv = "data/original_dataset.csv"
    api_csv = "data/api_dataset.csv"

    # Dataset Comparison Metrics
    st.subheader("📊 Dataset Comparison Matrix (Part C)")
    if os.path.exists(fused_csv) and os.path.exists(orig_csv) and os.path.exists(api_csv):
        df_fused = pd.read_csv(fused_csv)
        df_orig = pd.read_csv(orig_csv)
        df_api = pd.read_csv(api_csv)

        new_cols = len(df_fused.columns) - len(df_orig.columns)
        lost_rows = len(set(df_orig["Notice_ID"]) - set(df_fused["Notice_ID"]))
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Original Dataset Records", len(df_orig), f"{len(df_orig.columns)} Columns")
        col2.metric("Requested API campus-dates", len(df_api), f"{len(df_api.columns)} Columns")
        col3.metric("Fused Master Records", len(df_fused), f"{len(df_fused.columns)} Columns ({new_cols:+d} New)")
        col4.metric("Records Lost in Left Join", f"{lost_rows}", f"{(len(df_fused)/max(1,len(df_orig))*100):.1f}% Retained")

        st.markdown("---")
        
        # Validation Table
        comp_summary = pd.DataFrame([
            {"Parameter": "Number of Records", "Original Dataset": len(df_orig), "API Dataset": len(df_api), "Fused Master Dataset": len(df_fused)},
            {"Parameter": "Number of Attributes", "Original Dataset": len(df_orig.columns), "API Dataset": len(df_api.columns), "Fused Master Dataset": len(df_fused.columns)},
            {"Parameter": "Unique Identifiers", "Original Dataset": df_orig["Notice_ID"].nunique(), "API Dataset": df_api["API_Record_ID"].nunique(), "Fused Master Dataset": df_fused["Notice_ID"].nunique()},
            {"Parameter": "Missing Value Cells", "Original Dataset": int(df_orig.isnull().sum().sum()), "API Dataset": int(df_api.isnull().sum().sum()), "Fused Master Dataset": int(df_fused.isnull().sum().sum())},
            {"Parameter": "Duplicate Rows", "Original Dataset": int(df_orig.duplicated().sum()), "API Dataset": int(df_api.duplicated().sum()), "Fused Master Dataset": int(df_fused.duplicated().sum())}
        ])
        st.dataframe(comp_summary, width="stretch", hide_index=True)


        quality_root = Path("report/data_quality")
        validation = json.loads((quality_root / "fusion_validation.json").read_text(encoding="utf-8"))
        st.subheader("Fusion validation and data quality")
        st.write(
            f"{validation['Matching_Records']} matched keys, {validation['Unmatched_Original_Records']} unmatched notices, "
            f"and {validation['Notices_With_Weather_Data']} notices with weather coverage. "
            f"Row multiplication: {validation['Fused_Row_Multiplication']}."
        )
        with st.expander("Source conflicts, status and quality checks"):
            st.json(validation["API_Status_Summary"], expanded=False)
            st.dataframe(pd.read_csv(quality_root / "fusion_conflicts.csv"), hide_index=True)
            st.dataframe(pd.read_csv(quality_root / "consistency_checks.csv"), hide_index=True)
            st.dataframe(pd.read_csv(quality_root / "column_quality_profile.csv"), hide_index=True)
            st.dataframe(pd.read_csv(quality_root / "outlier_records.csv"), hide_index=True)

        st.markdown("---")
        
        # Interactive Dataset Viewer
        dataset_choice = st.selectbox(
            "Select dataset to preview & filter:",
            ["Fused Master Dataset (data/fused_dataset.csv)",
             "Original Notices Dataset (data/original_dataset.csv)",
             "API Harvested Dataset (data/api_dataset.csv)"]
        )

        if "Fused" in dataset_choice:
            st.markdown(f"#### 📂 Preview: Fused Master Dataset ({len(df_fused)} Rows × {len(df_fused.columns)} Columns)")
            st.dataframe(df_fused, width="stretch", height=400)
            
            # Excel & CSV Download Buttons (strip illegal XML control chars from PDF excerpts)
            excel_buf = BytesIO()
            df_excel_safe = df_fused.copy()
            for _c in df_excel_safe.select_dtypes(include=["object", "string"]).columns:
                df_excel_safe[_c] = df_excel_safe[_c].apply(
                    lambda v: re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", v) if isinstance(v, str) else v
                )
            with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
                df_excel_safe.to_excel(writer, index=False, sheet_name="Fused_Data")
            excel_buf.seek(0)
            
            d_col1, d_col2 = st.columns(2)
            with d_col1:
                st.download_button(
                    "⬇ Download Fused Dataset (Excel .xlsx)",
                    data=excel_buf,
                    file_name="NoticeSenseAI_Fused_Dataset.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            with d_col2:
                st.download_button(
                    "⬇ Download Fused Dataset (CSV .csv)",
                    data=df_fused.to_csv(index=False),
                    file_name="NoticeSenseAI_Fused_Dataset.csv",
                    mime="text/csv"
                )

        elif "Original" in dataset_choice:
            st.markdown(f"#### 📂 Preview: Original Notices Dataset ({len(df_orig)} Rows × {len(df_orig.columns)} Columns)")
            st.dataframe(df_orig, width="stretch", height=400)
            st.download_button(
                "⬇ Download Original Dataset (CSV)",
                data=df_orig.to_csv(index=False),
                file_name="NoticeSenseAI_Original_Dataset.csv",
                mime="text/csv"
            )
        else:
            st.markdown(f"#### 📂 Preview: API Harvested Dataset ({len(df_api)} Rows × {len(df_api.columns)} Columns)")
            st.dataframe(df_api, width="stretch", height=400)
            st.download_button(
                "⬇ Download API Dataset (CSV)",
                data=df_api.to_csv(index=False),
                file_name="NoticeSenseAI_API_Dataset.csv",
                mime="text/csv"
            )
    else:
        st.warning("Datasets not found. Run `python src/collect_official_notices.py`, `python src/api_collection.py`, and `python src/data_fusion.py` to populate.")


# =============================================================================
# TAB 3: EXPLORATORY DATA ANALYSIS & VISUALIZATIONS
# =============================================================================
with tab3:
    st.title("Exploratory data analysis")
    st.caption("API-only statistics use unique campus-dates. Cross-source figures use matched notices.")
    eda = Path("report/data_quality")
    st.subheader("Original notice dataset")
    st.image("SCREENSHOTS/06_eda_original_dataset.png", width="stretch")
    plots = [
        ("Distribution", "07_eda_univariate_distribution.png"),
        ("Campus boxplot", "08_eda_univariate_boxplot.png"),
        ("Rain and temperature", "09_eda_bivariate_rainfall_temperature.png"),
        ("Rain by category", "10_eda_bivariate_rainfall_by_category.png"),
        ("Correlation heatmap", "11_eda_multivariate_correlation_heatmap.png"),
        ("Fusion insight", "12_eda_fusion_aqi_by_category.png"),
    ]
    for plot_tab, (name, image) in zip(st.tabs([name for name, _ in plots]), plots):
        with plot_tab:
            st.image(f"SCREENSHOTS/{image}", width="stretch")
    with st.expander("Data quality and summary statistics"):
        st.image("SCREENSHOTS/13_data_quality_missingness.png", width="stretch")
        st.dataframe(pd.read_csv(eda / "eda_statistics.csv"), hide_index=True)
    analysis = json.loads((eda / "analysis_summary.json").read_text(encoding="utf-8"))
    st.subheader("Before and after data fusion")
    st.dataframe(pd.DataFrame(analysis["before_after"]), hide_index=True)
    st.subheader("Five findings")
    for insight in analysis["findings"]:
        with st.expander(insight["Finding"]):
            st.write(insight["Evidence"])
            st.write(insight["Interpretation"])


with tab4:
    st.title("Original-only versus fused RAG")
    st.caption("Same notice corpus, model, prompt and retrieval settings. All answers were reviewed against their sources.")
    summary_path = Path("report/llm_before_after_summary.csv")
    result_path = Path("report/llm_evaluation_results.csv")
    if summary_path.is_file() and result_path.is_file():
        summary = pd.read_csv(summary_path)
        log = pd.read_csv(result_path, keep_default_na=False)
        if "Correctness" in log and "Evaluation Parameter" in summary and len(log) == 20:
            st.table(summary)
            selected = st.selectbox("Inspect one of ten paired responses", log["Question_ID"].unique())
            pairing = log[log["Question_ID"].eq(selected)]
            st.markdown(pairing.iloc[0]["Question"])
            st.write("Expected answer", pairing.iloc[0]["Expected_Answer"])
            st.caption(pairing.iloc[0]["Supporting_Record"])
            for col, row in zip(st.columns(2), pairing.itertuples()):
                with col:
                    st.subheader(row.System)
                    st.write(row.Actual_Response)
                    st.caption(f"{row.Correctness} · {row.Latency_ms:.0f} ms · {row.Retrieved_Sources}")
                    st.write(row.Review_Reason)
            st.download_button("Download reviewed evaluation CSV", result_path.read_bytes(),
                               file_name="NoticeSenseAI_LLM_Evaluation_Results.csv", mime="text/csv")
        else:
            st.info("The current paired responses have not been fully reviewed yet.")
    else:
        st.info("Generate the reviewed evaluation files to see the comparison.")


# =============================================================================
# TAB 5: API KEY MANAGEMENT & DEVELOPER PLAYGROUND
# =============================================================================
with tab5:
    st.title("🔑 API Key Management & Developer Playground")
    st.write("Manage secure programmatic access tokens for NoticeSenseAI REST API endpoints.")
    st.markdown("---")

    layout_col1, layout_col2 = st.columns([1, 1])

    with layout_col1:
        st.subheader("🔑 Generate & Manage API Keys")
        with st.form("generate_key_form"):
            label_input = st.text_input("Key Label / Nickname", placeholder="e.g. Mobile Application Client")
            submit_btn = st.form_submit_button("Generate New API Key")
            if submit_btn:
                if not label_input.strip():
                    st.error("Please enter a key label.")
                else:
                    new_key = generate_api_key(label_input)
                    st.success("API Key Generated Successfully!")
                    st.code(new_key, language="text")
                    st.info("⚠️ Copy this key now; it will not be displayed again in full.")

        keys_dict = load_api_keys()
        if keys_dict:
            keys_data = []
            for k, v in keys_dict.items():
                keys_data.append({
                    "Label": v["label"],
                    "Key Identifier": v.get("prefix", f"{k[:9]}..."),
                    "Status": v.get("status", "active"),
                    "Source": v.get("source", "store"),
                    "Created At": v["created_at"][:19].replace("T", " "),
                    "raw_key": k
                })
            keys_df = pd.DataFrame(keys_data)
            st.dataframe(keys_df[["Label", "Key Identifier", "Status", "Created At"]], width="stretch", hide_index=True)

            revocable_df = keys_df[(keys_df["Source"] != "env") & (keys_df["Status"] == "active")]
            if not revocable_df.empty:
                revoke_label = st.selectbox("Select key to revoke:", options=revocable_df["Label"].tolist())
                if st.button("🔴 Revoke Selected Key", type="secondary"):
                    selected_row = revocable_df[revocable_df["Label"] == revoke_label].iloc[0]
                    if revoke_api_key(selected_row["raw_key"]):
                        st.success(f"Revoked key '{revoke_label}' successfully!")
                        st.rerun()
            else:
                st.caption("Active environment keys are rotated via `.env`.")

    with layout_col2:
        st.subheader("📊 API Request Analytics & Telemetry")
        logs = load_analytics()
        if logs:
            analytics_df = pd.DataFrame(logs)
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Requests", len(analytics_df))
            m2.metric("Active Keys", len(load_api_keys()))
            err_cnt = len(analytics_df[analytics_df["status_code"] >= 400])
            m3.metric("Error Rate", f"{(err_cnt/len(analytics_df)*100):.1f}%")
            
            st.write("**Requests by Endpoint**")
            st.bar_chart(analytics_df.groupby("endpoint").size())
        else:
            st.info("No API traffic recorded yet.")

    st.markdown("---")
    st.header("📖 FastAPI Developer Playground")
    st.markdown("""
    Test your FastAPI endpoints using `curl` blocks (ensure Uvicorn is running on port 8000):
    
    ### 1. Fused Master Knowledge Base Q&A Endpoint
    **POST** `/api/fused-ask`
    ```bash
    curl -X POST "http://localhost:8000/api/fused-ask" \\
         -H "X-API-Key: YOUR_API_KEY" \\
         -H "Content-Type: application/json" \\
         -d "{\\"question\\": \\"What documents are required for MCA admission at SNDT?\\"}"
    ```
    
    ### 2. Master Fused Dataset Endpoint
    **GET** `/api/fused-master-dataset`
    ```bash
    curl -X GET "http://localhost:8000/api/fused-master-dataset" \\
         -H "X-API-Key: YOUR_API_KEY"
    ```
    
    ### 3. Evaluation Benchmark Results Endpoint
    **GET** `/api/evaluation-results`
    ```bash
    curl -X GET "http://localhost:8000/api/evaluation-results" \\
         -H "X-API-Key: YOUR_API_KEY"
    ```
    """)


# =============================================================================
# FOOTER
# =============================================================================
st.markdown("---")
st.caption(
    "NoticeSenseAI • Intelligent College Circular & Deadline Assistant • "
    "P.G. Department of Computer Science, SNDT Women's University, Mumbai • "
    "Built with Streamlit, LangChain, ChromaDB, MiniLM and Groq. Data sources: Nominatim, Open-Meteo weather and air quality, and Hipo Universities."
)
