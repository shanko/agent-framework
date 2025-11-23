# Web Scraper Agent Template

Intelligent web scraping with multi-agent coordination using Vanaras.

## Features

- **Single URL Scraping**: Extract title, text, and links
- **Memory Storage**: Store scraped content in FAISS vector store
- **Semantic Search**: Query scraped content
- **Multi-Agent Crew**: Parallel scraping with Planner → Scrapers → Analyzer → Reporter workflow

## Quick Start

### Install Dependencies

```bash
pip install requests beautifulsoup4
```

### Scrape a Single URL

```bash
python scraper.py scrape https://example.com
```

Output:
```
🌐 Scraping: https://example.com
  ✅ Scraped and stored: Example Domain
  📄 Found 1 links

💾 Saved to scraped_data.json
```

### Search Scraped Content

```bash
python scraper.py search "machine learning"
```

### Multi-Agent Scraping

```bash
python scraper.py crew https://example.com https://example.org https://example.net
```

This creates a crew with:
- **Planner**: Creates scraping strategy
- **Scrapers** (2): Parallel scraping
- **Analyzer**: Extracts insights
- **Reporter**: Generates summary

## How It Works

```python
from vanaras.memory.memory_store import add_memory, search_memories
import requests
from bs4 import BeautifulSoup

# Scrape
response = requests.get(url)
soup = BeautifulSoup(response.content, 'html.parser')
text = soup.get_text()

# Store
add_memory(role="web_scraper", text=text, category="web_scrape")

# Search
query_emb = get_embedding("your query")
results = search_memories(query_emb, top_k=3)
```

## Customization

### Add Custom Extractors

```python
def extract_tables(soup):
    tables = []
    for table in soup.find_all('table'):
        # Extract table data
        pass
    return tables
```

### Filter Links

```python
# Only scrape specific domains
allowed_domains = ['example.com', 'example.org']
links = [l for l in links if any(d in l for d in allowed_domains)]
```

### Rate Limiting

```python
import time

for url in urls:
    scrape_url(url)
    time.sleep(2)  # Wait 2 seconds between requests
```

## Best Practices

1. **Respect robots.txt**: Check site's scraping policy
2. **Rate limiting**: Don't overwhelm servers
3. **User-Agent**: Set a descriptive User-Agent header
4. **Error handling**: Handle network errors gracefully
5. **Data validation**: Verify extracted data quality

## Learn More

- [Memory Store API](../../../vanaras/memory/memory_store.py)
- [Multi-Agent Crews](../../../vanaras/core/crew.py)
- [BeautifulSoup Docs](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
