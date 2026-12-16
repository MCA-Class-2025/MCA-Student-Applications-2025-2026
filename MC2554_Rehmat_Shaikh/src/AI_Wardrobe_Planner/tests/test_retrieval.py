from rag import retrieve_documents


query = "men black casual shirt"

results = retrieve_documents(query, k=5)

print("\n==============================")
print("SEARCH QUERY")
print("==============================")

print(query)

print("\n==============================")
print("RESULTS")
print("==============================")

for i, doc in enumerate(results, 1):

    print(f"\n--- Result {i} ---")

    print("Text:")
    print(doc.page_content)

    print("\nMetadata:")
    print(doc.metadata)