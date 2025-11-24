---
sidebar_position: 2
---

# Competitive Intel# Building a Web Scraper

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

In this tutorial, we will build a competitive intelligence scraper that monitors competitor pricing. We'll use the `web_scraper` template.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py)
 and leverage the agent's ability to understand semantic structure, making our scraper resilient to layout changes.

## Prerequisites

- Vanaras Framework installed
- `beautifulsoup4` and `requests` installed

## Step 1: Initialize the Project

```bash
vanaras init web_scraper --output price_tracker
cd price_tracker
```

## Step 2: Configure the Target with AI

We have the template, but it needs to know *what* to scrape. Instead of editing the config file manually, let's just tell the agent what we want.

Run this command:

```bash
vanaras run "Modify scraper_config.py to scrape 'http://books.toscrape.com/catalogue/category/books/science_22/index.html'. I need the Title, Price, and Availability for each book. Save it as CSV."
```

**The Agent will:**
1. Open `scraper_config.py`.
2. Update the `url` variable.
3. Rewrite the `task_description` with your specific requirements.
4. Save the file.

You didn't have to write a single line of Python!

## Step 3: Run the Scraper

```bash
python scraper_config.py
```

## Step 4: Analyze the Results

Open `competitor_prices.csv`. You should see structured data:

```csv
Title,Price,Availability
The Origin of Species,10.00,In Stock
The selfish gene,12.50,In Stock
...
```

## Why use an Agent?

Traditional scrapers use CSS selectors like `#product-list > div:nth-child(2) > span.price`. If the website changes its layout (e.g., renames the class to `.product-cost`), the scraper breaks.

The Vanaras agent reads the HTML text. It looks for "Price" or currency symbols near the product title. It "understands" the page structure, making it much more robust to changes.

## Next Steps

- **Schedule it**: Use `cron` to run this script daily.
- **Alerting**: Add a step to email you if a competitor drops their price below a certain threshold.
