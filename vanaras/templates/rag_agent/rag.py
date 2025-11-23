#!/usr/bin/env python3
"""
RAG (Retrieval-Augmented Generation) Agent
Uses Vanaras' built-in FAISS memory store for document retrieval.
"""

from vanaras.memory.memory_store import add_memory, search_memories
from vanaras.llm.embedder import get_embedding
from vanaras.analysis.project_loader import ProjectLoader
from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process


def index_documents(docs_path: str, category: str = "docs"):
    """
    Load and index documents from a directory into the FAISS vector store.
    
    Args:
        docs_path: Path to directory containing documents (.md, .txt files)
        category: Category label for the documents
    """
    print(f"📚 Loading documents from {docs_path}...")
    
    loader = ProjectLoader(docs_path)
    files = loader.discover_files(extensions=['.md', '.txt', '.py'])
    
    indexed = 0
    for file_path in files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Add to memory store (automatically generates embeddings)
            add_memory(
                role="document",
                text=content,
                category=category
            )
            indexed += 1
            print(f"  ✅ Indexed: {file_path}")
        except Exception as e:
            print(f"  ❌ Failed to index {file_path}: {e}")
    
    print(f"\n✨ Indexed {indexed} documents")


def query_documents(query: str, top_k: int = 3):
    """
    Search the indexed documents for relevant content.
    
    Args:
        query: Search query
        top_k: Number of results to return
        
    Returns:
        List of relevant document chunks with scores
    """
    print(f"\n🔍 Searching for: '{query}'")
    
    # Generate query embedding
    query_emb = get_embedding(query)
    
    # Search memory store
    results = search_memories(query_emb, top_k=top_k)
    
    print(f"\n📄 Found {len(results)} results:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. Score: {result['score']:.4f}")
        print(f"   Category: {result['category']}")
        print(f"   Text preview: {result['text'][:200]}...")
    
    return results


def create_rag_agent():
    """
    Create a RAG-enabled agent that can answer questions using the document store.
    """
    agent = Agent(
        role="Documentation Assistant",
        goal="Answer user questions using the indexed documentation",
        backstory="You are an expert at finding relevant information and providing concise answers.",
        tools=["search_memories", "read_file"]
    )
    return agent


def main():
    """
    Example RAG workflow:
    1. Index documents
    2. Query the index
    3. Use results with an agent
    """
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python rag.py index <docs_path>     # Index documents")
        print("  python rag.py query <question>      # Query indexed docs")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "index":
        if len(sys.argv) < 3:
            print("❌ Please provide a path to index")
            print("   Example: python rag.py index ./docs")
            sys.exit(1)
        
        docs_path = sys.argv[2]
        index_documents(docs_path)
    
    elif command == "query":
        if len(sys.argv) < 3:
            print("❌ Please provide a query")
            print("   Example: python rag.py query 'How does the Tool Registry work?'")
            sys.exit(1)
        
        query = " ".join(sys.argv[2:])
        results = query_documents(query, top_k=3)
        
        # Optional: Use results with an agent
        if results:
            print("\n🤖 Generating answer with agent...")
            agent = create_rag_agent()
            
            # Combine results into context
            context = "\n\n".join([r['text'][:500] for r in results])
            prompt = f"Based on this context:\n\n{context}\n\nAnswer: {query}"
            
            # Note: You would call agent.execute() here with the prompt
            print(f"\n💡 Context prepared for agent (showing first result):")
            print(results[0]['text'][:300] + "...")
    
    else:
        print(f"❌ Unknown command: {command}")
        print("   Use 'index' or 'query'")
        sys.exit(1)


if __name__ == "__main__":
    main()
