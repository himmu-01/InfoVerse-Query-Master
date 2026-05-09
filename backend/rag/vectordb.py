import chromadb
from chromadb.config import Settings

client = chromadb.PersistentClient(
    path="data/chroma"
)

collection = client.get_or_create_collection(
    name="rag_data"
)