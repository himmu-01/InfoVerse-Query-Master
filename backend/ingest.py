# backend/ingest.py

import os
import chromadb
from openai import OpenAI
from utils.chunking import chunk_text
from dotenv import load_dotenv
from chromadb.utils import embedding_functions
from chromadb.config import Settings
from backend.rag.vectordb import collection
from backend.rag.embeddings import embed


load_dotenv()

embedding_function = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.getenv("OPENAI_API_KEY"),
    model_name="text-embedding-3-large"
)

client = OpenAI()


def ingest_file(text, filename):
    chunks = chunk_text(text)

    for i, chunk in enumerate(chunks):
        collection.add(
            documents=[chunk],
            embeddings=[embed(chunk)],
            metadatas=[{"file": filename}],
            ids=[f"{filename}_{i}"]
        )