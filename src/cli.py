"""CLI — punkt wejścia."""

import argparse
import os
import sys

from .config import RAGConfig
from .ingestion import process_document
from .server import create_mcp_server


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Lokalny system RAG + MCP Server z BAAI/bge-m3"
    )
    parser.add_argument(
        "mode",
        choices=["add", "mcp"],
        help="Tryb: 'add' (ładuj plik) | 'mcp' (serwer stdio)",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        help="Ścieżka do pliku (wymagane w trybie 'add')",
    )
    parser.add_argument(
        "--db-path",
        type=str,
        default="./baza_wiedzy",
        help="Ścieżka do katalogu bazy ChromaDB (domyślnie: ./baza_wiedzy)",
    )
    parser.add_argument(
        "--collection",
        type=str,
        default="Eregion",
        help="Nazwa kolekcji w ChromaDB (domyślnie: Eregion)",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    config = RAGConfig(
        db_path=args.db_path,
        collection_name=args.collection,
    )

    if args.mode == "add":
        if not args.file:
            print("Błąd: tryb 'add' wymaga --file (np. --file projekt.pdf).")
            sys.exit(1)
        if not os.path.exists(args.file):
            print(f"Błąd: plik '{args.file}' nie istnieje.")
            sys.exit(1)
        process_document(args.file, config)

    elif args.mode == "mcp":
        mcp = create_mcp_server(config)
        mcp.run()
