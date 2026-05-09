# backend/retriever.py

from openai import OpenAI
import chromadb
from backend.rag.embeddings import embed
from backend.rag.vectordb import collection

client = OpenAI()
chroma_client = chromadb.Client()


def retrieve(query):

    query_embedding = embed(query)

    return collection.query(
        query_embeddings=[query_embedding],
        n_results=5
    )


def generate_answer(query, context_chunks):
    context = "\n\n".join(context_chunks)

    prompt = f"""
            You are an intelligent RAG assistant.

            Rules:
            - Use headings
            - Use bullet points
            - Use tables when needed
            - Cite retrieved context naturally
            - Do not hallucinate

            Context:
            {context}

            Question:
            {query}
            """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}], stream=True
    )

    return response