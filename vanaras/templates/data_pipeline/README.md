# Data Pipeline Orchestrator Template

ETL pipeline orchestration with DAG-based task dependencies using Vanaras.

## Features

- **JSON Pipeline**: Extract, transform, load JSON data
- **CSV Pipeline**: ETL for CSV files
- **Multi-Agent Crew**: Parallel ETL with Validator → Extractors → Transformer → Loader → Auditor
- **DAG Orchestration**: Automatic dependency resolution
- **Metrics Tracking**: Built-in performance monitoring

## Quick Start

### JSON Pipeline

```bash
python pipeline.py json input.json output.json
```

Output:
```
🚀 Starting pipeline: json_etl
📥 Extracting data...
  ✅ Extracted 100 records
🔄 Transforming data...
  ✅ Transformed to 100 records
📤 Loading data...
  ✅ Loaded to output.json

✨ Pipeline complete!
```

### CSV Pipeline

```bash
python pipeline.py csv input.csv output.csv
```

### Multi-Agent ETL

```bash
python pipeline.py crew file1.json file2.json file3.json output.json
```

This creates a crew with:
- **Validator**: Validates source files
- **Extractors** (2): Parallel extraction
- **Transformer**: Merges and transforms data
- **Loader**: Persists to destination
- **Auditor**: Validates output

## How It Works

```python
from vanaras.core.crew import Crew, Process

class DataPipeline:
    def extract(self, source):
        # Load data
        pass
    
    def transform(self, data):
        # Clean, enrich, validate
        pass
    
    def load(self, data, destination):
        # Persist data
        pass
    
    def run(self, source, destination):
        data = self.extract(source)
        transformed = self.transform(data)
        self.load(transformed, destination)
```

## Customization

### Add Custom Transformations

```python
class CustomPipeline(DataPipeline):
    def transform(self, data):
        records = data['records']
        
        # Filter
        filtered = [r for r in records if r['status'] == 'active']
        
        # Enrich
        for record in filtered:
            record['processed_at'] = datetime.now().isoformat()
        
        return {'records': filtered}
```

### Add Validation Rules

```python
def validate_record(record):
    required_fields = ['id', 'name', 'email']
    return all(field in record for field in required_fields)
```

### Schedule Pipelines

```python
import schedule

schedule.every().hour.do(lambda: pipeline.run('input.json', 'output.json'))
```

## DAG Patterns

### Sequential
```
Validate → Extract → Transform → Load → Audit
```

### Parallel Extraction
```
        ┌→ Extract 1 ─┐
Validate┼→ Extract 2 ─┼→ Transform → Load → Audit
        └→ Extract 3 ─┘
```

### Fan-out + Fan-in
```
        ┌→ Process A ─┐
Extract ┼→ Process B ─┼→ Merge → Load
        └→ Process C ─┘
```

## Best Practices

1. **Idempotency**: Ensure pipelines can be re-run safely
2. **Error Handling**: Catch and log errors at each stage
3. **Data Validation**: Validate before and after transformations
4. **Incremental Processing**: Process only new/changed data
5. **Monitoring**: Track metrics and set up alerts

## Learn More

- [DAG Executor](../../../vanaras/core/dag_executor.py)
- [Metrics Collector](../../../vanaras/core/metrics.py)
- [Multi-Agent Crews](../../../vanaras/core/crew.py)
