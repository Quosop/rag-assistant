import chromadb

from .config import COLLECTION, DB_DIR, MIN_SCORE, TOP_K
from .embeddings import embed_query


def get_client():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(DB_DIR))


def get_collection(client=None):
    client = client or get_client()
    return client.get_or_create_collection(
        COLLECTION, metadata={"hnsw:space": "cosine"}
    )


def search(query: str, k: int = TOP_K) -> list[dict]:
    col = get_collection()
    if col.count() == 0:
        return []
    res = col.query(
        query_embeddings=[embed_query(query)],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    hits = []
    for doc, meta, dist in zip(
        res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        score = 1.0 - dist  # косинусная близость
        if score >= MIN_SCORE:
            hits.append({"text": doc, "meta": meta, "score": score})
    return hits
