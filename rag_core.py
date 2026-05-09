"""
Shared RAG chain utilities for the Streamlit UI and the API server.
"""

from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_classic.retrievers import EnsembleRetriever

load_dotenv()

PERSIST_DIR = "./chroma_db"


def _format_docs(docs):
    return "\n\n".join(
        f"[source: {d.metadata.get('source', '?')}, page {d.metadata.get('page', '?')}]\n{d.page_content}"
        for d in docs
    )


def build_chain():
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectordb = Chroma(persist_directory=PERSIST_DIR, embedding_function=embeddings)

    all_docs = vectordb.get(include=["documents", "metadatas"])
    docs = [
        Document(page_content=text, metadata=metadata or {})
        for text, metadata in zip(all_docs["documents"], all_docs["metadatas"])
    ]

    bm25 = BM25Retriever.from_documents(docs)
    bm25.k = 4
    dense = vectordb.as_retriever(search_kwargs={"k": 4})

    retriever = EnsembleRetriever(retrievers=[bm25, dense], weights=[0.4, 0.6])

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a helpful assistant. Answer ONLY from the provided context. "
                "If the answer is not in the context, say so. Cite sources as "
                "[source: filename, page N].",
            ),
            ("human", "Context:\n{context}\n\nQuestion: {question}"),
        ]
    )

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    return (
        {"context": retriever | _format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
