import os
import pdfplumber

# --- Define base directory (project root) ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --- Define file paths dynamically ---
PDF_FILE = os.path.join(BASE_DIR, "data", "A2000-21.pdf")
TXT_FILE = os.path.join(BASE_DIR, "data", "processed", "IT_ACT2000.txt")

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
    extracted_text = extract_text_from_pdf(PDF_FILE, TXT_FILE)
    print(f"Extracted text saved at {TXT_FILE}")
    print(extracted_text[:1000])
