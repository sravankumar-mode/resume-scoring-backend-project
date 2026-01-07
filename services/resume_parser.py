# services/resume_parser.py

import pdfplumber
import docx
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import os
import re
import fitz  # PyMuPDF


def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


# -----------------------------
# FILTER CANDIDATE RELEVANT LINKS
# -----------------------------
def filter_candidate_links(urls: list) -> list:
    allowed_patterns = [
        r"linkedin\.com",
        r"github\.com",
        r"gitlab\.com",
        r"kaggle\.com",
        r"medium\.com",
        r"behance\.net",
        r"dribbble\.com",
        r"notion\.site",
        r"notion\.so",
        r"about\.me",
        r"portfolio",
        r"devpost\.com",
        r"read\.cv",
        r"\.io$",
        r"\.me$"
    ]

    filtered = []
    for url in urls:
        for pattern in allowed_patterns:
            if re.search(pattern, url, re.IGNORECASE):
                filtered.append(url)
                break

    return list(set(filtered))


# -----------------------------
# EXTRACT LINKS FROM PDF
# -----------------------------
def extract_links_from_pdf(file_path: str) -> list:
    urls = []
    try:
        pdf = fitz.open(file_path)

        for page in pdf:
            links = page.get_links()
            for link in links:
                uri = link.get("uri", None)
                if uri:
                    urls.append(uri)

        pdf.close()
    except:
        pass

    return list(set(urls))


# -----------------------------
# EXTRACT TEXT FROM PDF
# -----------------------------
# def extract_text_from_pdf(file_path: str) -> str:
#     text = ""

#     try:
#         with pdfplumber.open(file_path) as pdf:
#             for page in pdf.pages:
#                 t = page.extract_text()
#                 if t:
#                     text += t + "\n"
#     except Exception:
#         text = ""

#     if len(text.strip()) < 20:
#         return extract_text_via_ocr(file_path)

#     return clean_text(text)

def extract_text_from_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    blocks = []

    for page in doc:
        text_page = page.get_text("blocks")  # block-level extraction
        for block in text_page:
            blocks.append(block[4])  # block text

    doc.close()

    cleaned = "\n".join(blocks)
    
    return clean_text(cleaned)

# -----------------------------
# OCR FALLBACK
# -----------------------------
def extract_text_via_ocr(file_path: str) -> str:
    images = convert_from_path(file_path)
    text = ""

    for img in images:
        text += pytesseract.image_to_string(img) + "\n"

    return clean_text(text)


# -----------------------------
# DOCX EXTRACTION
# -----------------------------
def extract_text_from_docx(file_path: str) -> str:
    doc = docx.Document(file_path)
    return clean_text("\n".join([p.text for p in doc.paragraphs]))


# -----------------------------
# IMAGE EXTRACTION
# -----------------------------
def extract_text_from_image(file_path: str) -> str:
    img = Image.open(file_path)
    return clean_text(pytesseract.image_to_string(img))


# -----------------------------
# MAIN RESUME PARSER
# -----------------------------
def extract_resume_text(file_path: str) -> dict:
    file_lower = file_path.lower()

    embedded_links = []
    if file_lower.endswith(".pdf"):
        embedded_links = extract_links_from_pdf(file_path)

    # extract visible text
    if file_lower.endswith(".pdf"):
        text = extract_text_from_pdf(file_path)
    elif file_lower.endswith(".docx"):
        text = extract_text_from_docx(file_path)
    elif file_lower.endswith((".jpg", ".jpeg", ".png")):
        text = extract_text_from_image(file_path)
    elif file_lower.endswith(".txt"):
        text = clean_text(open(file_path, "r", encoding="utf-8").read())
    else:
        raise ValueError("Unsupported file format")

    # Filter only candidate-specific links
    candidate_links = filter_candidate_links(embedded_links)

    print("\n\ncandidate_links:", candidate_links)
    print("\n\nExtracted Text:", text, "...\n\n")

    return {
        "text": text,
        "links": candidate_links
    }
