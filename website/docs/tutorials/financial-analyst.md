---
sidebar_position: 1
---

# Building a Financial Analyst Agent

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

In this tutorial, we will build a financial analyst agent that can fetch stock data, calculate key metrics, and generate a summary report. We'll use the `data_pipeline` template as a starting point.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py)


## Prerequisites

- Vanaras Framework installed
- Basic Python knowledge

## Step 1: Initialize the Project

Use the `data_pipeline` template to scaffold our project structure.

```bash
vanaras init data_pipeline --output financial_analyst
cd financial_analyst
```

## Step 2: Generate Mock Data with AI

We need some stock data to analyze. Instead of writing a script manually, let's ask the agent to generate one for us.

Run the following command:

```bash
vanaras run "Create a python script named data_source.py that:
1. Simulates fetching stock data for AAPL, GOOGL, and MSFT for the last 30 days.
2. Generates random prices starting at $100 with realistic daily volatility.
3. Saves the data to a file named 'raw_data.json'."
```

**The Agent will:**
1. Understand you want a Python script.
2. Write the simulation logic using `random` and `datetime`.
3. Create the `data_source.py` file for you.

Now, run the script to generate the JSON file:

```bash
python data_source.py
```

## Step 3: Build the Pipeline with AI

Instead of writing the code manually, we'll use the **Vanaras CLI Agent** to do the heavy lifting.

The `vanaras init` command created a skeleton `pipeline.py`. Now, let's ask the agent to implement the financial logic for us.

Run the following command:

```bash
vanaras run "Update pipeline.py to:
1. Read 'raw_data.json'
2. Calculate the 7-day Moving Average for each stock
3. Find the stock with the highest volatility
4. Save a summary report to 'report.md'"
```

**What happens next?**
1. The CLI Agent reads your request.
2. It analyzes the existing `pipeline.py`.
3. It writes the Pandas code to perform the calculations.
4. It updates the file automatically.

You should see output like:
> 🤖 **Agent**: I've updated `pipeline.py` with the requested logic.

## Step 4: Run the Pipeline

Now that the agent has written the code, simply run it:

```bash
python pipeline.py json raw_data.json report.md
```



## Step 5: View the Report

Check `report.md`. It should contain insights like:

> **Volatility Report**
> The stock with the highest volatility was **GOOGL** with a std dev of 0.04.
>
> **Trend Analysis**
> AAPL is currently trading above its 7-day moving average, indicating a bullish trend.

## Conclusion

You've successfully built an agent that can take raw data requirements and turn them into executable analysis code. This pattern is powerful for automating ad-hoc data requests.
