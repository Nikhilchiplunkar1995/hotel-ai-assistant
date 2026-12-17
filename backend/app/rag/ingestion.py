
import hashlib
from functools import lru_cache
from pathlib import Path

import chromadb
from pypdf import PdfReader
from app.config import BACKEND_DIR, ConfigurationError, get_required_setting

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768

chroma_client = chromadb.PersistentClient(path=str(BACKEND_DIR / "chroma_db"))
collection = chroma_client.get_or_create_collection(
    name="hotel_documents",
    metadata={"hnsw:space": "cosine"}
)


@lru_cache(maxsize=1)
def _get_gemini_client():
    try:
        from google import genai
    except ImportError as exc:
        raise ConfigurationError(
            "Gemini SDK is missing. Install backend dependencies with "
            "'pip install -r requirements.txt'."
        ) from exc

    return genai.Client(api_key=get_required_setting("GEMINI_API_KEY"))


def generate_embeddings(
    texts: list[str],
    task_type: str = "RETRIEVAL_DOCUMENT"
) -> list[list[float]]:
    client = _get_gemini_client()
    from google.genai import types

    all_embeddings = []
    batch_size = 50

    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBEDDING_DIMENSION
            )
        )

        if not response.embeddings or len(response.embeddings) != len(batch):
            raise RuntimeError("Gemini returned an incomplete embedding response.")

        for embedding in response.embeddings:
            values = embedding.values
            if values is None or len(values) != EMBEDDING_DIMENSION:
                raise RuntimeError(
                    "Gemini returned an embedding with an unexpected dimension."
                )
            all_embeddings.append(values)

    if len(all_embeddings) != len(texts):
        raise ValueError("Embedding count does not match input text count.")

    return all_embeddings


def upload_document(file_path: str) -> int:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    reader = PdfReader(str(path))
    chunks = []
    metadatas = []
    chunk_size = 700

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        for start in range(0, len(page_text), chunk_size):
            chunk = page_text[start:start + chunk_size].strip()
            if chunk:
                chunks.append(chunk)
                metadatas.append({
                    "source": path.name,
                    "page": page_number
                })

    if not chunks:
        raise ValueError("No extractable text found in the PDF. Scanned PDFs may require OCR.")

    doc_hash = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    ids = [f"{doc_hash}_{index}" for index in range(len(chunks))]
    embeddings = generate_embeddings(chunks, task_type="RETRIEVAL_DOCUMENT")

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)
