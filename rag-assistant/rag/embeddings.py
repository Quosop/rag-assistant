from functools import lru_cache

from .config import EMBED_MODEL


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBED_MODEL)


def _prefix(kind: str) -> str:
    # Модели семейства e5 требуют префиксы "query: " / "passage: ".
    # Для bge-m3 и других префиксы не нужны.
    if "e5" in EMBED_MODEL.lower():
        return "query: " if kind == "query" else "passage: "
    return ""


def embed_passages(texts: list[str]) -> list[list[float]]:
    p = _prefix("passage")
    vecs = _model().encode(
        [p + t for t in texts], normalize_embeddings=True, show_progress_bar=False
    )
    return vecs.tolist()


def embed_query(text: str) -> list[float]:
    vec = _model().encode(_prefix("query") + text, normalize_embeddings=True)
    return vec.tolist()
