#!/usr/bin/env python3
"""
Web Scraper Agent
Intelligent web scraping with multi-agent coordination.
"""

import requests
from bs4 import BeautifulSoup
from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process
from vanaras.memory.memory_store import add_memory, search_memories
from vanaras.llm.embedder import get_embedding
from typing import List, Dict
import json


def scrape_url(url: str) -> Dict:
    """
    Scrape a single URL and extract content.
    
    Args:
        url: URL to scrape
        
    Returns:
        Dict with title, text, links, and metadata
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title
        title = soup.find('title')
        title_text = title.get_text().strip() if title else "No title"
        
        # Extract main text
        for script in soup(["script", "style"]):
            script.decompose()
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        # Extract links
        links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            if href.startswith('http'):
                links.append(href)
        
        return {
            'url': url,
            'title': title_text,
            'text': text[:5000],  # Limit to 5000 chars
            'links': links[:20],  # Limit to 20 links
            'status': 'success'
        }
    except Exception as e:
        return {
            'url': url,
            'error': str(e),
            'status': 'failed'
        }


def scrape_and_store(url: str, category: str = "web_scrape"):
    """
    Scrape a URL and store in memory.
    
    Args:
        url: URL to scrape
        category: Category for memory storage
    """
    print(f"🌐 Scraping: {url}")
    
    result = scrape_url(url)
    
    if result['status'] == 'success':
        # Store in memory
        add_memory(
            role="web_scraper",
            text=f"Title: {result['title']}\n\nContent: {result['text']}",
            category=category
        )
        print(f"  ✅ Scraped and stored: {result['title']}")
        print(f"  📄 Found {len(result['links'])} links")
        return result
    else:
        print(f"  ❌ Failed: {result['error']}")
        return result


def search_scraped_content(query: str, top_k: int = 3):
    """
    Search previously scraped content.
    
    Args:
        query: Search query
        top_k: Number of results
        
    Returns:
        List of relevant scraped pages
    """
    print(f"\n🔍 Searching scraped content for: '{query}'")
    
    query_emb = get_embedding(query)
    results = search_memories(query_emb, top_k=top_k)
    
    print(f"\n📄 Found {len(results)} results:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. Score: {result['score']:.4f}")
        print(f"   Preview: {result['text'][:200]}...")
    
    return results


def create_scraper_crew(urls: List[str]):
    """
    Create a multi-agent scraping crew.
    
    Workflow:
    1. Planner: Analyze URLs and create scraping strategy
    2. Scrapers: Parallel scraping of multiple URLs
    3. Analyzer: Extract insights from scraped data
    4. Reporter: Generate summary report
    """
    # Agents
    planner = Agent(
        role="Scraping Planner",
        goal="Analyze URLs and create an efficient scraping strategy",
        backstory="You excel at organizing web scraping tasks.",
        tools=["read_file"]
    )
    
    scraper_1 = Agent(
        role="Web Scraper 1",
        goal="Scrape assigned URLs and extract content",
        backstory="You are fast and thorough at web scraping.",
        tools=["scrape_url"]
    )
    
    scraper_2 = Agent(
        role="Web Scraper 2",
        goal="Scrape assigned URLs and extract content",
        backstory="You are fast and thorough at web scraping.",
        tools=["scrape_url"]
    )
    
    analyzer = Agent(
        role="Content Analyzer",
        goal="Analyze scraped content and extract insights",
        backstory="You find patterns and key information in text.",
        tools=["search_memories"]
    )
    
    reporter = Agent(
        role="Report Generator",
        goal="Create a comprehensive scraping report",
        backstory="You write clear, structured reports.",
        tools=["write_file"]
    )
    
    # Tasks
    plan_task = Task(
        description=f"Create a scraping plan for {len(urls)} URLs",
        agent=planner,
        expected_output="Scraping strategy"
    )
    
    # Parallel scraping tasks
    scrape_tasks = []
    for i, url in enumerate(urls[:4]):  # Limit to 4 URLs
        agent = scraper_1 if i % 2 == 0 else scraper_2
        task = Task(
            description=f"Scrape {url}",
            agent=agent,
            expected_output="Scraped content",
            dependencies=[plan_task]
        )
        scrape_tasks.append(task)
    
    analyze_task = Task(
        description="Analyze all scraped content",
        agent=analyzer,
        expected_output="Content analysis",
        dependencies=scrape_tasks
    )
    
    report_task = Task(
        description="Generate scraping report",
        agent=reporter,
        expected_output="Final report",
        dependencies=[analyze_task]
    )
    
    # Create crew
    all_tasks = [plan_task] + scrape_tasks + [analyze_task, report_task]
    crew = Crew(
        agents=[planner, scraper_1, scraper_2, analyzer, reporter],
        tasks=all_tasks,
        process=Process.DAG,
        verbose=True
    )
    
    return crew


def main():
    """
    Main entry point for web scraper.
    """
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python scraper.py scrape <url>           # Scrape single URL")
        print("  python scraper.py search <query>         # Search scraped content")
        print("  python scraper.py crew <url1> <url2> ... # Multi-agent scraping")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "scrape":
        if len(sys.argv) < 3:
            print("❌ Please provide a URL")
            print("   Example: python scraper.py scrape https://example.com")
            sys.exit(1)
        
        url = sys.argv[2]
        result = scrape_and_store(url)
        
        # Save to file
        with open('scraped_data.json', 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\n💾 Saved to scraped_data.json")
    
    elif command == "search":
        if len(sys.argv) < 3:
            print("❌ Please provide a search query")
            print("   Example: python scraper.py search 'machine learning'")
            sys.exit(1)
        
        query = " ".join(sys.argv[2:])
        results = search_scraped_content(query)
    
    elif command == "crew":
        if len(sys.argv) < 3:
            print("❌ Please provide URLs to scrape")
            print("   Example: python scraper.py crew https://example.com https://example.org")
            sys.exit(1)
        
        urls = sys.argv[2:]
        print(f"🚀 Starting multi-agent scraping crew for {len(urls)} URLs\n")
        
        crew = create_scraper_crew(urls)
        result = crew.kickoff()
        print(f"\n✨ Scraping complete!")
    
    else:
        print(f"❌ Unknown command: {command}")
        print("   Use 'scrape', 'search', or 'crew'")
        sys.exit(1)


if __name__ == "__main__":
    main()
