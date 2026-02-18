# Append Test

<!-- codemixture
type: module
file: append.py
language: python
-->

Tests the @append directive for building sections incrementally.

```python
# @begin(imports)
import os
# @end(imports)
```

Later we need more imports:

```python
# @append(imports)
import sys
import json
# @end(imports)
```

```python
# @include(imports)
```
