"""
Ingest PDFs/markdown/text into a Chroma vector DB with chunked embeddings.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

PERSIST_DIR = "./chroma_db"


def load_documents(folder: str):
    docs = []
    for path in Path(folder).rglob("*"):
        if path.suffix.lower() == ".pdf":
            docs.extend(PyPDFLoader(str(path)).load())
        elif path.suffix.lower() in {".md", ".txt"}:
            docs.extend(TextLoader(str(path), encoding="utf-8").load())
    return docs


def main(folder: str):
    print(f"Loading documents from {folder}...")
    docs = load_documents(folder)
    print(f"Loaded {len(docs)} document pages.")

    if not docs:
        print(
            "No supported documents found. Add .pdf, .md, or .txt files to the docs folder and try again."
        )
        sys.exit(1)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=120,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    print(f"Split into {len(chunks)} chunks.")

    if not chunks:
        print("No chunks were created from the input documents.")
        sys.exit(1)

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=PERSIST_DIR,
    )
    print(f"Indexed to {PERSIST_DIR}")


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "./docs"
    if not os.path.isdir(folder):
        print(f"Folder not found: {folder}")
        sys.exit(1)
    main(folder)
