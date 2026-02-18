# Calculator

<!-- codemixture
type: module
file: calculator.py
language: python
-->

A simple calculator that demonstrates the codemixture macro system. We define
operations as named sections, then assemble them into the final program.

## Operations

Each arithmetic operation is a named section. We define them here, explain
each one, then include them all in the main dispatch.

### Addition

```python
# @begin(op_add)
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b
# @end(op_add)
```

### Subtraction

```python
# @begin(op_sub)
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b
# @end(op_sub)
```

### Multiplication

```python
# @begin(op_mul)
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b
# @end(op_mul)
```

### Division

Division needs special handling for division by zero.

```python
# @begin(op_div)
def divide(a: float, b: float) -> float:
    """Divide a by b. Raises ValueError on division by zero."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
# @end(op_div)
```

## Dispatch

The dispatch table maps operator strings to functions. We define it using
`@include` to pull in all operations first, then build the table.

```python
# @include(op_add)

# @include(op_sub)

# @include(op_mul)

# @include(op_div)


OPERATIONS = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
}
```

## Main

The entry point parses command-line arguments and dispatches.

```python
import sys


def main():
    if len(sys.argv) != 4:
        print("Usage: calculator.py <number> <op> <number>")
        print("  ops: + - * /")
        sys.exit(1)

    a = float(sys.argv[1])
    op = sys.argv[2]
    b = float(sys.argv[3])

    if op not in OPERATIONS:
        print(f"Unknown operator: {op}")
        sys.exit(1)

    result = OPERATIONS[op](a, b)
    print(f"{a} {op} {b} = {result}")


if __name__ == "__main__":
    main()
```
