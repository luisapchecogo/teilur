"""Build FAISS vector index from Amazon financial PDFs."""

import os
from pathlib import Path

from langchain_aws import BedrockEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

PDF_DIR = Path(__file__).resolve().parents[3] / "data" / "pdfs"
INDEX_DIR = Path(__file__).resolve().parents[3] / "data" / "faiss_index"


def build_index(
    pdf_dir: Path = PDF_DIR,
    index_dir: Path = INDEX_DIR,
) -> None:
    """Load PDFs, chunk, embed with Titan Embed v2, and save FAISS index."""
    pdf_files = sorted(pdf_dir.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in {pdf_dir}")

    print(f"Loading {len(pdf_files)} PDF(s)...")
    all_docs = []
    for pdf_path in pdf_files:
        loader = PyPDFLoader(str(pdf_path))
        all_docs.extend(loader.load())

    print(f"Loaded {len(all_docs)} pages. Splitting into chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(all_docs)
    print(f"Created {len(chunks)} chunks.")

    region = os.environ.get("AWS_REGION", "us-east-1")
    model_id = os.environ.get("BEDROCK_EMBEDDING_MODEL_ID", "amazon.titan-embed-text-v2:0")

    embeddings = BedrockEmbeddings(
        region_name=region,
        model_id=model_id,
    )

    print("Building FAISS index (this may take a few minutes)...")
    vectorstore = FAISS.from_documents(chunks, embeddings)

    index_dir.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(index_dir))
    print(f"FAISS index saved to {index_dir}")


if __name__ == "__main__":
    build_index()
