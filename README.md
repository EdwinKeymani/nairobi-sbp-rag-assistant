# Nairobi County Single Business Permit (SBP) RAG Assistant

**Live Demo:** https://<your-service-name>.onrender.com
**GitHub Repo:** https://github.com/EdwinKeymani/nairobi-sbp-rag-assistant

> **Deployment Note:** The local pipeline was built and evaluated using ChromaDB and `sentence-transformers` (`all-MiniLM-L6-v2`). To deploy reliably inside Render's 512 MB free-tier RAM limit without PyTorch CUDA overhead, the hosted API (`app.py`) uses a lightweight `scikit-learn` TF-IDF retriever over the same 220-word chunked PDFs and serves a dark minimal web chat UI at `/`.


A source-grounded question-answering assistant for the Nairobi City County Single Business Permit (SBP) application process. Every answer is retrieved strictly from official public documents, quotes the exact source file and page number, and refuses to answer when the retrieved context does not pass the relevance gate.

## Tech Stack
- **Python 3.13**
- **ChromaDB** (local persistent vector store)
- **sentence-transformers** (`all-MiniLM-L6-v2` embeddings)
- **pypdf** (PDF text extraction)
- **FastAPI & Uvicorn** (optional REST API wrapper)

## Sources Collected (`sources/`)
1. `eProcedures Kenya.pdf` — Step-by-step Nairobi City County Single Business Permit procedure, required documents, fees (KES 200 application fee + KES 15,000 sample permit fee), and processing duration from `https://eprocedures.investkenya.go.ke/procedure/266/169?l=en`.
2. `BR1_application_form.pdf` — Official Nairobi City County Business Registration Form (BR-1) from `https://eprocedures.investkenya.go.ke/media/Application%20form%20%20for%20single%20business%20permit.pdf`.

*(Note: `Single_Business_Permit.2.pdf` was excluded after inspection showed it is a scanned image PDF with no selectable text layer for `pypdf` to extract.)*

## Setup & Usage (Windows Git Bash)
```bash
py -3.13 -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt

# Run interactive Q&A
python app.py

# Run the 10-question applicant evaluation
python eval_questions.py

# Optional: start the local FastAPI server
uvicorn api:app --reload
