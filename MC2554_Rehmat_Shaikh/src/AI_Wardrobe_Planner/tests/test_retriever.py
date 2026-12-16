from rag import retrieve_documents

results = retrieve_documents(
    "What colors go well with a green plaid shirt?"
)

print("=" * 60)

for i, doc in enumerate(results, start=1):
    print(f"\nResult {i}\n")
    print(doc.page_content[:500])
    print("-" * 60)