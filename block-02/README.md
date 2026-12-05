# Router Module

## Description

This module provides a `route(task, providers)` function that selects the best provider for a given task based on specified criteria.

## Function Signature

```python
def route(task, providers) -> str | None
```

## Parameters

### Task (dict)
- `private` (bool): If True, excludes local providers
- `vision` (bool): If True, requires provider to have vision capability
- `max_cost` (int/float/None): Maximum allowed cost
- `min_quality` (int/float/None): Minimum required quality

### Providers (list of dict)
Each provider dict contains:
- `name` (str): Provider name
- `local` (bool): Whether provider is local
- `vision` (bool): Whether provider supports vision
- `enabled` (bool): Whether provider is enabled
- `cost` (int/float): Cost per request
- `quality` (int/float): Quality score
- `free_left` (int): Free requests remaining (for non-local providers)

## Selection Logic

1. **Filtering (exclusions):**
   - Disabled providers (`enabled=False`)
   - Local providers when task is private
   - Non-vision providers when task requires vision
   - Providers with cost > max_cost
   - Providers with quality < min_quality
   - Non-local providers with free_left <= 0

2. **Ranking (tie-breakers in order):**
   - Lowest cost
   - Highest quality
   - Alphabetical by name (ascending)

## Returns

- Provider `name` (str) of the best match
- `None` if no eligible providers

## Usage

```python
from router import route

task = {
    'private': True,
    'vision': False,
    'max_cost': 50,
    'min_quality': 70
}

providers = [
    {'name': 'local-llm', 'local': True, 'vision': False, 'enabled': True, 'cost': 0, 'quality': 80, 'free_left': 100},
    {'name': 'cloud-api', 'local': False, 'vision': True, 'enabled': True, 'cost': 30, 'quality': 90, 'free_left': 10},
]

best = route(task, providers)  # Returns 'cloud-api'
```

## Testing

Run tests with pytest:

```bash
python -m pytest test_router.py -v
```