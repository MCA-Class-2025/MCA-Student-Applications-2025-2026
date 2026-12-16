from vision import analyze_clothing
from rag import retrieve_documents
from llm import generate_outfit_recommendation


# --------------------------------------------------
# IMAGE
# --------------------------------------------------

image_path = "data/images/menshirt.jpg"


# --------------------------------------------------
# IMAGE ANALYSIS
# --------------------------------------------------

print("\nIMAGE ANALYSIS\n")

analysis = analyze_clothing(image_path)

print(analysis)

print("\n" + "=" * 60)


# --------------------------------------------------
# USER QUESTION
# --------------------------------------------------

user_query = input(
    "\nAsk your fashion question: "
)


# --------------------------------------------------
# USER PREFERENCES
# --------------------------------------------------

occasion = "Casual"
season = "Autumn"
gender = "Unisex"
style = "Casual"


# --------------------------------------------------
# RAG RETRIEVAL
# --------------------------------------------------

print("\nSearching fused fashion dataset...\n")

docs = retrieve_documents(
    user_query,
    k=5
)


print(f"Retrieved {len(docs)} relevant documents.")


# --------------------------------------------------
# GENERATE RECOMMENDATION
# --------------------------------------------------

recommendation = generate_outfit_recommendation(
    clothing_analysis=analysis,
    user_query=user_query,
    occasion=occasion,
    season=season,
    gender=gender,
    style=style,
    retrieved_docs=docs
)


# --------------------------------------------------
# RESULT
# --------------------------------------------------

print("\n" + "=" * 60)

print("\nFINAL RECOMMENDATION\n")

print(recommendation)

print("\n" + "=" * 60)