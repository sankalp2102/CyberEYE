import os
import pdfplumber

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data", "IT_ACT")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

def extract_text_from_pdf(file_path: str, save_path: str = None) -> str:
    """
    Extracts text from a PDF file using pdfplumber and optionally saves it.

    Args:
        file_path (str): Path to the PDF file.
        save_path (str, optional): Path to save extracted text as .txt file.

    Returns:
        str: Extracted text as a single string.
    """
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(text)

    return text


if __name__ == "__main__":
    os.makedirs(PROCESSED_DIR, exist_ok=True)

    for file_name in os.listdir(DATA_DIR):
        if file_name.lower().endswith(".pdf"):
            pdf_path = os.path.join(DATA_DIR, file_name)
            txt_file_name = f"{os.path.splitext(file_name)[0]}.txt"
            txt_path = os.path.join(PROCESSED_DIR, txt_file_name)

            extracted_text = extract_text_from_pdf(pdf_path, txt_path)
            print(f"Extracted text from '{file_name}' → saved as '{txt_file_name}'")
            # print(extracted_text[:500])  # preview first 500 chars
