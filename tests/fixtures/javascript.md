# JavaScript Example

<!-- codemixture
type: module
file: output.js
language: javascript
-->

Tests that JavaScript comment syntax is handled correctly.

```javascript
// @begin(greet)
function greet(name) {
    return `Hello, ${name}!`;
}
// @end(greet)
```

```javascript
// @include(greet)

console.log(greet("world"));
```
