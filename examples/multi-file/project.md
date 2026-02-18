# Multi-File Project

<!-- codemixture
type: project
file: main.py
language: python
depends: [helpers]
-->

This example demonstrates cross-document references. The main module imports
a helper function defined in `helpers.md`.

## Main Program

```python
from helpers import greet


def main():
    names = ["Alice", "Bob", "Charlie"]
    for name in names:
        print(greet(name))


if __name__ == "__main__":
    main()
```
