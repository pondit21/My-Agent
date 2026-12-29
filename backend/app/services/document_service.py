from pathlib import Path
import uuid
from docx import Document as DocxDocument
from fastapi import HTTPException, UploadFile, status
from PIL import Image
from pypdf import PdfReader
import pytesseract

UPLOAD_DIR = Path("uploads")
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg", ".webp"}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


def save_uploaded_file(file: UploadFile) -> tuple[Path, str, str]:
    """Validate extension & size, then store uploaded file safely with a UUID filename."""
    original_name = Path(file.filename or "document.txt").name
    ext = Path(original_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
        )

    content = file.file.read()
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size exceeds the 10 MB limit.",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest_path = UPLOAD_DIR / safe_name
    dest_path.write_bytes(content)
    return dest_path, original_name, ext.lstrip(".")


def extract_text_from_file(file_path: Path, file_type: str) -> str:
    """
    Extract text from PDF, DOCX, TXT, or Image (OCR).
    Raises ValueError if text cannot be extracted—never fabricates content.
    """
    if file_type == "txt":
        text = file_path.read_text(encoding="utf-8", errors="replace").strip()
    elif file_type == "pdf":
        reader = PdfReader(str(file_path))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages).strip()
    elif file_type == "docx":
        doc = DocxDocument(str(file_path))
        text = "\n".join(p.text for p in doc.paragraphs).strip()
    elif file_type in {"png", "jpg", "jpeg", "webp"}:
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image, lang="eng+ben").strip()
        except pytesseract.TesseractNotFoundError as exc:
            raise ValueError(
                "Tesseract OCR binary is not installed on the server. "
                "Install Tesseract OCR (with 'ben' and 'eng' traineddata) to extract text from images."
            ) from exc
    else:
        raise ValueError(f"Unsupported file type: {file_type}")

    if not text:
        raise ValueError(
            "No readable text could be extracted from this file (it may be a scanned PDF or empty)."
        )
    return text
