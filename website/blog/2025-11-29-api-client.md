---
slug: generating-python-sdks-for-internal-apis
title: Generating Python SDKs for Internal APIs
authors: [vanaras-team]
tags: [api, sdk, templates]
---

Internal APIs often lack good client libraries, forcing developers to write raw `requests` calls. Let's fix that by generating a full Python SDK automatically.

<!--truncate-->

## The Problem

Your team built a new Inventory API. It has 50 endpoints. Writing a Python client wrapper for each endpoint is boring and repetitive.

## The Solution: API Client Generator

The `api_client` template takes an OpenAPI spec (Swagger) or raw code and builds a clean SDK.

### Step 1: Initialize

```bash
vanaras init api_client --output inventory_sdk
```

### Step 2: Input Spec

Provide the `openapi.json` or the URL of your API.

### Step 3: Generate

The agent generates a package with:
- `Client` class with async support.
- Typed methods for each endpoint (e.g., `get_item(id: str)`).
- Error handling and retries.

### Usage

Now your team can use the API like this:

```python
from inventory_sdk import InventoryClient

client = InventoryClient(base_url="https://api.internal.co")
item = await client.get_item("sku-123")
```

Developer experience upgraded instantly!
