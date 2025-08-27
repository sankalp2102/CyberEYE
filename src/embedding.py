import os
import hashlib
import time
import psycopg2
from psycopg2.errors import UniqueViolation
from psycopg2.extras import Json
from langchain_huggingface import HuggingFaceEmbeddings
from tqdm import tqdm


def sha256_hash(text: str) -> str:
    """Return a SHA256 hash of the text (for duplicate detection)."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_pgvector_store(chunks_dir: str, connection_string: str, collection_name: str):
    """
    Build and save embeddings into Postgres + pgvector.
    Postgres enforces uniqueness via UNIQUE INDEX, duplicates are skipped.
    Shows progress bar and elapsed time.
    """

    model_name = "BAAI/bge-small-en"
    embeddings = HuggingFaceEmbeddings(model_name=model_name)

    conn = psycopg2.connect(connection_string)
    conn.autocommit = True
    cur = conn.cursor()

    inserted, skipped = 0, 0

    # Gather all chunks first
    all_chunks = []
    for file_name in os.listdir(chunks_dir):
        if file_name.endswith("_chunks.txt"):
            with open(os.path.join(chunks_dir, file_name), "r", encoding="utf-8") as f:
                content = f.read()
            chunks = content.split("--- Chunk ")
            for i, chunk in enumerate(chunks[1:], start=1):
                text = chunk.split("\n", 1)[-1].strip()
                if text:
                    all_chunks.append((file_name, i, text))

    start_time = time.time()
    with tqdm(total=len(all_chunks), desc="Processing chunks", unit="chunk") as pbar:
        for file_name, i, text in all_chunks:
            chunk_hash = sha256_hash(text)

            metadata = {
                "source": file_name,
                "chunk": i,
                "collection_name": collection_name,
                "chunk_hash": chunk_hash,
            }

            # Create embedding
            vector = embeddings.embed_query(text)

            try:
                cur.execute(
                    """
                    INSERT INTO langchain_pg_embedding (document, cmetadata, embedding, chunk_hash)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (text, Json(metadata), vector, chunk_hash),
                )
                inserted += 1
            except UniqueViolation:
                skipped += 1
                conn.rollback()

            pbar.update(1)

    elapsed = time.time() - start_time
    cur.close()
    conn.close()

    print(f"\nInserted {inserted} new chunks, skipped {skipped} duplicates into collection: {collection_name}")
    print(f"Time elapsed: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")


if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    chunks_dir = os.path.join(BASE_DIR, "data", "chunks")

    CONNECTION_STRING = "postgresql://it_acts_user:HsjRJfwD5STXxfHHMWfriygJ69NWAJJv@dpg-d2n06p7fte5s738s7qt0-a.singapore-postgres.render.com/it_acts"
    COLLECTION_NAME = "it_act_2000"

    build_pgvector_store(chunks_dir, CONNECTION_STRING, COLLECTION_NAME)
