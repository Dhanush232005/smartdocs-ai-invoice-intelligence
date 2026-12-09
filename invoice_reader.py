import io
import fitz
import pytesseract
from PIL import Image

def read_invoice(file_bytes: bytes, filename: str):
    """Return extracted text and extraction method. Configure Tesseract on Windows if needed."""
    name = filename.lower()
    if name.endswith(".pdf"):
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        chunks = []
        for page in doc:
            page_text = page.get_text("text").strip()
            if len(page_text) > 30:
                chunks.append(page_text)
            else:
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = Image.open(io.BytesIO(pix.tobytes("png")))
                chunks.append(pytesseract.image_to_string(image))
        return "\n".join(chunks), "PyMuPDF + Tesseract OCR"
    image = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    return pytesseract.image_to_string(image), "Tesseract OCR"
