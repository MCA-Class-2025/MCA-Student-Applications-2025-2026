
from pathlib import Path
import shutil
import re

# Always work from the folder containing this script
ROOT = Path(__file__).resolve().parent

print("\nStarting FundFlow project organization...\n")

# Create the required folders
folders = [
    "Dashboard",
    "APIs",
    "LLM",
    "EDA",
    "Screenshots",
    "dataset",
    "Documents",
]

for folder in folders:
    (ROOT / folder).mkdir(exist_ok=True)

# Move individual files safely
file_moves = {
    "Dashboard": [
        "app.py",
        "dataset_dashboard.py",
    ],
    "APIs": [
        "api_helpers.py",
        "api_router.py",
    ],
    "LLM": [
        "local_llm.py",
        "rag_engine.py",
        "document_processor.py",
        "entity_extractor.py",
    ],
    "EDA": [
        "loan_intelligence.py",
        "dataset_config.py",
        "utils.py",
    ],
    "dataset": [
        "dataset/FundFlow_fused_dataset.csv",
        "dataset/Loan.csv",
        "dataset/loan_approval_dataset.csv",
        "dataset/faiss_index.docs",
        "dataset/faiss_index.index",
    ],
    "Documents": [
        "Documents/130722-Personal Loans - MITC revised.pdf",
    ],
}

for destination, filenames in file_moves.items():
    for filename in filenames:
        source = ROOT / filename
        target = ROOT / destination / filename

        if source.is_file():
            if target.exists():
                print(f"SKIPPED (destination exists): {filename}")
            else:
                shutil.move(str(source), str(target))
                print(f"MOVED: {filename} -> {destination}/")

# Move Documents/temp_docs folder if it exists
temp_source = ROOT / "Documents/temp_docs"
temp_target = ROOT / "Documents" / "Documents/temp_docs"

if temp_source.is_dir():
    if not temp_target.exists():
        shutil.move(str(temp_source), str(temp_target))
        print("MOVED: Documents/temp_docs -> Documents/temp_docs/")
    else:
        print("SKIPPED: Documents/temp_docs already exists")

# Add package initialization files
for folder in ["Dashboard", "APIs", "LLM", "EDA"]:
    init_file = ROOT / folder / "__init__.py"
    init_file.touch(exist_ok=True)

# Update imports in Python files
import_replacements = {
    "from LLM.rag_engine import": "from LLM.rag_engine import",
    "from LLM.local_llm import": "from LLM.local_llm import",
    "from LLM.document_processor import": "from LLM.document_processor import",
    "from LLM.entity_extractor import": "from LLM.entity_extractor import",
    "from APIs.api_helpers import": "from APIs.api_helpers import",
    "from APIs.api_router import": "from APIs.api_router import",
    "from Dashboard.dataset_dashboard import": "from Dashboard.dataset_dashboard import",
    "from EDA.dataset_config import": "from EDA.dataset_config import",
    "from EDA.loan_intelligence import": "from EDA.loan_intelligence import",
    "from EDA.utils import": "from EDA.utils import",
}

for py_file in ROOT.rglob("*.py"):
    if any(part in {"__pycache__", ".venv", "venv"} for part in py_file.parts):
        continue

    try:
        content = py_file.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"WARNING: Could not read {py_file}")
        continue

    updated = content

    for old, new in import_replacements.items():
        updated = updated.replace(old, new)

    # Update common project data paths
    path_replacements = {
        "dataset/FundFlow_fused_dataset.csv": "dataset/FundFlow_fused_dataset.csv",
        "dataset/loan_approval_dataset.csv": "dataset/loan_approval_dataset.csv",
        "dataset/Loan.csv": "dataset/Loan.csv",
        "dataset/faiss_index.docs": "dataset/faiss_index.docs",
        "dataset/faiss_index.index": "dataset/faiss_index.index",
        "Documents/temp_docs": "Documents/temp_docs",
        "Documents/130722-Personal Loans - MITC revised.pdf":
            "Documents/130722-Personal Loans - MITC revised.pdf",
    }

    for old, new in path_replacements.items():
        updated = re.sub(
            r"(?<![A-Za-z0-9_./\\-])" + re.escape(old),
            new,
            updated
        )

    # Make the Dashboard app locate the project root
    if py_file == ROOT / "Dashboard" / "app.py":
        bootstrap = '''# FundFlow project path setup
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(PROJECT_ROOT)

'''
        if "PROJECT_ROOT = Path(__file__).resolve().parents[1]" not in updated:
            updated = bootstrap + updated

    if updated != content:
        py_file.write_text(updated, encoding="utf-8")
        print(f"UPDATED: {py_file.relative_to(ROOT)}")

# Ensure Screenshots folder is retained in Git
(ROOT / "Screenshots" / ".gitkeep").touch(exist_ok=True)

# Add project structure and run instructions to README
readme = ROOT / "README.md"

if readme.exists():
    readme_content = readme.read_text(encoding="utf-8")
else:
    readme_content = "# FundFlow Project\n"

if "## Organized Project Structure" not in readme_content:
    readme_content += """

## Organized Project Structure

- Dashboard/: Streamlit application and dataset dashboard
- APIs/: External API integration
- LLM/: RAG engine, document processing and LLM modules
- EDA/: Dataset analysis and configuration
- dataset/: Project datasets and FAISS index files
- Documents/: Reference documents and temporary documents
- Screenshots/: Application screenshots

## Run the Application

From the project root, run:

```bash
pip install -r requirements.txt
python -m streamlit run Dashboard/app.py
```
"""
    readme.write_text(readme_content, encoding="utf-8")
    print("UPDATED: README.md")

print("\n----------------------------------------")
print("PROJECT ORGANIZATION SCRIPT FINISHED")
print("----------------------------------------")
print("\nPlease review the folder structure and test the app.")
