---
sidebar_position: 8
---

# Generating API Clients

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

Need a Python SDK for an internal API? Don't write it by hand. Use the `api_client` template.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py)


## Step 1: Initialize

```bash
vanaras init api_client --output weather_sdk
cd weather_sdk
```

## Step 2: Define the API

We'll use a mock OpenAPI spec.

```bash
vanaras run "Create a file 'openapi.json' representing a simple Weather API with:
1. GET /weather/{city} -> returns temp and humidity.
2. GET /forecast/{city} -> returns 5-day forecast."
```

## Step 3: Generate the SDK

```bash
vanaras run "Update generate_client.py to:
1. Read 'openapi.json'.
2. Generate a Python package 'weather_client'.
3. Include a 'WeatherClient' class with methods for 'get_weather' and 'get_forecast'.
4. Use 'httpx' for async requests."
```

## Step 4: Build the Client

```bash
python generate_client.py
```

## Step 5: Use the Client

Now you can use the generated client in your code:

```python
from weather_client import WeatherClient
client = WeatherClient(base_url="https://api.weather.com")
# await client.get_weather("London")
```
