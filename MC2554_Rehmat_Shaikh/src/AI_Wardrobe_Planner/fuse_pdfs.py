import os
import re
import pandas as pd

try:
    from pypdf import PdfReader
except ImportError:
    print("❌ pypdf is not installed.")
    print("Run: pip install pypdf")
    raise


# ============================================================
# CONFIGURATION
# ============================================================

PDF_FOLDER = "data/pdfs"
DATASET_PATH = "data/fused_fashion_dataset_final.csv"

# Number of characters per PDF knowledge chunk
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(text):
    if text is None:
        return ""

    text = str(text)

    # Remove excessive whitespace
    text = re.sub(r"\s+", " ", text)

    # Remove repeated dots / page artifacts
    text = re.sub(r"\.{3,}", ".", text)

    return text.strip()


# ============================================================
# PDF NAME → SOURCE NAME
# ============================================================

def source_name(filename):
    name = os.path.splitext(filename)[0]

    name = name.replace("_", " ")
    name = name.replace("-", " ")

    return name.strip()


# ============================================================
# CHUNK TEXT
# ============================================================

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):

    if not text:
        return []

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        start = end - overlap

    return chunks


# ============================================================
# EXTRACT PDF
# ============================================================

def extract_pdf(pdf_path):

    print()
    print("=" * 70)
    print(f"📄 Reading: {os.path.basename(pdf_path)}")
    print("=" * 70)

    reader = PdfReader(pdf_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        try:
            text = page.extract_text() or ""
        except Exception as e:
            print(
                f"⚠️ Could not read page {page_number}: {e}"
            )
            continue

        text = clean_text(text)

        if text:
            pages.append(
                {
                    "page": page_number,
                    "text": text
                }
            )

    print(f"📑 Pages read: {len(reader.pages)}")
    print(f"✅ Pages containing text: {len(pages)}")

    return pages


# ============================================================
# CONVERT PDF → DATASET RECORDS
# ============================================================

def pdf_to_records(pdf_path):

    filename = os.path.basename(pdf_path)
    source = source_name(filename)

    pages = extract_pdf(pdf_path)

    records = []

    for page_data in pages:

        page_number = page_data["page"]
        page_text = page_data["text"]

        chunks = chunk_text(page_text)

        for chunk_number, chunk in enumerate(chunks, start=1):

            records.append(
                {
                    "source": source,
                    "category": f"PDF Knowledge - Page {page_number}",
                    "text": chunk,
                    "image_path": ""
                }
            )

    print(
        f"🧩 Knowledge chunks created: {len(records)}"
    )

    return records


# ============================================================
# LOAD EXISTING DATASET
# ============================================================

def load_existing_dataset():

    if not os.path.exists(DATASET_PATH):

        print(
            f"⚠️ Existing dataset not found: {DATASET_PATH}"
        )

        print(
            "Creating a new dataset from the PDFs."
        )

        return pd.DataFrame(
            columns=[
                "source",
                "category",
                "text",
                "image_path"
            ]
        )

    df = pd.read_csv(DATASET_PATH)

    print()
    print("=" * 70)
    print("📊 EXISTING DATASET")
    print("=" * 70)

    print(f"Existing records: {len(df)}")
    print(f"Columns: {list(df.columns)}")

    # Make sure required columns exist
    for column in [
        "source",
        "category",
        "text",
        "image_path"
    ]:

        if column not in df.columns:
            df[column] = ""

    return df[
        [
            "source",
            "category",
            "text",
            "image_path"
        ]
    ]


# ============================================================
# REMOVE DUPLICATE RECORDS
# ============================================================

def remove_duplicates(df):

    before = len(df)

    df["text"] = df["text"].fillna("").astype(str)
    df["source"] = df["source"].fillna("").astype(str)
    df["category"] = df["category"].fillna("").astype(str)
    df["image_path"] = df["image_path"].fillna("").astype(str)

    df = df.drop_duplicates(
        subset=[
            "source",
            "category",
            "text"
        ]
    ).reset_index(drop=True)

    removed = before - len(df)

    print(
        f"🧹 Duplicate records removed: {removed}"
    )

    return df


# ============================================================
# MAIN FUSION
# ============================================================

def main():

    print()
    print("=" * 70)
    print("📚 PDF FASHION KNOWLEDGE FUSION")
    print("=" * 70)

    if not os.path.exists(PDF_FOLDER):

        print()
        print(
            f"❌ PDF folder not found: {PDF_FOLDER}"
        )

        print()
        print(
            "Create it with:"
        )

        print(
            "mkdir -p data/pdfs"
        )

        return

    pdf_files = sorted(
        [
            filename
            for filename in os.listdir(PDF_FOLDER)
            if filename.lower().endswith(".pdf")
        ]
    )

    if not pdf_files:

        print()
        print("❌ No PDF files found in data/pdfs/")
        return

    print()
    print(f"📚 PDFs found: {len(pdf_files)}")

    for filename in pdf_files:
        print(f"   • {filename}")

    # --------------------------------------------------------
    # LOAD EXISTING DATASET
    # --------------------------------------------------------

    existing_df = load_existing_dataset()

    original_count = len(existing_df)

    # --------------------------------------------------------
    # EXTRACT ALL PDF RECORDS
    # --------------------------------------------------------

    all_pdf_records = []

    for filename in pdf_files:

        pdf_path = os.path.join(
            PDF_FOLDER,
            filename
        )

        records = pdf_to_records(pdf_path)

        all_pdf_records.extend(records)

    pdf_df = pd.DataFrame(
        all_pdf_records,
        columns=[
            "source",
            "category",
            "text",
            "image_path"
        ]
    )

    # --------------------------------------------------------
    # PREVENT DUPLICATING PDFs ON RE-RUN
    # --------------------------------------------------------

    pdf_sources = pdf_df["source"].unique()

    existing_without_old_pdfs = existing_df[
        ~existing_df["source"].isin(pdf_sources)
    ].copy()

    removed_old_pdf_records = (
        len(existing_df)
        - len(existing_without_old_pdfs)
    )

    if removed_old_pdf_records > 0:

        print()
        print(
            f"♻️ Existing PDF records replaced: "
            f"{removed_old_pdf_records}"
        )

    # --------------------------------------------------------
    # FUSE
    # --------------------------------------------------------

    final_df = pd.concat(
        [
            existing_without_old_pdfs,
            pdf_df
        ],
        ignore_index=True
    )

    # --------------------------------------------------------
    # CLEAN + DEDUPLICATE
    # --------------------------------------------------------

    final_df = remove_duplicates(final_df)

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    os.makedirs(
        os.path.dirname(DATASET_PATH),
        exist_ok=True
    )

    final_df.to_csv(
        DATASET_PATH,
        index=False
    )

    # --------------------------------------------------------
    # REPORT
    # --------------------------------------------------------

    final_count = len(final_df)

    added_count = (
        final_count
        - len(existing_without_old_pdfs)
    )

    print()
    print("=" * 70)
    print("✅ PDF FUSION COMPLETE")
    print("=" * 70)

    print()
    print(f"Original dataset records : {original_count}")
    print(f"PDF knowledge records    : {len(pdf_df)}")
    print(f"Final dataset records    : {final_count}")

    print()
    print("📚 PDF sources included:")

    for source in sorted(
        final_df[
            final_df["source"].isin(pdf_sources)
        ]["source"].unique()
    ):

        count = len(
            final_df[
                final_df["source"] == source
            ]
        )

        print(
            f"   • {source}: {count} records"
        )

    print()
    print(
        f"💾 Saved to: {DATASET_PATH}"
    )

    print()
    print("=" * 70)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()