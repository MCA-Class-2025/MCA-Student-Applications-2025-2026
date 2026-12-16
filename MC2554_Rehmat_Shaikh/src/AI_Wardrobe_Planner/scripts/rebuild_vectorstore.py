import sys
import os

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)

from rag import create_vector_store


if __name__ == "__main__":

    print("=" * 70)
    print("🔄 REBUILDING CHROMADB VECTORSTORE")
    print("=" * 70)

    print("\n📄 Dataset:")
    print(
        os.path.join(
            PROJECT_ROOT,
            "data",
            "fused_fashion_dataset_final.csv"
        )
    )

    print("\n🗄️ Vectorstore:")
    print(
        os.path.join(
            PROJECT_ROOT,
            "vectorstore"
        )
    )

    print("\n🚀 Starting vectorstore rebuild...\n")

    create_vector_store()

    print("\n" + "=" * 70)
    print("✅ VECTORSTORE REBUILD COMPLETE")
    print("=" * 70)