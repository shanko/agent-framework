---
slug: building-a-legal-document-assistant-with-rag
title: Building a Legal Document Assistant with RAG
authors: [vanaras-team]
tags: [rag, legal, templates]
---

Retrieval-Augmented Generation (RAG) is one of the most powerful applications of LLMs. Today, we'll build a Legal Document Assistant using the Vanaras RAG template.

<!--truncate-->

## The Problem

Lawyers and paralegals spend hours sifting through contracts to find specific clauses. We want an agent that can answer questions like "What is the termination clause in this contract?" by looking at the actual document.

## The Solution: Vanaras RAG Template

Vanaras includes a production-ready RAG template that uses FAISS for vector storage.

### Step 1: Create the Project

```bash
vanaras init rag_agent --output legal_assistant
cd legal_assistant
```

### Step 2: Ingest Documents

The template comes with a `ingest.py` script. Drop your PDF or text contracts into the `documents/` folder.

```bash
python ingest.py
```

This splits the documents into chunks, generates embeddings, and stores them in the local FAISS index.

### Step 3: Ask Questions

Now run the agent:

```bash
python main.py
```

**User**: "What are the payment terms?"
**Agent**: *Scans vector DB* -> *Retrieves relevant chunks* -> *Generates answer*
"According to Section 4.2, payment is due within 30 days of invoice receipt."

## Real-World Impact

This simple agent can reduce contract review time by 80%. By running locally with Vanaras, you also ensure that sensitive legal data never leaves your infrastructure (if using a local LLM).
