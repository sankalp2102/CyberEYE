import os
from langchain.text_splitter import RecursiveCharacterTextSplitter


def split_text_file(input_path: str, output_path: str, chunk_size=500, chunk_overlap=50):
    """
    Splits a text file into smaller chunks and saves them.
    
    Args:
        input_path (str): Path to input .txt file.
        output_path (str): Path to save chunked text files.
        chunk_size (int): Max tokens per chunk.
        chunk_overlap (int): Overlap between chunks.
    """
    # Read text file
    with open(input_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Split into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " "],
    )
    chunks = text_splitter.split_text(text)

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Save chunks into one file
    with open(output_path, "w", encoding="utf-8") as f:
        for i, chunk in enumerate(chunks, start=1):
            f.write(f"--- Chunk {i} ---\n")
            f.write(chunk + "\n\n")

    print(f"✅ Processed {os.path.basename(input_path)} → {len(chunks)} chunks saved at {output_path}")


if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_dir = os.path.join(BASE_DIR, "data", "processed")
    output_dir = os.path.join(BASE_DIR, "data", "chunks")

    # Loop through all .txt files in processed folder
    for file_name in os.listdir(input_dir):
        if file_name.endswith(".txt"):
            input_path = os.path.join(input_dir, file_name)
            output_path = os.path.join(output_dir, f"{file_name.replace('.txt', '')}_chunks.txt")

            split_text_file(input_path, output_path)