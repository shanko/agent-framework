---
sidebar_position: 4
---

# Building a RAG Agent

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

Retrieval-Augmented Generation (RAG) allows agents to answer questions based on your specific documents. In this tutorial, we'll build a Legal Document Assistant entirely using the Vanaras CLI Agent.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py)


## Prerequisites

## Prerequisites

- Vanaras Framework installed
- **Local LLM** (Ollama running `llama3.1`) OR an OpenAI API Key


## Step 1: Initialize the Project

```bash
vanaras init rag_agent --output legal_assistant
cd legal_assistant
```

## Step 2: Ingest Documents with AI

We need a script to ingest our legal documents (PDFs, text files) into the vector database. The template provides a basic `ingest.py`, but let's customize it.

```bash
vanaras run "Update ingest.py to:
1. Look for documents in the 'contracts/' directory (create it if missing).
2. Support .txt and .pdf files.
3. Use a chunk size of 1000 characters.
4. Print a summary of how many documents were processed."
```

The agent will modify the ingestion script to match your specific needs.

## Step 3: Create Dummy Contracts

We need some data to test. Let's ask the agent to generate some fake contracts.

```bash
vanaras run "Create a folder 'contracts' and inside it create 'employment_agreement.txt'.
The file should contain a standard employment contract with:
- A non-compete clause of 2 years.
- A salary of $150,000.
- 20 days of PTO."
```

Now run the ingestion:

```bash
python ingest.py
```

## Step 4: Query the Agent

Now we can run the RAG agent and ask questions about our contracts.

```bash
python main.py
```

**User**: "How many days of PTO do I get?"
**Agent**: "According to the employment agreement, you are entitled to 20 days of PTO."

**User**: "Is there a non-compete?"
**Agent**: "Yes, there is a 2-year non-compete clause."

## Conclusion

You built a custom RAG pipeline without writing any vector database code manually!
