"""Warstwa dostępu do ChromaDB."""

import chromadb
from chromadb.utils import embedding_functions

from .config import RAGConfig


def get_chroma_collection(config: RAGConfig):
    """Zwraca kolekcję ChromaDB z podpiętym modelem embeddingowym."""
    client = chromadb.PersistentClient(path=config.db_path)

    embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=config.model_name
    )

    collection = client.get_or_create_collection(
        name=config.collection_name,
        embedding_function=embedding_fn,
    )
    return collection
