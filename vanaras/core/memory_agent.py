# vanaras/core/memory_agent.py
from vanaras.memory.memory_store import add_memory, search_memories


class MemoryAgent:
    def add(self, role: str, text: str, category: str = "general"):
        return add_memory(role, text, None, category)

    def search(self, query: str, top_k: int = 5):
        from vanaras.llm.embedder import get_embedding

        emb = get_embedding(query)
        return search_memories(emb, top_k=top_k)
