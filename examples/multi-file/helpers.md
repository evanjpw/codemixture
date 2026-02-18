# Helper Functions

<!-- codemixture
type: module
file: helpers.py
language: python
-->

Shared helper functions used across the multi-file project.

## Greeting

A simple greeting function with customizable template.

```python
# @begin(greet_function)
def greet(name: str, greeting: str = "Hello") -> str:
    """Create a greeting string."""
    return f"{greeting}, {name}!"
# @end(greet_function)
```

## Exports

```python
# @include(greet_function)
```
