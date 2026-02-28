"""Ingest Wikipedia / Wikidata content for POIs that have wikidata_id.

Usage:
    python ingest_wikipedia.py

Fetches Wikipedia extracts for each POI, chunks them, embeds, and stores in the DB.
"""
import os
import json
import textwrap

import httpx
import psycopg2

DB_URL = os.getenv(
    "DATABASE_URL_SYNC",
    "postgresql://heritage:heritage_dev_2026@localhost:5432/heritage_tourism",
)

WIKI_API = "https://en.wikipedia.org/api/rest_v1/page/summary"
WIKI_EXTRACT_API = "https://en.wikipedia.org/w/api.php"

CHUNK_SIZE = 500  # characters per chunk
CHUNK_OVERLAP = 50


def get_wikipedia_text(title: str) -> str | None:
    """Fetch full extract from Wikipedia."""
    params = {
        "action": "query",
        "titles": title,
        "prop": "extracts",
        "explaintext": True,
        "format": "json",
    }
    try:
        resp = httpx.get(WIKI_EXTRACT_API, params=params, timeout=30)
        resp.raise_for_status()
        pages = resp.json().get("query", {}).get("pages", {})
        for page in pages.values():
            return page.get("extract")
    except Exception as e:
        print(f"  ⚠ Error fetching {title}: {e}")
    return None


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks."""
    if not text:
        return []
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk_words = words[i:i + chunk_size // 4]  # ~4 chars per word
        chunk = " ".join(chunk_words)
        if len(chunk) > 50:  # skip trivially small chunks
            chunks.append(chunk)
        i += max(1, len(chunk_words) - overlap // 4)
    return chunks


def main():
    print("Connecting to database...")
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    # Load embedding model if available
    embed_fn = None
    try:
        from sentence_transformers import SentenceTransformer
        print("Loading embedding model...")
        model = SentenceTransformer("intfloat/multilingual-e5-small")

        def embed_fn(text):
            return model.encode(f"passage: {text}", normalize_embeddings=True).tolist()

        print("  ✓ Model loaded")
    except ImportError:
        print("⚠ sentence-transformers not installed — chunks will have no embeddings")

    # Fetch POIs with Wikipedia URLs
    cur.execute("SELECT id, name_en, wikipedia_url FROM pois WHERE wikipedia_url IS NOT NULL")
    pois = cur.fetchall()
    print(f"\nFound {len(pois)} POIs with Wikipedia links")

    for poi_id, name, wiki_url in pois:
        # Check if already ingested
        cur.execute("SELECT COUNT(*) FROM documents WHERE poi_id = %s AND source = 'wikipedia'", (poi_id,))
        if cur.fetchone()[0] > 0:
            print(f"  ⏭ {name} (already ingested)")
            continue

        # Extract page title from URL
        page_title = wiki_url.split("/wiki/")[-1] if "/wiki/" in wiki_url else name.replace(" ", "_")

        text = get_wikipedia_text(page_title)
        if not text:
            print(f"  ✗ {name} (no Wikipedia content)")
            continue

        # Insert document
        cur.execute(
            """
            INSERT INTO documents (poi_id, source, source_url, language, title, full_text)
            VALUES (%s, 'wikipedia', %s, 'en', %s, %s) RETURNING id
            """,
            (poi_id, wiki_url, name, text),
        )
        doc_id = cur.fetchone()[0]

        # Chunk and embed
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            embedding = embed_fn(chunk) if embed_fn else None
            if embedding:
                cur.execute(
                    "INSERT INTO chunks (document_id, poi_id, chunk_index, content, language, embedding) VALUES (%s, %s, %s, %s, 'en', %s)",
                    (doc_id, poi_id, i, chunk, json.dumps(embedding)),
                )
            else:
                cur.execute(
                    "INSERT INTO chunks (document_id, poi_id, chunk_index, content, language) VALUES (%s, %s, %s, %s, 'en')",
                    (doc_id, poi_id, i, chunk),
                )

        conn.commit()
        print(f"  ✓ {name}: {len(chunks)} chunks")

    conn.close()
    print("\n✅ Wikipedia ingestion complete!")


if __name__ == "__main__":
    main()
