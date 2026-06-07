"""Ładowanie dokumentów do bazy wektorowej."""

from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from .config import RAGConfig
from .db import get_chroma_collection


def _extract_text(file_path: str) -> str | None:
    """Wyciąga czysty tekst z pliku (PDF / TXT / MD). Zwraca None gdy format nieobsługiwany."""
    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        reader = PdfReader(file_path)
        return "\n".join(
            page.extract_text() for page in reader.pages if page.extract_text()
        )

    if ext in (".txt", ".md"):
        return Path(file_path).read_text(encoding="utf-8")

    print(f"Nieobsługiwany format: {ext}. Użyj .pdf, .txt lub .md.")
    return None


def _split_text(text: str, config: RAGConfig) -> list[str]:
    """Dzieli tekst na chunki z overlapem."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    return splitter.split_text(text)


def process_document(file_path: str, config: RAGConfig):
    """Wczytuje plik, dzieli na chunki i zapisuje w bazie wektorowej."""
    print(f"Przetwarzanie pliku: {file_path}")

    text = _extract_text(file_path)
    if not text:
        return

    chunks = _split_text(text, config)
    filename = Path(file_path).name

    print(
        "Inicjalizacja modelu i bazy wektorowej "
        "(przy pierwszym uruchomieniu pobieranie ~2.2 GB)..."
    )
    collection = get_chroma_collection(config)

    ids = [f"{filename}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": filename} for _ in chunks]

    print(f"Wektoryzacja i zapis {len(chunks)} fragmentów...")
    collection.add(documents=chunks, metadatas=metadatas, ids=ids)
    print(f"Sukces! Dodano plik {filename} do kolekcji '{config.collection_name}'.")
