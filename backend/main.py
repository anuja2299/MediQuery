import os
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from backend import database
from backend.rag_pipeline import answer_question
from backend.retriever import add_chunks, delete_document, list_documents
from backend.document_processor import looks_like_policy, process_pdf
import threading


UPLOAD_DIR = "data/uploads"
MAX_MB = 20
os.makedirs(UPLOAD_DIR, exist_ok=True)
database.init_db()


SAMPLE_DIR = "sample_documents"


def preload_samples():
    if list_documents() or not os.path.isdir(SAMPLE_DIR):
        return
    for f in sorted(os.listdir(SAMPLE_DIR)):
        if f.lower().endswith(".pdf"):
            add_chunks(process_pdf(os.path.join(SAMPLE_DIR, f)))


threading.Thread(target=preload_samples, daemon=True).start()

app = FastAPI(title="MediQuery API")


class ChatRequest(BaseModel):
    question: str
    session_id: str
    source: Optional[str] = None  # restrict to one document


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file (.pdf).")
    content = file.file.read()
    if len(content) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"This file is too large. Please upload a PDF under {MAX_MB} MB.")

    name = os.path.basename(file.filename)
    path = os.path.join(UPLOAD_DIR, name)
    with open(path, "wb") as f:
        f.write(content)

    ok, _ = looks_like_policy(path)
    if not ok:
        os.remove(path)
        raise HTTPException(
            422,
            "This doesn't look like a health insurance or healthcare policy document, "
            "so I can't use it. Please upload a policy wording, benefits brochure or "
            "claims FAQ (a text-based PDF, not a scanned image).",
        )

    chunks = process_pdf(path)
    if not chunks:
        os.remove(path)
        raise HTTPException(
            422, "I couldn't read any text in this PDF. It may be a scanned image. "
                 "Please upload a text-based PDF."
        )
    add_chunks(chunks)
    return {
        "filename": name,
        "chunks": len(chunks),
        "pages": len({c["page"] for c in chunks}),
    }


@app.get("/documents")
def documents():
    return {"documents": list_documents()}


@app.delete("/documents/{name}")
def remove_document(name: str):
    delete_document(name)
    path = os.path.join(UPLOAD_DIR, os.path.basename(name))
    if os.path.exists(path):
        os.remove(path)
    return {"deleted": name}


@app.post("/chat")
def chat(req: ChatRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(400, "Question is empty.")
    if len(question) > 1000:
        raise HTTPException(400, "Question is too long (max 1000 characters).")

    past = database.get_history(req.session_id, limit=3)
    history = [(m["question"], m["answer"]) for m in past]

    result = answer_question(question, source=req.source, history=history)
    database.save_message(req.session_id, question, result["answer"], result["sources"])
    return result


@app.get("/history/{session_id}")
def history(session_id: str):
    return {"messages": database.get_history(session_id)}