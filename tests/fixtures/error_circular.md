# Circular Include

<!-- codemixture
type: module
file: bad.py
language: python
-->

This document has circular includes.

```python
# @begin(a)
# @include(b)
# @end(a)
```

```python
# @begin(b)
# @include(a)
# @end(b)
```

```python
# @include(a)
```
