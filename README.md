---
title: MediQuery
emoji: 🩺
sdk: docker
app_port: 7860
---

# MediQuery – AI-Powered Healthcare Document Assistant

MediQuery is an AI-powered healthcare document assistant that helps users understand and retrieve information from health insurance policy documents. It uses Retrieval-Augmented Generation (RAG) to process uploaded PDF documents, generate semantic embeddings, retrieve relevant information using ChromaDB, and generate context-aware responses using Google's Gemini API. Users can ask questions about policy coverage, waiting periods, exclusions, and other policy-related information while receiving answers supported by relevant document references and page numbers.

**Disclaimer:** MediQuery is strictly a document-information assistant designed to help users understand the contents of uploaded healthcare and insurance documents. It does not provide medical advice, diagnosis, treatment recommendations, or professional insurance/legal advice. Users should verify important information with their insurance provider or a qualified professional.

---

## Application Screenshot

<!-- Add your actual application screenshot here -->

![MediQuery Application Screenshot](docs/images/mediquery-dashboard.png)

*Figure: MediQuery – AI-powered document question-answering interface.*

---

## Key Features

- **PDF Document Upload:** Upload healthcare and insurance policy documents for processing.
- **Intelligent Document Processing:** Extract text and divide documents into manageable chunks.
- **Semantic Search:** Retrieve relevant document passages using embedding-based similarity search.
- **RAG-Based Question Answering:** Generate context-aware answers using retrieved document information and Gemini.
- **Source Citations:** Display supporting document references and page numbers alongside answers.
- **Contextual Responses:** Answer questions based on the uploaded documents rather than relying solely on general model knowledge.
- **Information Retrieval:** Find relevant information about policy coverage, exclusions, waiting periods, and conditions.
- **Response Guardrails:** Apply basic input filtering and document-grounded response instructions to reduce unsupported answers.

---

## System Architecture

MediQuery follows a Retrieval-Augmented Generation (RAG) architecture.

### Architecture Flow

```text
           User Uploads PDF
                  |
                  v
          PDF Text Extraction
                  |
                  v
             Text Chunking
                  |
                  v
          Embedding Generation
          (Sentence Transformers)
                  |
                  v
              ChromaDB
           (Vector Storage)
                  |
                  |
          User Asks a Question
                  |
                  v
          Question Embedding
                  |
                  v
        Semantic Similarity Search
                  |
                  v
          Relevant Chunk Retrieval
                  |
                  v
             Gemini API
          (Context + Question)
                  |
                  v
          Contextual Answer
                  |
                  v
       Answer with Source Citations
```

### Architecture Explanation

1. **PDF Processing:** Uploaded PDF documents are processed to extract their textual content and associated page information.
2. **Text Chunking:** Extracted text is divided into smaller, overlapping chunks to support efficient retrieval.
3. **Embedding Generation:** Sentence Transformers converts document chunks into numerical vector representations.
4. **Vector Storage:** Generated embeddings and associated metadata are stored in ChromaDB.
5. **Retrieval:** When a user submits a question, the system generates a query embedding and searches ChromaDB for semantically relevant document chunks.
6. **LLM Generation:** Retrieved passages and the user's question are provided to Google's Gemini API to generate a context-aware response.
7. **Source Citations:** The generated response is presented with relevant document references and page information.

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend / API | FastAPI |
| LLM | Google Gemini API |
| Embedding Model | Sentence Transformers |
| Vector Database | ChromaDB |
| PDF Processing | PyMuPDF |
| AI Architecture | Retrieval-Augmented Generation (RAG) |
| Environment Management | Python Virtual Environment |
| Version Control | Git and GitHub |

---

## Project Structure

```text
MediQuery/
│
├── backend/
│   ├── main.py
│   ├── document_processor.py
│   ├── embeddings.py
│   ├── retriever.py
│   └── rag_pipeline.py
│
├── frontend/
│   └── app.py
│
├── tests/
│   └── test_rag.py
│
├── docs/
│   └── images/
│       └── mediquery-dashboard.png
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*Note: The structure above is illustrative. Update it to match the actual files and directories in your repository.*

---

## Installation and Setup

### Prerequisites

- Python 3.10 or later (depending on dependency compatibility).
- pip package manager.
- Google Gemini API key.
- Git.

### Step 1: Clone the Repository

```bash
git clone https://github.com/anuja2299/MediQuery.git

cd MediQuery
```

### Step 2: Create a Virtual Environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
```

Add any additional configuration variables required by the application.

Never commit your actual API key or `.env` file to GitHub.

### Step 5: Start the Backend

Open a terminal in the project root and run:

```bash
uvicorn backend.main:app --reload
```

The FastAPI server will be available at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 6: Start the Frontend

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

The application will generally be available at:

```text
http://localhost:8501
```

*Adjust the backend and frontend commands if your actual application uses different entry-point filenames or startup configurations.*

---

## Evaluation

MediQuery is evaluated using a collection of test questions designed to assess document retrieval and answer generation.

The evaluation focuses on the following aspects:

| Evaluation Metric | Description | Result |
|---|---|---|
| Retrieval Accuracy | Ability to retrieve relevant document passages | [Add measured result] |
| Answer Correctness | Whether generated answers match the source documents | [Add measured result] |
| Citation Accuracy | Whether citations point to supporting document pages | [Add measured result] |
| Response Time | Time taken to generate an answer | [Add measured result] |
| Unsupported Question Handling | Ability to handle questions without sufficient document evidence | [Add measured result] |

**Evaluation Dataset:** [Add the number of test questions and documents used.]

Evaluation results should be updated based on actual testing. These metrics are intended to assess retrieval quality, answer reliability, and the consistency of source references.

---

## Limitations

- **Scanned PDFs:** The current implementation supports text-based PDFs. Scanned documents containing images of text may not be processed correctly because OCR support is not currently implemented.
- **Prompt Injection Protection:** Input validation uses a basic regex-based filtering mechanism. This is a preliminary safeguard and does not provide comprehensive protection against prompt injection or malicious document content.
- **Document Extraction:** Complex PDF layouts, tables, and formatting may affect text extraction and retrieval quality.
- **LLM Dependency:** Answer generation depends on the availability of the Gemini API and its applicable usage limits.
- **Context Limitations:** The quality of generated responses depends on the relevance and completeness of the retrieved document chunks.
- **Hallucination Risk:** Although responses are grounded in retrieved document content, the LLM may occasionally generate inaccurate or unsupported information. Source verification is recommended.
- **Domain Scope:** MediQuery is designed for document-based information retrieval and does not replace professional medical or insurance consultation.

---

## Future Enhancements

- OCR support for scanned PDF documents.
- Advanced prompt-injection detection and security controls.
- Improved retrieval using hybrid search and reranking.
- More comprehensive RAG evaluation and response-quality monitoring.
- Support for additional document formats.
- User authentication and persistent document management.
- Advanced multi-document comparison and information extraction.
- Deployment with scalable cloud infrastructure.

---

## Project Objective

The objective of MediQuery is to demonstrate the practical application of Generative AI and Retrieval-Augmented Generation in building document-grounded question-answering systems.

The project combines semantic search, embedding generation, vector databases, LLM integration, Python backend development, and response evaluation to create a practical AI-powered document assistant.

---

**Developed by:** Anuja K U

**Technologies:** Python | FastAPI | Streamlit | Gemini API | Sentence Transformers | ChromaDB | RAG

**GitHub:** https://github.com/anuja2299/MediQuery