# Indentation Test

<!-- codemixture
type: module
file: indentation.py
language: python
-->

Tests that include indentation is preserved correctly.

```python
# @begin(body)
print("inside")
if True:
    print("nested")
# @end(body)
```

```python
def outer():
    # @include(body)
```
