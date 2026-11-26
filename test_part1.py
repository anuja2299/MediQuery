from backend.document_processor import process_pdf
from backend.retriever import add_chunks, search, list_documents

PDF = "sample_documents/policy.pdf"   # change to your file name

chunks = process_pdf(PDF)
print(f"Created {len(chunks)} chunks")

add_chunks(chunks)
print("Documents stored:", list_documents())

questions = [
    "What is the waiting period for pre-existing diseases?",
    "What documents are needed for a claim?",
    "What is not covered under this policy?",
]

for q in questions:
    print("\n" + "=" * 60)
    print("Q:", q)
    for hit in search(q):
        print(f"\n[{hit['source']} | page {hit['page']} | score {hit['score']}]")
        print(hit["text"][:300], "...")