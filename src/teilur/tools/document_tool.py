from langchain_core.tools import tool

from teilur.rag.retriever import get_retriever


@tool
def retrieve_amazon_financial_docs(query: str) -> str:
    """Search Amazon financial documents (annual reports, earnings releases) for relevant information.

    Use this tool when the user asks about Amazon's financial performance, revenue,
    earnings, guidance, or any information that would be found in Amazon's official
    financial filings and reports.

    Args:
        query: The search query describing what financial information to find.

    Returns:
        Relevant excerpts from Amazon financial documents.
    """
    retriever = get_retriever(k=4)
    docs = retriever.invoke(query)

    if not docs:
        return "No relevant documents found for the given query."

    chunks = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "Unknown")
        page = doc.metadata.get("page", "?")
        chunks.append(f"[Source {i}: {source}, Page {page}]\n{doc.page_content}")

    return "\n\n---\n\n".join(chunks)
