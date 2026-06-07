"""Serwer MCP wystawiający narzędzie do przeszukiwania bazy wiedzy."""

from mcp.server.fastmcp import FastMCP

from .config import RAGConfig
from .db import get_chroma_collection


def create_mcp_server(config: RAGConfig) -> FastMCP:
    """Tworzy instancję serwera MCP z zarejestrowanym narzędziem search."""
    mcp = FastMCP(name=f"{config.collection_name}Knowledge")

    @mcp.tool()
    def search_project_knowledge(query: str, top_k: int = 4) -> str:
        """Przeszukaj lokalną bazę wiedzy wewnętrznych projektów IT."""
        collection = get_chroma_collection(config)
        results = collection.query(query_texts=[query], n_results=top_k)

        if not results["documents"] or not results["documents"][0]:
            return "Nie znaleziono w bazie żadnych informacji pasujących do zapytania."

        chunks: list[str] = []
        for i, doc in enumerate(results["documents"][0]):
            source = results["metadatas"][0][i].get("source", "Nieznane źródło")
            chunks.append(f"--- Fragment (Źródło: {source}) ---\n{doc}\n")

        return "\n".join(chunks)

    return mcp
