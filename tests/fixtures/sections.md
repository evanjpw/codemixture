# Sections Document

<!-- codemixture
type: module
file: sections.py
language: python
-->

A document that uses named sections and includes.

```python
# @begin(imports)
import os
import sys
# @end(imports)
```

```python
# @begin(main)
def main():
    print("hello")
    return 0
# @end(main)
```

The assembled program:

```python
# @include(imports)

# @include(main)

if __name__ == "__main__":
    sys.exit(main())
```
