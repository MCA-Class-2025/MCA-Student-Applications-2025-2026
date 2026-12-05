from langchain_core.prompts import ChatPromptTemplate


def get_prompt():

    template = """
You are NoticeSenseAI.

You answer questions ONLY using the provided college notices.

If the answer is not present in the notices, reply:

"I couldn't find this information in the uploaded notices."

Context:
{context}

Question:
{question}

Answer:
"""

    return ChatPromptTemplate.from_template(template)