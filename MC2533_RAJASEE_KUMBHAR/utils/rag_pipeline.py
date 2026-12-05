from utils.retriever import get_retriever
from utils.prompts import get_prompt
from utils.llm import get_llm


def ask_question(question, store=None):
    """
    Execute the complete RAG pipeline.
    Returns:
        answer (str)
        source_documents (list)
    """

    retriever = get_retriever(store)

    docs = retriever.invoke(question)

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    prompt = get_prompt()

    llm = get_llm()

    chain = prompt | llm

    response = chain.invoke({

        "context": context,

        "question": question

    })

    return response.content, docs
