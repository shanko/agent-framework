# API Client Generator Template

Generate type-safe API clients from OpenAPI/Swagger specifications using Vanaras.

## Features

- **OpenAPI Support**: Parse OpenAPI 3.0 and Swagger 2.0 specs
- **Type-Safe Clients**: Generate Python clients with type hints
- **Auto-Documentation**: Extract descriptions from spec
- **Multi-Agent Crew**: Spec Analyzer → Client Generator → Test Generator → Documenter

## Quick Start

### Install Dependencies

```bash
pip install requests
```

### Generate Client

```bash
python api_generator.py generate https://petstore.swagger.io/v2/swagger.json
```

Output:
```
🔧 Generating API client for Swagger Petstore v1.0.0
✅ Generated: api_client.py
```

### Use Generated Client

```python
from api_client import SwaggerPetstoreClient

client = SwaggerPetstoreClient(
    base_url="https://petstore.swagger.io/v2",
    api_key="your-api-key"
)

# Call API methods
pets = client.get_pets(status="available")
pet = client.get_pet_by_id(pet_id="123")
```

### Multi-Agent Generation

```bash
python api_generator.py crew https://petstore.swagger.io/v2/swagger.json
```

This creates a crew with:
- **Spec Analyzer**: Analyzes OpenAPI spec
- **Client Generator**: Generates client code
- **Test Generator**: Creates test cases
- **Documenter**: Writes usage docs

## Generated Client Structure

```python
class SwaggerPetstoreClient:
    """Client for Swagger Petstore API."""
    
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url
        self.session = requests.Session()
        if api_key:
            self.session.headers['Authorization'] = f'Bearer {api_key}'
    
    def get_pets(self, status: Optional[str] = None):
        """
        List all pets
        
        Args:
            status: Filter by status
        
        Returns:
            List of pets
        """
        url = f"{self.base_url}/pets"
        params = {}
        if status is not None:
            params["status"] = status
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()
```

## Customization

### Add Authentication

```python
# Bearer token
client = APIClient(api_key="your-token")

# Basic auth
client.session.auth = ('username', 'password')

# Custom headers
client.session.headers['X-Custom-Header'] = 'value'
```

### Add Retry Logic

```python
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504]
)
adapter = HTTPAdapter(max_retries=retry_strategy)
client.session.mount("https://", adapter)
```

### Add Response Validation

```python
def get_pets(self, status: Optional[str] = None):
    response = self.session.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    
    # Validate response
    assert isinstance(data, list), "Expected list of pets"
    return data
```

## Best Practices

1. **Error Handling**: Catch and handle API errors gracefully
2. **Rate Limiting**: Respect API rate limits
3. **Timeouts**: Set reasonable request timeouts
4. **Logging**: Log requests for debugging
5. **Testing**: Write tests for each endpoint

## Learn More

- [OpenAPI Specification](https://swagger.io/specification/)
- [requests Documentation](https://docs.python-requests.org/)
- [Multi-Agent Crews](../../../vanaras/core/crew.py)
