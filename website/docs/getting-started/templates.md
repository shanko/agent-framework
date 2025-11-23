---
sidebar_position: 2
---

# Templates

Vanaras comes with 9 production-ready templates to help you get started quickly.

## Usage

List all available templates:
```bash
vanaras init --list
```

Get details about a specific template:
```bash
vanaras init --describe <template_name>
```

Create a new project from a template:
```bash
vanaras init <template_name> --output <directory>
```

## Available Templates

### 1. RAG Agent (`rag_agent`)
A complete Retrieval-Augmented Generation system using FAISS.
- **Features**: Document ingestion, semantic search, context-aware answers.
- **Use Case**: Chat with your documents, knowledge base Q&A.

### 2. Code Analyzer (`code_analyzer`)
AST-based static analysis tool for Python projects.
- **Features**: Complexity metrics, dependency graph, class/function summary.
- **Use Case**: Code review automation, technical debt assessment.

### 3. Multi-Agent Crew (`multi_agent_crew`)
Orchestrates multiple agents to solve complex tasks.
- **Features**: Sequential or hierarchical process, task delegation.
- **Use Case**: Research & report writing, software development lifecycle.

### 4. Web Scraper (`web_scraper`)
Intelligent web scraping agent.
- **Features**: BeautifulSoup integration, recursive crawling, data extraction.
- **Use Case**: Market research, competitor analysis, news aggregation.

### 5. Data Pipeline (`data_pipeline`)
ETL (Extract, Transform, Load) pipeline orchestration.
- **Features**: JSON/CSV processing, data transformation, validation.
- **Use Case**: Data migration, report generation, analytics.

### 6. Testing Framework (`testing_framework`)
Auto-generates unit tests from code analysis.
- **Features**: AST parsing, pytest generation, coverage reporting.
- **Use Case**: Increasing test coverage, legacy code testing.

### 7. API Client Generator (`api_client`)
Generates Python clients for REST APIs.
- **Features**: OpenAPI/Swagger support, async/sync clients.
- **Use Case**: SDK generation, API integration.

### 8. CLI App Generator (`cli_app`)
Scaffolds production-ready CLI applications.
- **Features**: Argparse setup, command structure, help generation.
- **Use Case**: Developer tools, automation scripts.

### 9. Documentation Generator (`doc_generator`)
Auto-generates documentation from code.
- **Features**: Docstring parsing, markdown generation, type hint support.
- **Use Case**: API documentation, library reference.

## Example: Creating a RAG Agent

```bash
# Create the project
vanaras init rag_agent --output my_rag_bot

# Navigate to directory
cd my_rag_bot

# Install dependencies
pip install -r requirements.txt

# Run the agent
python rag.py
```
