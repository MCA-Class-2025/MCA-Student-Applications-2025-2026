from rag import retrieve_documents


query = "What shoes go well with a green plaid shirt?"


print("=" * 60)
print("RAG TEST")
print("=" * 60)

docs = retrieve_documents(query, k=5)

print(f"\nRetrieved {len(docs)} documents\n")


for i, doc in enumerate(docs):

    print("-" * 60)
    print(f"Result {i + 1}")
    print("-" * 60)

    print(doc.page_content)

    print("\nCategory:", doc.metadata.get("category"))
    print("Source:", doc.metadata.get("source"))