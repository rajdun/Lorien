"""Konfiguracja bazy wektorowej."""

from dataclasses import dataclass


@dataclass
class RAGConfig:
    """Parametry połączenia z ChromaDB oraz embedding model."""

    db_path: str = "./baza_wiedzy"
    collection_name: str = "Eregion"
    model_name: str = "BAAI/bge-m3"
    # Parametry dzielenia tekstu
    chunk_size: int = 1200
    chunk_overlap: int = 250
