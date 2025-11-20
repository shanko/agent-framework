from typing import List, Dict, Optional
from vanaras.memory.memory_store import add_memory, search_memories

class MemoryAgent:
    def __init__(self):
        self.short_term: List[str] = []
        self.entities: Dict[str, str] = {}

    def add(self, role: str, text: str, category: str = "general"):
        """Adds to long-term memory (FAISS)."""
        return add_memory(role, text, None, category)

    def search(self, query: str, top_k: int = 5):
        """Searches long-term memory."""
        from vanaras.llm.embedder import get_embedding

        emb = get_embedding(query)
        return search_memories(emb, top_k=top_k)

    def add_short_term(self, message: str):
        """Adds to short-term context window."""
        self.short_term.append(message)
        # Optional: Limit size
        if len(self.short_term) > 10:
            self.short_term.pop(0)

    def get_short_term(self) -> str:
        """Returns short-term memory as a string."""
        return "\n".join(self.short_term)

    def add_entity(self, key: str, value: str):
        """Adds or updates an entity."""
        self.entities[key] = value

    def get_entity(self, key: str) -> Optional[str]:
        """Retrieves an entity."""
        return self.entities.get(key)
