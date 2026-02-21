# Retro Robots — Text Renderer

<!-- codemixture
type: module
file: src/retro_robots/text_renderer.py
language: python
-->

A non-curses renderer that produces plain text output. This is the first
alternative renderer for the game, proving that the `Renderer` and
`InputHandler` protocol abstractions work with a real second implementation
(not just test doubles).

Three use cases: (1) automated testing of visual output — the test doubles
in `retro_robots_tests.md` verify *behavior* (method calls, state changes)
but can't verify that the board *looks right*; (2) non-interactive replay —
run a scripted game and see the output; (3) headless environments (CI, SSH
without terminal capabilities) where curses isn't available.

This document is a pure renderer implementation. It imports the game engine
at the Python level (`from retro_robots.game import ...`) and has no
cross-document codemixture references. The entry point lives in
`retro_robots.md`'s `main()`, which selects the renderer via `--renderer`.

## String Renderer

Implements the `Renderer` protocol. Renders each frame as a multi-line string
using the same visual format as the curses renderer — `+` corners, `-`/`|`
borders, `@` player, `+` robots, `*` junk, with a status line below.

The constructor takes a `print_frames` parameter. When `True` (interactive
use), each frame is printed to stdout as it's rendered. When `False` (testing),
frames accumulate silently in a list for later inspection.

`show_game_over` renders the game-over screen as text. In print mode, it
waits for the user to press Enter before returning.

```python
"""Text renderer for Retro Robots — no curses required."""

from __future__ import annotations

import sys

from retro_robots.game import GameState


class StringRenderer:
    """Render the game board as plain text."""

    def __init__(self, print_frames: bool = True) -> None:
        self.print_frames = print_frames
        self.frames: list[str] = []

    def _render_frame(self, state: GameState) -> str:
        """Build the board as a string."""
        lines: list[str] = []

        # Top border
        lines.append("+" + "-" * state.width + "+")

        # Interior rows
        for y in range(state.height):
            row = ["|"]
            for x in range(state.width):
                pos = (x, y)
                if pos == state.player:
                    row.append("@")
                elif pos in state.junk:
                    row.append("*")
                elif pos in state.robots:
                    row.append("+")
                else:
                    row.append(" ")
            row.append("|")
            lines.append("".join(row))

        # Bottom border
        lines.append("+" + "-" * state.width + "+")

        # Status line
        lines.append(
            f" Score: {state.score}  Level: {state.level}"
            f"  Robots: {len(state.robots)}"
        )
        lines.append(
            " Move: hjklyubn / wasd+qezc"
            "  Wait: .  Quit: x"
        )

        return "\n".join(lines)

    def draw_board(self, state: GameState) -> None:
        frame = self._render_frame(state)
        self.frames.append(frame)
        if self.print_frames:
            print(frame)
            print()

    def show_game_over(self, state: GameState) -> None:
        frame = self._render_frame(state)
        frame += "\n\n GAME OVER!"
        frame += f"\n Final score: {state.score}"
        self.frames.append(frame)
        if self.print_frames:
            print(frame)
            input(" Press Enter to quit.")
```

## Line Input

Implements the `InputHandler` protocol. Reads one line from stdin, strips
whitespace, and returns the first character. This is the simplest possible
interactive input — no terminal mode manipulation, works over SSH, pipes, or
in any environment.

Handles EOF (end of piped input) by returning `"x"` (quit). Returns `None`
for empty lines, letting the game loop ask again.

The prompt `> ` is only shown when stdin is a terminal (not when input is
piped from a file or script).

```python


class LineInput:
    """Read player commands from stdin, one line at a time."""

    def get_command(self) -> str | None:
        try:
            prompt = "> " if sys.stdin.isatty() else ""
            line = input(prompt).strip()
        except EOFError:
            return "x"
        if not line:
            return None
        return line[0]
```
