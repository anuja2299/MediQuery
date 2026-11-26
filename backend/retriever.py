import chromadb
from backend.embeddings import embed_texts

client = chromadb.PersistentClient(path="data/chroma")  # saved on disk
collection = client.get_or_create_collection(
    name="documents", metadata={"hnsw:space": "cosine"}
)


def add_chunks(chunks, batch_size=64):
    """Embed chunks and store them in the vector database."""
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        collection.upsert(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            embeddings=embed_texts([c["text"] for c in batch]),
            metadatas=[{"source": c["source"], "page": c["page"]} for c in batch],
        )


def search(query, top_k=4, source=None):
    """Find the chunks most similar to the question."""
    where = {"source": source} if source else None
    res = collection.query(
        query_embeddings=embed_texts([query]),
        n_results=top_k,
        where=where,
    )
    hits = []
    for text, meta, dist in zip(
        res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        hits.append({
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
            "score": round(1 - dist, 3),  # higher = more similar
        })
    return hits


def list_documents():
    """Names of all PDFs stored so far."""
    data = collection.get(include=["metadatas"])
    return sorted({m["source"] for m in data["metadatas"]})


def delete_document(source):
    collection.delete(where={"source": source})