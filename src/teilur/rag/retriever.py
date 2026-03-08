"""Load pre-built FAISS index and expose a retriever."""

import os
from functools import lru_cache
from pathlib import Path

from langchain_aws import BedrockEmbeddings
from langchain_community.vectorstores import FAISS

INDEX_DIR = Path(__file__).resolve().parents[3] / "data" / "faiss_index"


@lru_cache(maxsize=1)
def _load_vectorstore() -> FAISS:
    region = os.environ.get("AWS_REGION", "us-east-1")
    model_id = os.environ.get("BEDROCK_EMBEDDING_MODEL_ID", "amazon.titan-embed-text-v2:0")

    embeddings = BedrockEmbeddings(
        region_name=region,
        model_id=model_id,
    )

    return FAISS.load_local(
        str(INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )


def get_retriever(k: int = 4):
    """Return a FAISS retriever with the specified number of results."""
    vectorstore = _load_vectorstore()
    return vectorstore.as_retriever(search_kwargs={"k": k})
