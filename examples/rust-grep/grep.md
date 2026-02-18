# minigrep

<!-- codemixture
type: module
file: src/main.rs
language: rust
-->

A minimal `grep` clone written in Rust, demonstrating codemixture with a compiled
language. This program searches files for a pattern and prints matching lines
with line numbers — enough to be useful, small enough to read in one sitting.

The code uses `//` comment directives, which are syntactically valid Rust.

## Data Model

Every match carries context: which file, which line number, what the line said.

```rust
// @begin(match_struct)
#[derive(Debug)]
struct Match {
    file: String,
    line_number: usize,
    line: String,
}
// @end(match_struct)
```

## Search Logic

The core search function takes a pattern and the lines of a file, returning
all matches. We keep it simple — substring matching, no regex.

```rust
// @begin(search_fn)
fn search(pattern: &str, filename: &str, contents: &str) -> Vec<Match> {
    contents
        .lines()
        .enumerate()
        .filter(|(_, line)| line.contains(pattern))
        .map(|(i, line)| Match {
            file: filename.to_string(),
            line_number: i + 1,
            line: line.to_string(),
        })
        .collect()
}
// @end(search_fn)
```

## Output Formatting

Matches are printed in the familiar `file:line: content` format that works
with editor jump-to-line features.

```rust
// @begin(print_matches)
fn print_matches(matches: &[Match]) {
    for m in matches {
        println!("{}:{}: {}", m.file, m.line_number, m.line);
    }
}
// @end(print_matches)
```

## Entry Point

The `main` function ties everything together: parse args, read files, search,
print results. Exit code 0 if any matches found, 1 otherwise.

```rust
use std::env;
use std::fs;
use std::process;

// @include(match_struct)

// @include(search_fn)

// @include(print_matches)

fn main() {
    let args: Vec<String> = env::args().collect();

    if args.len() < 3 {
        eprintln!("Usage: minigrep <pattern> <file>...");
        process::exit(2);
    }

    let pattern = &args[1];
    let files = &args[2..];
    let mut found_any = false;

    for filename in files {
        let contents = match fs::read_to_string(filename) {
            Ok(c) => c,
            Err(e) => {
                eprintln!("minigrep: {}: {}", filename, e);
                continue;
            }
        };

        let matches = search(pattern, filename, &contents);
        if !matches.is_empty() {
            found_any = true;
            print_matches(&matches);
        }
    }

    process::exit(if found_any { 0 } else { 1 });
}
```
