import os
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SOURCES_DIR = "./sources"

_chunks = []
_metadatas = []
_vectorizer = None
_matrix = None


def chunk_text(text, chunk_size=220, overlap=40):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        start += chunk_size - overlap
    return chunks


def index_folder(folder_path=SOURCES_DIR):
    global _chunks, _metadatas, _vectorizer, _matrix
    _chunks, _metadatas = [], []

    if not os.path.isdir(folder_path):
        print(f"Folder not found: {folder_path}")
        return

    for filename in sorted(os.listdir(folder_path)):
        if not filename.lower().endswith(".pdf"):
            continue
        reader = PdfReader(os.path.join(folder_path, filename))
        for page_num, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if not text:
                continue
            for chunk in chunk_text(text):
                _chunks.append(chunk)
                _metadatas.append({"source": filename, "page": page_num})

    if _chunks:
        _vectorizer = TfidfVectorizer(stop_words="english")
        _matrix = _vectorizer.fit_transform(_chunks)
        print(f"Indexed {len(_chunks)} chunks from {folder_path}.")
    else:
        print(f"No PDF text found in {folder_path}.")


def answer_question(question, top_k=3, min_score=0.08):
    if not _chunks or _vectorizer is None or _matrix is None:
        return "No indexed documents available."

    q_vec = _vectorizer.transform([question])
    scores = cosine_similarity(q_vec, _matrix).flatten()
    top_indices = scores.argsort()[::-1][:top_k]

    if scores[top_indices[0]] < min_score:
        return (
            "I cannot answer this from the collected Nairobi County SBP sources. "
            "No matching information was found."
        )

    lines = ["Answer grounded strictly in collected sources:\n"]
    rank = 1
    for idx in top_indices:
        score = float(scores[idx])
        if score < min_score:
            continue
        meta = _metadatas[idx]
        snippet = _chunks[idx][:350].replace("\n", " ")
        lines.append(
            f'[{rank}] Quote ({meta["source"]}, Page {meta["page"]}, score={score:.2f}): "{snippet}..."'
        )
        rank += 1
    return "\n".join(lines)


if __name__ == "__main__":
    index_folder()
    while True:
        q = input("\nAsk about Nairobi SBP (or 'quit'): ").strip()
        if q.lower() in ("quit", "exit"):
            break
        if q:
            print("\n" + answer_question(q))
