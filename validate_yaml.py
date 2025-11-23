import yaml
import sys

try:
    with open('website/blog/authors.yml', 'r') as f:
        data = yaml.safe_load(f)
    print("YAML is valid.")
    print(data.keys())
except Exception as e:
    print(f"YAML Error: {e}")
    sys.exit(1)
