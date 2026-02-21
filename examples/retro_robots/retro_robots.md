# Retro Robots

<!-- codemixture
type: project
name: retro-robots
version: 0.1.0
file: src/retro_robots/game.py
language: python
-->

A terminal game from the early 1980s. You (`@`) are pursued by robots (`+`)
that are trying to kill you. They're not very bright — they always move directly
toward you. When two robots collide, or a robot walks into a junk pile (`*`),
they're destroyed. Your only goal: maneuver so the robots destroy each other.

This implementation separates the game engine from its presentation. The engine
is pure logic — no I/O, no rendering, no input. Rendering and input are defined
as protocols that the game loop depends on abstractly. The curses implementation
is one concrete plug-in; a graphical renderer, a web frontend, or an AI player
could replace it without touching the engine or the game loop.

## Design Notes

**Origin.** This game is based on the classic `robots` / `chase` terminal game
from the late 1970s–early 1980s. The original appeared on BSD Unix. The player
maneuvers on a grid; robots pursue by always moving one step closer on each
axis. The only weapon is positioning — lure robots into each other or into the
wreckage (junk) of previous collisions.

**Design constraints** (from the human collaborator):
1. Start simple, iterate. Each iteration should produce working software.
2. The game engine, rendering, and input handling should be separate concerns
   that can be swapped independently — to enable staged modernization (e.g.,
   terminal → graphical → web).

**Key decisions and rationale:**
- **Python** was chosen for audience reach, not personal preference. The human
  initially considered Rust but this project serves as a codemixture example
  aimed at the broadest audience.
- **`Protocol`** (structural typing) rather than ABC for the renderer and input
  abstractions. More Pythonic, doesn't force inheritance on implementations.
  Tradeoff: less discoverable for beginners than ABC.
- **Renderer and input merged into one "Curses Implementation" section** because
  both depend on the same `stdscr` window and will likely be swapped together.
  Tradeoff: this makes it harder to mix, e.g., curses rendering with network
  input. Acceptable for now; can be separated if a use case demands it.
- **Vi-style keybindings (hjklyubn)** match the original game's conventions.
  **Arrow keys** and **WASD with qezc diagonals** were added in iteration 3.
  Quit moved from `q` to `x` to free `q` for WASD up-left.
- **Numpad** was considered but deferred — it could interfere with the planned
  count-prefix feature (e.g., `3h` = move left 3 times).

**Implemented in iteration 4:**
- **Text renderer** (`retro_robots_text_renderer.md` → `text_renderer.py`).
  First document split. `StringRenderer` renders to strings (useful for
  testing and headless environments), `LineInput` reads from stdin. Selected
  via `--renderer text`. Uses Python imports from the engine, not
  cross-document `@include` — the renderer is a consumer of the engine's
  public API. Proved the protocol abstraction works with a real second
  implementation.

**Deferred features** (planned for future iterations):
- Teleport (jump to a random safe position — risky but powerful). Design
  tradeoff: how much risk? Can you teleport onto junk or into a robot?
- Wait-til-done (robots keep moving until all collisions resolve; bonus
  scoring). This changes the game loop structure — good stress test for
  evolving the document when control flow changes.
- Run-far (Shift+direction: move until blocked or in danger)
- Count prefixes (e.g., `3h` = move left 3 times). Conflicts with numpad.
- Pygame renderer. Now that the text renderer established the document-split
  pattern, pygame would exercise it again with a heavier dependency. When a
  third renderer arrives, refactor `main()` to use a renderer registry
  (`dict[str, ...]`) instead of `if`/`elif`.
- Other renderers (web, AI player). Each gets its own codemixture document.

**Build note:** This project is tangled from the parent codemixture project:
`uv run cm tangle examples/retro_robots/retro_robots.md`. You cannot tangle
from within `examples/retro_robots/` because that sub-project doesn't have `cm`
installed.

## Game State

The game state is pure data — no I/O, no rendering. Everything the game needs
to know lives here: where the player is, where the robots are, where the junk
is, the score, and the current level.

Positions are (x, y) tuples. The board origin (0, 0) is the top-left interior
cell. The border is not part of the coordinate space — it's a rendering concern.

```python
"""Retro Robots — a classic terminal chase game."""

from __future__ import annotations

import argparse
import curses
import random
from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class GameState:
    """All game state, no behavior."""

    width: int = 58
    height: int = 22
    player: tuple[int, int] = (0, 0)
    robots: list[tuple[int, int]] = field(default_factory=list)
    junk: set[tuple[int, int]] = field(default_factory=set)
    score: int = 0
    level: int = 1
    alive: bool = True
    waiting: bool = False
```

## Level Setup

Each level places the player at the center and scatters robots randomly. The
number of robots increases with level — the original game used `level * 10`,
which gets brutal fast. We'll start gentler.

No robot can start on the player's position, and no two robots can start on the
same cell.

```python


def init_level(state: GameState) -> None:
    """Set up a new level: place player and robots."""
    state.player = (state.width // 2, state.height // 2)
    state.robots = []
    state.junk = set()
    state.alive = True
    state.waiting = False

    num_robots = state.level * 5 + 5
    occupied = {state.player}

    for _ in range(num_robots):
        for _ in range(1000):  # avoid infinite loop on tiny boards
            pos = (random.randint(0, state.width - 1),
                   random.randint(0, state.height - 1))
            if pos not in occupied:
                state.robots.append(pos)
                occupied.add(pos)
                break
```

## Movement

The player moves in one of eight directions, or stays put. Movement directions
are represented as (dx, dy) offsets. The player cannot move outside the board
or into a junk pile.

Three input schemes are supported, all mapping to the same eight directions:

- **Vi-style** (`hjklyubn`): the original convention from 1980s BSD.
- **WASD** (`wasd` cardinal, `qezc` diagonal): familiar to modern gamers. The
  diagonals are positional on a QWERTY keyboard — `q` is up-left of `w`, `e`
  is up-right, `z` is down-left of `s`, `c` is down-right.
- **Arrow keys**: four cardinal directions only (no standard diagonal arrows).

All three schemes coexist — use whichever feels natural. The quit key is `x`
(not `q`, which is used for WASD up-left). Space or `.` waits in place.

```python

# Direction offsets: (dx, dy)
DIRECTIONS: dict[str, tuple[int, int]] = {
    # vi-style
    "h": (-1, 0),   # left
    "l": (1, 0),    # right
    "k": (0, -1),   # up
    "j": (0, 1),    # down
    "y": (-1, -1),  # up-left
    "u": (1, -1),   # up-right
    "b": (-1, 1),   # down-left
    "n": (1, 1),    # down-right
    # WASD
    "a": (-1, 0),   # left
    "d": (1, 0),    # right
    "w": (0, -1),   # up
    "s": (0, 1),    # down
    "q": (-1, -1),  # up-left
    "e": (1, -1),   # up-right
    "z": (-1, 1),   # down-left
    "c": (1, 1),    # down-right
    # common
    ".": (0, 0),    # wait
}


def move_player(state: GameState, dx: int, dy: int) -> bool:
    """Move the player by (dx, dy). Returns True if the move was valid."""
    nx = state.player[0] + dx
    ny = state.player[1] + dy

    if nx < 0 or nx >= state.width or ny < 0 or ny >= state.height:
        return False
    if (nx, ny) in state.junk:
        return False

    state.player = (nx, ny)
    return True
```

## Robot AI

Each robot moves one step toward the player on each axis. This is the classic
algorithm: if the robot is left of the player, it moves right; if above, it
moves down; diagonally if both. Robots don't avoid junk or each other — that's
what makes them dumb, and it's the entire mechanic of the game.

```python


def move_robots(state: GameState) -> None:
    """Move all robots one step toward the player."""
    px, py = state.player
    new_positions: list[tuple[int, int]] = []

    for rx, ry in state.robots:
        dx = 0 if rx == px else (1 if rx < px else -1)
        dy = 0 if ry == py else (1 if ry < py else -1)
        new_positions.append((rx + dx, ry + dy))

    state.robots = new_positions
```

## Collision Resolution

After robots move, we check for collisions. Three things can happen:

1. **Robot hits player** — game over.
2. **Robot hits junk** — robot is destroyed (removed), score +10.
3. **Two robots collide** — both are destroyed, a junk pile appears, score +20.

We process collisions by counting how many robots land on each cell. Any cell
with two or more robots becomes junk. Then any robot sitting on junk is
destroyed. Finally, if any surviving robot is on the player, the player dies.

Collision processing always runs to completion — even if the player is going to
die, we resolve all robot-robot and robot-junk collisions first. This ensures
the game over screen shows the correct final state (junk where robots collided,
not phantom robots).

```python


def resolve_collisions(state: GameState) -> None:
    """Resolve all collisions after robots move."""
    # Check if any robot reached the player (before collisions remove them)
    player_hit = any(pos == state.player for pos in state.robots)

    # Count robots per cell
    counts: dict[tuple[int, int], int] = {}
    for pos in state.robots:
        counts[pos] = counts.get(pos, 0) + 1

    # Cells with multiple robots become junk
    for pos, count in counts.items():
        if count > 1:
            state.junk.add(pos)
            state.score += count * 10

    # Robots on junk are destroyed
    survivors = []
    for pos in state.robots:
        if pos in state.junk:
            if counts.get(pos, 0) <= 1:
                # Single robot walked into existing junk
                state.score += 10
        else:
            survivors.append(pos)

    state.robots = survivors

    if player_hit:
        state.alive = False
```

## Renderer and Input Protocols

The game loop needs two capabilities: drawing the game state and reading player
commands. Rather than depending on curses directly, it depends on these two
protocols. Any object that implements the right methods can be plugged in.

`Renderer` has two methods: `draw_board` for the normal game display, and
`show_game_over` for the end screen. `InputHandler` has one: `get_command`,
which returns a command string or `None` for unrecognized input.

```python


class Renderer(Protocol):
    """Draws the game state. Curses, pygame, web — whatever."""

    def draw_board(self, state: GameState) -> None: ...

    def show_game_over(self, state: GameState) -> None: ...


class InputHandler(Protocol):
    """Reads player commands. Keyboard, network, AI — whatever."""

    def get_command(self) -> str | None: ...
```

## Curses Implementation

The curses renderer draws the board as a rectangle with `|` vertical edges,
`-` horizontal edges, and `+` corners. The interior shows spaces, the player
`@`, robots `+`, and junk `*`. The score and controls are shown below the board.

The curses input handler reads a single keystroke and maps it to a command
string. Letter keys map to directions, arrow keys map to their vi equivalents,
space maps to wait, `x` quits.

Both take the curses window at construction time. This is the only place in the
codebase that imports or calls curses directly — the engine and game loop are
curses-free.

```python


class CursesRenderer:
    """Render the game board using curses."""

    def __init__(self, stdscr: curses.window) -> None:
        self.stdscr = stdscr

    def draw_board(self, state: GameState) -> None:
        self.stdscr.erase()

        # Top border
        self.stdscr.addstr(0, 0, "+" + "-" * state.width + "+")

        # Interior rows
        for y in range(state.height):
            self.stdscr.addstr(y + 1, 0, "|")
            for x in range(state.width):
                pos = (x, y)
                if pos == state.player:
                    self.stdscr.addstr(y + 1, x + 1, "@")
                elif pos in state.junk:
                    self.stdscr.addstr(y + 1, x + 1, "*")
                elif pos in state.robots:
                    self.stdscr.addstr(y + 1, x + 1, "+")
                else:
                    self.stdscr.addstr(y + 1, x + 1, " ")
            self.stdscr.addstr(y + 1, state.width + 1, "|")

        # Bottom border
        self.stdscr.addstr(state.height + 1, 0,
                           "+" + "-" * state.width + "+")

        # Status line
        self.stdscr.addstr(state.height + 2, 0,
                           f" Score: {state.score}  Level: {state.level}"
                           f"  Robots: {len(state.robots)}")
        self.stdscr.addstr(state.height + 3, 0,
                           " Move: hjklyubn / wasd+qezc / arrows"
                           "  Wait: .  Quit: x")

        self.stdscr.refresh()

    def show_game_over(self, state: GameState) -> None:
        self.draw_board(state)
        self.stdscr.addstr(state.height + 5, 0, " GAME OVER!")
        self.stdscr.addstr(state.height + 6, 0,
                           f" Final score: {state.score}")
        self.stdscr.addstr(state.height + 7, 0, " Press any key to quit.")
        self.stdscr.refresh()
        self.stdscr.getch()


class CursesInput:
    """Read player commands from curses keyboard input."""

    def __init__(self, stdscr: curses.window) -> None:
        self.stdscr = stdscr

    def get_command(self) -> str | None:
        ch = self.stdscr.getch()
        if ch == -1:
            return None
        # Arrow keys → vi equivalents
        arrow_map = {
            curses.KEY_UP: "k",
            curses.KEY_DOWN: "j",
            curses.KEY_LEFT: "h",
            curses.KEY_RIGHT: "l",
        }
        if ch in arrow_map:
            return arrow_map[ch]
        char = chr(ch) if 0 <= ch < 256 else None
        if char in DIRECTIONS or char in ("x", "X"):
            return char
        if ch == ord(" "):
            return "."
        return None
```

## Game Loop

The game loop depends only on the `Renderer` and `InputHandler` protocols — it
has no idea whether it's running in a terminal, a GUI window, or a test harness.
The cycle is: draw, get input, move player, move robots, resolve collisions,
check for level completion.

`main()` selects the renderer based on the `--renderer` command-line argument.
The default is `curses` (the original interactive terminal renderer). Passing
`--renderer text` uses the plain-text renderer from `text_renderer.py`, which
works in any environment — headless, piped, or over SSH.

```python


def game_loop(renderer: Renderer, input_handler: InputHandler) -> int:
    """Run the game. Returns the final score."""
    state = GameState()
    init_level(state)

    while True:
        renderer.draw_board(state)

        cmd = input_handler.get_command()
        if cmd is None:
            continue
        if cmd in ("x", "X"):
            break

        if cmd in DIRECTIONS:
            dx, dy = DIRECTIONS[cmd]
            if dx == 0 and dy == 0:
                pass  # waiting is always valid
            elif not move_player(state, dx, dy):
                continue  # invalid move, try again

        move_robots(state)
        resolve_collisions(state)

        if not state.alive:
            renderer.show_game_over(state)
            break

        if not state.robots:
            state.level += 1
            init_level(state)

    return state.score


def main() -> None:
    """Entry point. Selects renderer via --renderer flag."""
    parser = argparse.ArgumentParser(description="Retro Robots")
    parser.add_argument(
        "--renderer", default="curses", choices=["curses", "text"],
        help="renderer to use (default: curses)",
    )
    args = parser.parse_args()

    if args.renderer == "text":
        from retro_robots.text_renderer import LineInput, StringRenderer
        renderer: Renderer = StringRenderer()
        input_handler: InputHandler = LineInput()
        game_loop(renderer, input_handler)
    else:
        def run(stdscr: curses.window) -> int:
            curses.curs_set(0)
            stdscr.keypad(True)
            renderer = CursesRenderer(stdscr)
            input_handler = CursesInput(stdscr)
            return game_loop(renderer, input_handler)
        curses.wrapper(run)
```

## Package Boilerplate

<!-- cm:file src/retro_robots/__init__.py -->

```python
"""Retro Robots — a classic terminal chase game."""
```

<!-- cm:file src/retro_robots/__main__.py -->

```python
"""Allow running as: python -m retro_robots."""

from retro_robots.game import main

main()
```
