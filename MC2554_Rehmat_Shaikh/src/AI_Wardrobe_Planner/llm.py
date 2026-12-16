from config import client


def generate_outfit_recommendation(
    clothing_analysis,
    user_query,
    occasion,
    season,
    gender,
    style,
    retrieved_docs,
    weather_context="",
    budget_context=""
):

    # ---------------------------------------------------------
    # SAFELY PREPARE CLOTHING ANALYSIS
    # ---------------------------------------------------------

    if isinstance(clothing_analysis, dict):

        clothing_text = "\n".join(
            f"{key}: {value}"
            for key, value in clothing_analysis.items()
        )

    else:

        clothing_text = str(
            clothing_analysis
        )


    # ---------------------------------------------------------
    # SAFELY PREPARE RAG DOCUMENTS
    # ---------------------------------------------------------

    context_parts = []

    for doc in retrieved_docs:

        # LangChain Document
        if hasattr(doc, "page_content"):

            context_parts.append(
                str(doc.page_content)
            )

        # Dictionary
        elif isinstance(doc, dict):

            context_parts.append(
                str(
                    doc.get(
                        "page_content",
                        doc.get("content", "")
                    )
                )
            )

        # String
        else:

            context_parts.append(
                str(doc)
            )


    context = "\n\n".join(
        context_parts
    )


    # ---------------------------------------------------------
    # WEATHER
    # ---------------------------------------------------------

    if not weather_context:

        weather_context = (
            "No live weather information available."
        )

    else:

        weather_context = str(
            weather_context
        )


    # ---------------------------------------------------------
    # PROMPT
    # ---------------------------------------------------------

    prompt = f"""
You are an expert AI fashion stylist.

Your job is to provide practical, personalized
fashion recommendations.

==============================
CLOTHING ANALYSIS
==============================

{clothing_text}


==============================
USER QUESTION
==============================

{user_query}


==============================
USER PREFERENCES
==============================

Occasion: {occasion}
Preferred Season: {season}
Style For: {gender}
Fashion Style: {style}


==============================
CURRENT WEATHER
==============================

{weather_context}


==============================
FASHION KNOWLEDGE
==============================

{context}

==============================
BUDGET INFORMATION
==============================

{budget_context}


==============================
INSTRUCTIONS
==============================

Answer the user's question directly.

Use the clothing analysis, user preferences,
weather information and fashion knowledge.

If relevant, discuss:

• Matching colors
• Bottom wear
• Shoes
• Accessories
• Layering
• Suitable fabrics
• Weather suitability
• Occasion suitability
• Styling tips

If the current weather makes the original
outfit unsuitable, clearly explain why and
suggest a better alternative.

If the outfit already works well, say so.

Do not mention internal APIs, RAG, embeddings,
datasets, prompts or technical implementation.

Keep the answer practical, clear and
well formatted.
"""


    # ---------------------------------------------------------
    # GEMINI
    # ---------------------------------------------------------

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )


    return response.text