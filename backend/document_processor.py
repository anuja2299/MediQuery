import os
import fitz  # PyMuPDF
import pymupdf


def extract_pages(pdf_path):
    """Return a list of {'page': number, 'text': text} for each non-empty page."""
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        if text:
            pages.append({"page": i + 1, "text": text})
    doc.close()
    return pages


def chunk_text(text, chunk_size=800, overlap=150):
    """Split text into overlapping chunks (about 800 characters each)."""
    text = " ".join(text.split())  # clean up extra whitespace/newlines
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        # try not to cut in the middle of a word
        if end < len(text):
            last_space = text.rfind(" ", start, end)
            if last_space > start + chunk_size // 2:
                end = last_space
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def process_pdf(pdf_path):
    """PDF -> list of chunks, each with text, source filename and page number."""
    source = os.path.basename(pdf_path)
    results = []
    for page in extract_pages(pdf_path):
        for n, chunk in enumerate(chunk_text(page["text"])):
            results.append({
                "id": f"{source}_p{page['page']}_c{n}",
                "text": chunk,
                "source": source,
                "page": page["page"],
            })
    return results

POLICY_KEYWORDS = [
    "policy", "insured", "insurer", "insurance", "premium", "claim", "coverage",
    "sum insured", "exclusion", "waiting period", "pre-existing", "hospitalisation",
    "hospitalization", "cashless", "reimbursement", "deductible", "co-pay", "copay",
    "benefit", "network hospital", "tpa", "renewal", "grace period", "inpatient",
    "in-patient", "day care", "maternity", "room rent", "irdai", "member",
]


def looks_like_policy(pdf_path, min_matches=5):
    """Rough check: does this PDF contain enough insurance/healthcare-policy vocabulary?"""
    text = " ".join(p["text"] for p in extract_pages(pdf_path)).lower()
    matched = [k for k in POLICY_KEYWORDS if k in text]
    print(f"[doc check] {pdf_path}: {len(matched)} keywords matched: {matched}")
    return len(matched) >= min_matches, matched