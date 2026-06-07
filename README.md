# Lorien — Local RAG + MCP Server

A local Retrieval-Augmented Generation (RAG) system with an **MCP (Model Context Protocol)** server built on [ChromaDB](https://www.trychroma.com/) and the [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) embedding model. Ingest documents (PDF, TXT, MD) and query them from any MCP-compatible client (e.g. Claude Desktop, Zed, VS Code via MCP).

## Features

- **Ingest** PDF, TXT, and MD files into a local vector database
- **Semantic search** via an MCP tool (`search_project_knowledge`)
- **Chunking** with configurable size and overlap
- **Persistent** ChromaDB storage on disk
- No external API keys required — runs entirely offline

## Requirements

- Python 3.10+
- ~2.2 GB disk space for the embedding model (downloaded on first run)

## Installation

```bash
# Clone the repo
git clone <repo-url>
cd Lorien

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate   # Linux / macOS
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
```

## Usage

Lorien has two CLI modes: `add` (ingest documents) and `mcp` (run the MCP server).

### 1. Ingest a document

```bash
python -m src add --file path/to/document.pdf
```

Supported formats: `.pdf`, `.txt`, `.md`

Optional flags:
| Flag | Default | Description |
|------|---------|-------------|
| `--db-path` | `./baza_wiedzy` | ChromaDB persistence directory |
| `--collection` | `Eregion` | Name of the ChromaDB collection |

Example:

```bash
python -m src add --file ./knowledge/partie.txt --db-path ./my_db --collection MyDocs
```

### 2. Run the MCP server (stdio)

```bash
python -m src mcp
```

This starts a stdio-based MCP server that exposes the `search_project_knowledge` tool.

Optional flags:
| Flag | Default | Description |
|------|---------|-------------|
| `--db-path` | `./baza_wiedzy` | ChromaDB persistence directory |
| `--collection` | `Eregion` | Collection to query |

## Connecting via MCP

The server communicates over **stdio** — the standard MCP transport used by most AI clients.

### Claude Desktop

Add this entry to your `claude_desktop_config.json` (or `mcp_servers.json`):

```json
{
  "mcpServers": {
    "lorien-knowledge": {
      "command": "python",
      "args": ["-m", "src", "mcp", "--db-path", "/absolute/path/to/baza_wiedzy"],
      "cwd": "/absolute/path/to/Lorien"
    }
  }
}
```

### Zed

Add to your Zed `settings.json` under `"mcp_servers"`:

```json
{
  "mcp_servers": {
    "lorien-knowledge": {
      "command": "python",
      "args": ["-m", "src", "mcp", "--db-path", "/absolute/path/to/baza_wiedzy"]
    }
  }
}
```

### VS Code (via MCP extension)

```json
{
  "mcp.servers": {
    "lorien-knowledge": {
      "command": "python",
      "args": ["-m", "src", "mcp", "--db-path", "/absolute/path/to/baza_wiedzy"],
      "cwd": "/absolute/path/to/Lorien"
    }
  }
}
```

> **Important:** Use absolute paths for `--db-path` and `cwd` when configuring MCP clients — the working directory may differ from your project root.

## MCP Tool Reference

The server registers one tool:

| Tool | Description | Parameters |
|------|-------------|------------|
| `search_project_knowledge` | Search the local knowledge base | `query` (str, required), `top_k` (int, optional, default: 4) |

Returns matching text chunks with their source filenames.

## Configuration

All config lives in `src/config.py` — you can edit it directly or pass CLI flags:

| Setting | CLI flag | Default |
|---------|----------|---------|
| DB path | `--db-path` | `./baza_wiedzy` |
| Collection name | `--collection` | `Eregion` |
| Chunk size | — | 1200 chars |
| Chunk overlap | — | 250 chars |
| Embedding model | — | `BAAI/bge-m3` |

## Project Structure

```
Lorien/
├── src/
│   ├── __init__.py
│   ├── cli.py          # CLI argument parser and entry point
│   ├── config.py       # RAGConfig dataclass
│   ├── db.py           # ChromaDB client & embedding function
│   ├── ingestion.py    # Document loading, chunking, and indexing
│   ├── main.py         # Module entry point
│   └── server.py       # MCP server with search tool
├── knowledge/          # Place your documents here
├── requirements.txt
└── README.md
```
