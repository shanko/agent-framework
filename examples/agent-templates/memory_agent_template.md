# MemoryAgent Template

Purpose
- Provide a thin wrapper for adding/searching memories using the `vanaras/memory/memory_store.py` primitives.

Responsibilities
- Call the embedder (`vanaras.llm.embedder.get_embedding`) to obtain vectors when adding/searching.
- Use `memory_store.add_memory`, `search_memories`, `list_memories`, and `get_memory` for CRUD operations.
- Respect file-locking and avoid calling embedding functions while holding the metadata lock.

Example usage (python):

```python
from vanaras.memory.memory_store import add_memory, search_memories
from vanaras.llm.embedder import get_embedding

text = "User prefers concise responses"
add_memory('system', text, None, category='preference')

# search by converting a query to an embedding
query_emb = get_embedding('concise responses')
results = search_memories(query_emb, top_k=5)
```

Important notes
- `memory_store` performs embedding generation BEFORE acquiring the file lock (this prevents long locks).
- The stored metadata includes a `_vector` field; API consumers should not assume vectors are returned by `list_memories` or `get_memory`.
- The FAISS index is persisted to `vanaras/memory/faiss.index` and the metadata JSON to `vanaras/memory/metadata.json`.

Hints for implementers
- When adding a higher-level `MemoryAgent`, mirror `MemoryAgent` in `vanaras/core/memory_agent.py`: provide `add(role,text,category)` and `search(query, top_k)` convenience methods.
- Consider providing an abstract backend interface to support swapping FAISS for other vector DBs.
