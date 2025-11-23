#!/usr/bin/env python3
"""
Data Pipeline Orchestrator
ETL pipeline orchestration with DAG-based task dependencies.
"""

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process
from vanaras.core.metrics import MetricsCollector
import json
import os
from typing import Dict, List, Any


class DataPipeline:
    """Base class for data pipelines."""
    
    def __init__(self, name: str):
        self.name = name
        self.metrics = MetricsCollector()
    
    def extract(self, source: str) -> Dict:
        """Extract data from source."""
        raise NotImplementedError
    
    def transform(self, data: Dict) -> Dict:
        """Transform data."""
        raise NotImplementedError
    
    def load(self, data: Dict, destination: str):
        """Load data to destination."""
        raise NotImplementedError
    
    def run(self, source: str, destination: str):
        """Run the full ETL pipeline."""
        print(f"🚀 Starting pipeline: {self.name}")
        
        # Extract
        print("📥 Extracting data...")
        data = self.extract(source)
        print(f"  ✅ Extracted {len(data.get('records', []))} records")
        
        # Transform
        print("🔄 Transforming data...")
        transformed = self.transform(data)
        print(f"  ✅ Transformed to {len(transformed.get('records', []))} records")
        
        # Load
        print("📤 Loading data...")
        self.load(transformed, destination)
        print(f"  ✅ Loaded to {destination}")
        
        print(f"\n✨ Pipeline complete!")
        return transformed


class JSONPipeline(DataPipeline):
    """Pipeline for JSON data."""
    
    def extract(self, source: str) -> Dict:
        """Extract from JSON file."""
        with open(source, 'r') as f:
            return json.load(f)
    
    def transform(self, data: Dict) -> Dict:
        """Transform JSON data."""
        # Example: Filter and enrich records
        records = data.get('records', [])
        transformed = []
        
        for record in records:
            # Add metadata
            record['_processed'] = True
            record['_pipeline'] = self.name
            transformed.append(record)
        
        return {'records': transformed, 'count': len(transformed)}
    
    def load(self, data: Dict, destination: str):
        """Load to JSON file."""
        with open(destination, 'w') as f:
            json.dump(data, f, indent=2)


class CSVPipeline(DataPipeline):
    """Pipeline for CSV data."""
    
    def extract(self, source: str) -> Dict:
        """Extract from CSV file."""
        import csv
        records = []
        
        with open(source, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(dict(row))
        
        return {'records': records}
    
    def transform(self, data: Dict) -> Dict:
        """Transform CSV data."""
        records = data.get('records', [])
        transformed = []
        
        for record in records:
            # Example: Clean and validate
            cleaned = {k.strip(): v.strip() for k, v in record.items()}
            transformed.append(cleaned)
        
        return {'records': transformed, 'count': len(transformed)}
    
    def load(self, data: Dict, destination: str):
        """Load to CSV file."""
        import csv
        records = data.get('records', [])
        
        if not records:
            return
        
        with open(destination, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)


def create_etl_crew(sources: List[str], destination: str):
    """
    Create a multi-agent ETL crew.
    
    Workflow:
    1. Validator: Validate source files
    2. Extractors: Parallel extraction from multiple sources
    3. Transformer: Transform and merge data
    4. Loader: Load to destination
    5. Auditor: Validate output and generate report
    """
    # Agents
    validator = Agent(
        role="Data Validator",
        goal="Validate source data files",
        backstory="You ensure data quality and integrity.",
        tools=["read_file"]
    )
    
    extractor_1 = Agent(
        role="Data Extractor 1",
        goal="Extract data from assigned sources",
        backstory="You efficiently extract data from various formats.",
        tools=["read_file"]
    )
    
    extractor_2 = Agent(
        role="Data Extractor 2",
        goal="Extract data from assigned sources",
        backstory="You efficiently extract data from various formats.",
        tools=["read_file"]
    )
    
    transformer = Agent(
        role="Data Transformer",
        goal="Transform and merge extracted data",
        backstory="You clean, enrich, and standardize data.",
        tools=[]
    )
    
    loader = Agent(
        role="Data Loader",
        goal="Load transformed data to destination",
        backstory="You reliably persist data to storage.",
        tools=["write_file"]
    )
    
    auditor = Agent(
        role="Data Auditor",
        goal="Validate output and generate audit report",
        backstory="You ensure data quality and compliance.",
        tools=["read_file", "write_file"]
    )
    
    # Tasks
    validate_task = Task(
        description=f"Validate {len(sources)} source files",
        agent=validator,
        expected_output="Validation report"
    )
    
    # Parallel extraction
    extract_tasks = []
    for i, source in enumerate(sources):
        agent = extractor_1 if i % 2 == 0 else extractor_2
        task = Task(
            description=f"Extract data from {source}",
            agent=agent,
            expected_output="Extracted data",
            dependencies=[validate_task]
        )
        extract_tasks.append(task)
    
    transform_task = Task(
        description="Transform and merge all extracted data",
        agent=transformer,
        expected_output="Transformed data",
        dependencies=extract_tasks
    )
    
    load_task = Task(
        description=f"Load data to {destination}",
        agent=loader,
        expected_output="Load confirmation",
        dependencies=[transform_task]
    )
    
    audit_task = Task(
        description="Audit output and generate report",
        agent=auditor,
        expected_output="Audit report",
        dependencies=[load_task]
    )
    
    # Create crew
    all_tasks = [validate_task] + extract_tasks + [transform_task, load_task, audit_task]
    crew = Crew(
        agents=[validator, extractor_1, extractor_2, transformer, loader, auditor],
        tasks=all_tasks,
        process=Process.DAG,
        verbose=True
    )
    
    return crew


def main():
    """
    Main entry point for data pipeline.
    """
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python pipeline.py json <source> <dest>    # JSON pipeline")
        print("  python pipeline.py csv <source> <dest>     # CSV pipeline")
        print("  python pipeline.py crew <src1> <src2> ...  # Multi-agent ETL")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "json":
        if len(sys.argv) < 4:
            print("❌ Please provide source and destination")
            print("   Example: python pipeline.py json input.json output.json")
            sys.exit(1)
        
        source = sys.argv[2]
        dest = sys.argv[3]
        
        pipeline = JSONPipeline("json_etl")
        pipeline.run(source, dest)
    
    elif command == "csv":
        if len(sys.argv) < 4:
            print("❌ Please provide source and destination")
            print("   Example: python pipeline.py csv input.csv output.csv")
            sys.exit(1)
        
        source = sys.argv[2]
        dest = sys.argv[3]
        
        pipeline = CSVPipeline("csv_etl")
        pipeline.run(source, dest)
    
    elif command == "crew":
        if len(sys.argv) < 3:
            print("❌ Please provide source files")
            print("   Example: python pipeline.py crew file1.json file2.json")
            sys.exit(1)
        
        sources = sys.argv[2:-1]
        destination = sys.argv[-1]
        
        print(f"🚀 Starting multi-agent ETL crew")
        print(f"   Sources: {len(sources)} files")
        print(f"   Destination: {destination}\n")
        
        crew = create_etl_crew(sources, destination)
        result = crew.kickoff()
        print(f"\n✨ ETL complete!")
    
    else:
        print(f"❌ Unknown command: {command}")
        print("   Use 'json', 'csv', or 'crew'")
        sys.exit(1)


if __name__ == "__main__":
    main()
