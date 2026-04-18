import re
from pypdf import PdfReader

def extract_text_from_pdf(pdf_path):
    """Extracts text from PDF and performs basic cleaning."""
    reader = PdfReader(pdf_path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
    
    # Simple noise removal (headers/footers usually follow specific patterns, but here we just clean whitespace)
    cleaned_text = re.sub(r'\s+', ' ', full_text).strip()
    return cleaned_text

def segment_paragraphs(text):
    """Segments text into paragraphs based on double newlines or large spaces."""
    # Since extract_text might flatten paragraphs, we'll try to split by sentence groups 
    # or rely on the original PDF's newlines if they are preserved.
    # A more robust way is to look for pattern: . \n
    paragraphs = re.split(r'\n\s*\n', text)
    if len(paragraphs) < 2:
        # Fallback: split by sentences if it's just one big block
        sentences = re.split(r'(?<=[.!?])\s+', text)
        paragraphs = []
        chunk_size = 5 # 5 sentences per "paragraph" for analysis if needed
        for i in range(0, len(sentences), chunk_size):
            paragraphs.append(" ".join(sentences[i:i+chunk_size]))
    
    # Assign IDs
    segmented = [{"id": i + 1, "text": p.strip()} for i, p in enumerate(paragraphs) if len(p.strip()) > 50]
    return segmented
