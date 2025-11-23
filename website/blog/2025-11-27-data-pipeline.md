---
slug: automating-daily-sales-reports-etl-pipeline
title: Automating Daily Sales Reports with an ETL Pipeline
authors: [vanaras-team]
tags: [etl, data-pipeline, templates]
---

Data is useless if it's not processed. Let's build an automated ETL (Extract, Transform, Load) pipeline to generate daily sales reports using Vanaras.

<!--truncate-->

## The Scenario

Your e-commerce store dumps raw JSON logs into a folder every night. You need to:
1.  **Extract** the JSON data.
2.  **Transform** it (calculate totals, filter refunds).
3.  **Load** it into a clean CSV report for the CEO.

## The Solution: Data Pipeline Template

The `data_pipeline` template provides a structured way to handle data flows.

### Step 1: Initialize

```bash
vanaras init data_pipeline --output sales_etl
```

### Step 2: Define Transformations

The template allows you to define transformation logic in natural language or Python.

**Task**: "Filter out orders with status 'refunded' and calculate total revenue per region."

The agent writes the Pandas code to execute this logic.

### Step 3: Execution

Run the pipeline:

```bash
python pipeline.py --input raw_logs/ --output reports/
```

### Real-World Benefit

By automating this, you eliminate manual spreadsheet errors and ensure the management team has fresh data on their desk every morning at 8 AM.
