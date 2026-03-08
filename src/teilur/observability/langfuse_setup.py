"""Langfuse observability callback handler factory."""

from langfuse.langchain import CallbackHandler


def get_langfuse_handler(session_id: str | None = None) -> CallbackHandler:
    """Create a Langfuse CallbackHandler for LangChain/LangGraph tracing.

    Reads configuration automatically from environment variables:
        LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_HOST
    """
    handler = CallbackHandler()
    if session_id:
        handler.session_id = session_id
    return handler
