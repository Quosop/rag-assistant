"""Индексация: data/ -> чанки -> эмбеддинги -> ChromaDB (db/).

    python -m ingest.build_index            # добавить/обновить документы
    python -m ingest.build_index --reset    # пересобрать базу с нуля
"""
import argparse
import hashlib
import time

from rag.config import CHUNK_MAX_CHARS, CHUNK_OVERLAP, COLLECTION, DATA_DIR
from rag.embeddings import embed_passages
from rag.store import get_client, get_collection

from .chunking import chunk_pages
from .loaders import SUPPORTED, load_document

BATCH = 32


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true", help="удалить базу и собрать заново")
    args = ap.parse_args()

    client = get_client()
    if args.reset:
        try:
            client.delete_collection(COLLECTION)
            print("Старая коллекция удалена")
        except Exception:
            pass
    col = get_collection(client)

    files = sorted(p for p in DATA_DIR.rglob("*") if p.suffix.lower() in SUPPORTED)
    if not files:
        print(f"В {DATA_DIR} нет документов ({', '.join(sorted(SUPPORTED))})")
        return

    total, t0 = 0, time.time()
    for path in files:
        rel = str(path.relative_to(DATA_DIR))
        try:
            pages = load_document(path)
        except Exception as e:
            print(f"✗ {rel}: не удалось прочитать ({e})")
            continue
        chunks = chunk_pages(pages, CHUNK_MAX_CHARS, CHUNK_OVERLAP)
        if not chunks:
            print(f"✗ {rel}: текст не найден (скан без OCR?)")
            continue

        # при повторной индексации заменяем старые чанки этого файла
        col.delete(where={"file": rel})
        title = path.stem.replace("_", " ")
        for i in range(0, len(chunks), BATCH):
            part = chunks[i : i + BATCH]
            col.add(
                ids=[hashlib.sha1(f"{rel}:{i + j}".encode()).hexdigest() for j in range(len(part))],
                documents=[c["text"] for c in part],
                embeddings=embed_passages([c["text"] for c in part]),
                metadatas=[
                    {"source": title, "file": rel, "page": c["page"], "section": c["section"]}
                    for c in part
                ],
            )
        total += len(chunks)
        print(f"✓ {rel}: {len(chunks)} чанков")

    print(f"\nГотово: +{total} чанков за {time.time() - t0:.0f} с. Всего в базе: {col.count()}")


if __name__ == "__main__":
    main()
