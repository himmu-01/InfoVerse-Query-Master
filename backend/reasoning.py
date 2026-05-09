# backend/reasoning.py

def build_reasoning(results):
    reasoning = []

    for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
        reasoning.append({
            "file": meta["file"],
            "chunk": doc[:300]
        })

    return reasoning