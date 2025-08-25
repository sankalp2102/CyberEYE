import os
from langchain_postgres import PGVector
from langchain_huggingface import HuggingFaceEmbeddings


def build_pgvector_store(chunks_dir: str, connection_string: str, collection_name: str):
    """
    Build and save embeddings into Postgres + pgvector.
    """

    # Use a good embedding model
    model_name = "BAAI/bge-small-en"
    embeddings = HuggingFaceEmbeddings(model_name=model_name)

    all_texts = []
    all_metadatas = []

    # Load all chunks
    for file_name in os.listdir(chunks_dir):
        if file_name.endswith("_chunks.txt"):
            with open(os.path.join(chunks_dir, file_name), "r", encoding="utf-8") as f:
                content = f.read()

            chunks = content.split("--- Chunk ")
            for i, chunk in enumerate(chunks[1:], start=1):
                text = chunk.split("\n", 1)[-1].strip()
                if text:
                    all_texts.append(text)
                    all_metadatas.append({"source": file_name, "chunk": i})

    # Create and populate vectorstore in one step
    vectorstore = PGVector.from_texts(
        texts=all_texts,
        embedding=embeddings,
        metadatas=all_metadatas,
        connection=connection_string,
        collection_name=collection_name,
    )

    print(f"Stored {len(all_texts)} chunks in Postgres collection: {collection_name}")


if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    chunks_dir = os.path.join(BASE_DIR, "data", "chunks")

    CONNECTION_STRING = "postgresql://it_act_data_user:mcTsrJ15sh0ggdwdAPqQF1rAecvvOzpF@dpg-d2mb5la4d50c73als4gg-a.singapore-postgres.render.com/it_act_data"
    COLLECTION_NAME = "it_act_2000"

    build_pgvector_store(chunks_dir, CONNECTION_STRING, COLLECTION_NAME)