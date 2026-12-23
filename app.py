import os
import chromadb
from chromadb.utils import embedding_functions
from pypdf import PdfReader

SOURCES_DIR = "./sources"
DB_DIR = "./sbp_rag_db"

client_db = chromadb.PersistentClient(path=DB_DIR)
ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)
collection = client_db.get_or_create_collection(
    name="nairobi_sbp_docs",
    embedding_function=ef,
)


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
    all_chunks, all_ids, all_metadatas = [], [], []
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
            for i, chunk in enumerate(chunk_text(text)):
                all_chunks.append(chunk)
                all_ids.append(f"{filename}_p{page_num}_c{i}")
                all_metadatas.append({"source": filename, "page": page_num})

    if all_chunks:
        collection.upsert(
            documents=all_chunks,
            ids=all_ids,
            metadatas=all_metadatas,
        )
        print(f"Indexed {len(all_chunks)} chunks from {folder_path}.")
    else:
        print(f"No PDF text found in {folder_path}. Add the SBP PDFs first.")


def answer_question(question, top_k=3, max_distance=0.65):

    results = collection.query(
        query_texts=[question],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    dists = results["distances"][0]

    # Context gate: refuse if even the closest chunk is too far away semantically
    if not docs or dists[0] > max_distance:
        return (
            "I cannot answer this from the collected Nairobi County SBP sources. "
            "No matching information was found."
        )

    lines = ["Answer grounded strictly in collected sources:\n"]
    for i, (doc, meta, dist) in enumerate(zip(docs, metas, dists), start=1):
        if dist > max_distance:
            continue
        source = meta.get("source", "Unknown") if meta else "Unknown"
        page = meta.get("page", "?") if meta else "?"
        snippet = doc[:350].replace("\n", " ")
        lines.append(f'[{i}] Quote ({source}, Page {page}, dist={dist:.2f}): "{snippet}..."')
    return "\n".join(lines)


if __name__ == "__main__":
    index_folder()
    while True:
        q = input("\nAsk about Nairobi SBP (or 'quit'): ").strip()
        if q.lower() in ("quit", "exit"):
            break
        if q:
            print("\n" + answer_question(q))
