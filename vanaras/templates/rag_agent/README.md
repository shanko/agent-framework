# RAG Agent Template

A Retrieval-Augmented Generation (RAG) agent using Vanaras' built-in FAISS vector store.

## Features

- **Document Indexing**: Load and index markdown, text, and Python files
- **Semantic Search**: Query documents using vector similarity
- **FAISS Vector Store**: Fast, local vector database (no external dependencies)
- **Agent Integration**: Use search results with Vanaras agents

## Quick Start

### 1. Index Documents

```bash
python rag.py index ./docs
```

This will:
- Load all `.md`, `.txt`, and `.py` files from `./docs`
- Generate embeddings for each document
- Store them in the FAISS vector store

### 2. Query Documents

```bash
python rag.py query "How does the Tool Registry work?"
```

This will:
- Generate an embedding for your query
- Search the vector store for similar documents
- Return the top 3 most relevant results

## How It Works

```python
from vanaras.memory.memory_store import add_memory, search_memories
from vanaras.llm.embedder import get_embedding

# Index a document
add_memory(
    role="document",
    text="Your document content here",
    category="docs"
)

# Query
query_emb = get_embedding("your question")
results = search_memories(query_emb, top_k=3)
```

## Customization

### Use Better Embeddings

The default embedder uses SHA256-based pseudo-embeddings. For production, upgrade to real semantic embeddings:

```python
# vanaras/llm/embedder.py
def get_embedding(text: str) -> List[float]:
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer('all-MiniLM-L6-v2')
    return model.encode(text).tolist()
```

Install: `pip install sentence-transformers`

### Change Document Types

Edit the `index_documents()` function:

```python
files = loader.discover_files(extensions=['.md', '.txt', '.rst', '.json'])
```

### Adjust Search Results

Change `top_k` parameter:

```python
results = query_documents(query, top_k=5)  # Get 5 results instead of 3
```

## Integration with Agents

```python
from vanaras.core.agent import Agent

agent = Agent(
    role="Documentation Assistant",
    goal="Answer questions using the indexed docs",
    tools=["search_memories"]
)

# Agent can now call search_memories as a tool
```

## Next Steps

- Add more document types (PDF, HTML, etc.)
- Implement chunking for large documents
- Add metadata filtering (by category, date, etc.)
- Create a web UI for querying

## Learn More

- [Vanaras Documentation](../../../docs/API_REFERENCE.md)
- [Memory Store API](../../../vanaras/memory/memory_store.py)
- [Tool Registry](../../../vanaras/tools/registry.py)
