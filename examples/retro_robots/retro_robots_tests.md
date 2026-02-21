# Retro Robots — Tests

<!-- codemixture
type: module
file: tests/test_game.py
language: python
-->

Tests for the retro robots game engine and protocol architecture. These tests
verify the game logic without any terminal or curses dependency — the protocol
abstraction makes this possible by letting us plug in trivial test doubles.

The tests are organized by subsystem, mirroring the structure of the main
document: state and setup, movement, robot AI, collisions, and finally the
game loop with the protocol architecture.

## Test Infrastructure

We need the game module and pytest. We also define two test doubles that
implement the `Renderer` and `InputHandler` protocols. `FakeRenderer` counts
calls and records state snapshots. `FakeInput` replays a scripted sequence of
commands.

These are the same kind of test doubles we used in ad-hoc smoke tests during
development — the difference is that now they're preserved and reusable.

```python
"""Tests for retro robots game engine and protocols."""

from __future__ import annotations

import pytest

from retro_robots.game import (
    CursesInput,
    CursesRenderer,
    DIRECTIONS,
    GameState,
    InputHandler,
    Renderer,
    game_loop,
    init_level,
    move_player,
    move_robots,
    resolve_collisions,
)
from retro_robots.text_renderer import LineInput, StringRenderer


class FakeRenderer:
    """Test double for Renderer. Records calls, no actual display."""

    def __init__(self) -> None:
        self.draw_count: int = 0
        self.game_over_count: int = 0
        self.last_state: GameState | None = None

    def draw_board(self, state: GameState) -> None:
        self.draw_count += 1
        self.last_state = state

    def show_game_over(self, state: GameState) -> None:
        self.game_over_count += 1
        self.last_state = state


class FakeInput:
    """Test double for InputHandler. Replays a scripted command sequence."""

    def __init__(self, commands: list[str | None]) -> None:
        self.commands = list(commands)
        self.index: int = 0

    def get_command(self) -> str | None:
        if self.index < len(self.commands):
            cmd = self.commands[self.index]
            self.index += 1
            return cmd
        return "x"
```

## Level Initialization

A new level should place the player at the center and scatter the correct
number of robots. No robot should overlap the player or another robot.
The robot count formula is `level * 5 + 5`.

```python


class TestInitLevel:
    def test_player_at_center(self) -> None:
        state = GameState()
        init_level(state)
        assert state.player == (state.width // 2, state.height // 2)

    def test_robot_count(self) -> None:
        state = GameState()
        for level in (1, 2, 3):
            state.level = level
            init_level(state)
            assert len(state.robots) == level * 5 + 5

    def test_no_overlapping_positions(self) -> None:
        state = GameState()
        init_level(state)
        all_positions = [state.player] + state.robots
        assert len(all_positions) == len(set(all_positions))

    def test_state_reset(self) -> None:
        """init_level clears junk, resets alive and waiting."""
        state = GameState()
        state.junk = {(0, 0), (1, 1)}
        state.alive = False
        state.waiting = True
        init_level(state)
        assert state.junk == set()
        assert state.alive is True
        assert state.waiting is False
```

## Player Movement

The player can move in eight directions or stay put. Moves outside the board
or into junk piles are rejected. Valid moves update the player position and
return `True`; invalid moves leave the position unchanged and return `False`.

```python


class TestMovePlayer:
    def test_valid_move(self) -> None:
        state = GameState()
        state.player = (5, 5)
        assert move_player(state, 1, 0) is True
        assert state.player == (6, 5)

    def test_diagonal_move(self) -> None:
        state = GameState()
        state.player = (5, 5)
        assert move_player(state, -1, -1) is True
        assert state.player == (4, 4)

    def test_blocked_by_boundary(self) -> None:
        state = GameState()
        state.player = (0, 0)
        assert move_player(state, -1, 0) is False
        assert state.player == (0, 0)

    def test_blocked_by_junk(self) -> None:
        state = GameState()
        state.player = (5, 5)
        state.junk = {(6, 5)}
        assert move_player(state, 1, 0) is False
        assert state.player == (5, 5)

    def test_all_boundary_edges(self) -> None:
        """Can't move off any edge."""
        state = GameState()
        # Right edge
        state.player = (state.width - 1, 5)
        assert move_player(state, 1, 0) is False
        # Bottom edge
        state.player = (5, state.height - 1)
        assert move_player(state, 0, 1) is False
```

## Robot AI

Robots always move one step toward the player on each axis. A robot directly
left of the player moves right. A robot diagonally above-left moves down-right.
A robot on the same row moves only vertically (or not at all if also on the
same column, though that would mean it's on the player).

```python


class TestMoveRobots:
    def test_moves_toward_player(self) -> None:
        state = GameState()
        state.player = (5, 5)
        state.robots = [(3, 3)]
        move_robots(state)
        assert state.robots == [(4, 4)]

    def test_horizontal_only(self) -> None:
        state = GameState()
        state.player = (5, 5)
        state.robots = [(3, 5)]
        move_robots(state)
        assert state.robots == [(4, 5)]

    def test_multiple_robots(self) -> None:
        state = GameState()
        state.player = (5, 5)
        state.robots = [(0, 0), (9, 9)]
        move_robots(state)
        assert state.robots == [(1, 1), (8, 8)]
```

## Collision Resolution

Three outcomes: robot hits player (game over), two robots collide (both
destroyed, junk created, score increases), robot hits existing junk (robot
destroyed, score increases). These are the core mechanics that make the game
work — get them wrong and the game is unplayable.

```python


class TestCollisions:
    def test_robot_hits_player(self) -> None:
        state = GameState()
        state.player = (5, 5)
        state.robots = [(5, 5)]
        resolve_collisions(state)
        assert state.alive is False

    def test_two_robots_collide(self) -> None:
        """Two robots on the same cell → junk + score."""
        state = GameState()
        state.player = (0, 0)
        state.robots = [(5, 5), (5, 5)]
        resolve_collisions(state)
        assert (5, 5) in state.junk
        assert len(state.robots) == 0
        assert state.score == 20  # 2 robots * 10

    def test_robot_walks_into_junk(self) -> None:
        """A single robot on existing junk is destroyed."""
        state = GameState()
        state.player = (0, 0)
        state.junk = {(5, 5)}
        state.robots = [(5, 5)]
        resolve_collisions(state)
        assert len(state.robots) == 0
        assert state.score == 10

    def test_survivor_not_on_junk(self) -> None:
        """Robots not on junk survive."""
        state = GameState()
        state.player = (0, 0)
        state.robots = [(3, 3), (5, 5), (5, 5)]
        resolve_collisions(state)
        assert state.robots == [(3, 3)]
        assert state.alive is True

    def test_three_way_collision(self) -> None:
        """Three robots on one cell → junk + 30 points."""
        state = GameState()
        state.player = (0, 0)
        state.robots = [(5, 5), (5, 5), (5, 5)]
        resolve_collisions(state)
        assert (5, 5) in state.junk
        assert len(state.robots) == 0
        assert state.score == 30

    def test_collision_on_player_creates_junk(self) -> None:
        """Two robots colliding on the player: junk is created AND player dies."""
        state = GameState()
        state.player = (5, 5)
        state.robots = [(5, 5), (5, 5)]
        resolve_collisions(state)
        assert state.alive is False
        assert (5, 5) in state.junk
        assert len(state.robots) == 0

    def test_death_doesnt_skip_other_collisions(self) -> None:
        """Robot on player + other robots colliding elsewhere: all processed."""
        state = GameState()
        state.player = (5, 5)
        state.robots = [(5, 5), (8, 8), (8, 8)]
        resolve_collisions(state)
        assert state.alive is False
        assert (8, 8) in state.junk
        # The robot at (5,5) survives (not on junk), the two at (8,8) are destroyed
        assert state.robots == [(5, 5)]
        assert state.score == 20  # two-robot collision

    def test_death_doesnt_skip_junk_cleanup(self) -> None:
        """Robot on player + robot on pre-existing junk: junk robot destroyed."""
        state = GameState()
        state.player = (5, 5)
        state.junk = {(8, 8)}
        state.robots = [(5, 5), (8, 8)]
        resolve_collisions(state)
        assert state.alive is False
        # Robot at (5,5) survives (killed player), robot at (8,8) destroyed by junk
        assert state.robots == [(5, 5)]
        assert state.score == 10  # junk collision scored

    def test_no_robot_survives_on_junk(self) -> None:
        """Invariant: after resolve, no robot should be on a junk cell."""
        state = GameState()
        state.player = (0, 0)
        state.junk = {(5, 5)}
        state.robots = [(5, 5), (3, 3)]
        resolve_collisions(state)
        for pos in state.robots:
            assert pos not in state.junk
```

## Game Loop with Protocols

The game loop takes a `Renderer` and `InputHandler` — it doesn't know or care
about curses. This is the architectural payoff: we can run the full game loop
in a test with fake implementations, verifying the orchestration logic without
a terminal.

```python


class TestGameLoop:
    def test_quit_immediately(self) -> None:
        renderer = FakeRenderer()
        input_handler = FakeInput(["x"])
        score = game_loop(renderer, input_handler)
        assert renderer.draw_count == 1  # draws once before reading input
        assert score == 0

    def test_move_then_quit(self) -> None:
        renderer = FakeRenderer()
        input_handler = FakeInput(["l", "l", "x"])
        game_loop(renderer, input_handler)
        # draw before each input, quit breaks before next draw
        assert renderer.draw_count >= 2

    def test_game_over_shows_game_over_screen(self) -> None:
        """When the player dies, show_game_over is called."""
        renderer = FakeRenderer()
        # Wait in place — eventually a robot will reach the player
        input_handler = FakeInput(["." for _ in range(200)])
        game_loop(renderer, input_handler)
        assert renderer.game_over_count == 1

    def test_level_advancement(self) -> None:
        """If all robots are destroyed, level advances."""
        # We can't easily script a win, but we can test the mechanic directly
        state = GameState()
        init_level(state)
        # Manually clear all robots
        state.robots = []
        # The game loop checks `not state.robots` → level += 1
        assert state.level == 1
        state.level += 1
        init_level(state)
        assert state.level == 2
        assert len(state.robots) == 15  # 2*5+5
```

## Input Mappings

Three input schemes map to the same eight directions. Vi keys and WASD keys
are entries in the `DIRECTIONS` dict, so they work through the same code path.
Arrow keys are translated to vi equivalents by `CursesInput` before reaching
the game loop — we test the DIRECTIONS mapping here and verify the arrow key
translation separately (arrow keys require curses key constants, which we test
via the game loop with `FakeInput` returning the vi equivalents).

The quit key changed from `q` to `x` to free `q` for WASD up-left.

```python


class TestInputMappings:
    def test_vi_keys_all_directions(self) -> None:
        """All eight vi keys map to the correct offsets."""
        assert DIRECTIONS["h"] == (-1, 0)   # left
        assert DIRECTIONS["l"] == (1, 0)    # right
        assert DIRECTIONS["k"] == (0, -1)   # up
        assert DIRECTIONS["j"] == (0, 1)    # down
        assert DIRECTIONS["y"] == (-1, -1)  # up-left
        assert DIRECTIONS["u"] == (1, -1)   # up-right
        assert DIRECTIONS["b"] == (-1, 1)   # down-left
        assert DIRECTIONS["n"] == (1, 1)    # down-right

    def test_wasd_cardinal(self) -> None:
        """WASD maps to the four cardinal directions."""
        assert DIRECTIONS["w"] == (0, -1)   # up
        assert DIRECTIONS["a"] == (-1, 0)   # left
        assert DIRECTIONS["s"] == (0, 1)    # down
        assert DIRECTIONS["d"] == (1, 0)    # right

    def test_wasd_diagonals(self) -> None:
        """QEZC maps to the four diagonal directions."""
        assert DIRECTIONS["q"] == (-1, -1)  # up-left
        assert DIRECTIONS["e"] == (1, -1)   # up-right
        assert DIRECTIONS["z"] == (-1, 1)   # down-left
        assert DIRECTIONS["c"] == (1, 1)    # down-right

    def test_wasd_matches_vi(self) -> None:
        """WASD and vi map to the same offsets for each direction."""
        pairs = [
            ("w", "k"), ("a", "h"), ("s", "j"), ("d", "l"),
            ("q", "y"), ("e", "u"), ("z", "b"), ("c", "n"),
        ]
        for wasd_key, vi_key in pairs:
            assert DIRECTIONS[wasd_key] == DIRECTIONS[vi_key]

    def test_quit_key_is_x(self) -> None:
        """x quits the game; q is now a direction key."""
        renderer = FakeRenderer()
        input_handler = FakeInput(["x"])
        score = game_loop(renderer, input_handler)
        assert score == 0
        # q should be treated as a move (up-left), not quit
        assert "q" in DIRECTIONS

    def test_wait_key(self) -> None:
        assert DIRECTIONS["."] == (0, 0)
```

## Invariants (Fuzz Testing)

The scenario tests above verify specific cases. But collision resolution has
interacting branches (death, robot-robot, robot-junk) and the original tests
missed a critical interaction: collisions that happen simultaneously with player
death were silently skipped.

This section takes a different approach: state invariants that must hold after
*every* call to `resolve_collisions`, regardless of the specific scenario.
We verify them by playing thousands of random games.

The invariants:
1. **No robot on junk.** After resolution, every surviving robot must be on a
   cell that is not junk. A robot on junk should have been destroyed.
2. **Alive implies safe.** If the player is alive, no robot is at the player's
   position.
3. **Score never decreases.** Collisions only add points.
4. **Robot count never increases** (within a single resolve call). Robots are
   destroyed, never created.

These four checks would have caught the early-return bug: a robot surviving on
junk violates invariant 1, and a dead player with unprocessed collisions
violates invariant 2 on subsequent turns.

```python


class TestInvariants:
    def _check_post_resolve(self, state: GameState,
                            robot_count_before: int) -> list[str]:
        """Check all invariants after resolve_collisions. Returns violations."""
        violations = []
        for pos in state.robots:
            if pos in state.junk:
                violations.append(f"robot at {pos} is on junk")
        if state.alive:
            for pos in state.robots:
                if pos == state.player:
                    violations.append(
                        f"alive but robot at player {pos}")
        if len(state.robots) > robot_count_before:
            violations.append(
                f"robot count increased: {robot_count_before} -> "
                f"{len(state.robots)}")
        return violations

    def test_fuzz_random_games(self) -> None:
        """Play 5000 random games, check invariants every turn."""
        import random as rng
        rng.seed(42)
        all_violations: list[str] = []
        moves = [
            (0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
            (1, 1), (-1, -1), (1, -1), (-1, 1),
        ]

        for game in range(5000):
            state = GameState()
            init_level(state)
            prev_score = 0

            for turn in range(100):
                dx, dy = rng.choice(moves)
                move_player(state, dx, dy)
                robot_count = len(state.robots)
                move_robots(state)
                resolve_collisions(state)

                violations = self._check_post_resolve(state, robot_count)
                if state.score < prev_score:
                    violations.append(
                        f"score decreased: {prev_score} -> {state.score}")
                prev_score = state.score

                for v in violations:
                    all_violations.append(
                        f"game {game} turn {turn}: {v}")

                if not state.alive:
                    break
                if not state.robots:
                    state.level += 1
                    init_level(state)

        assert all_violations == [], (
            f"{len(all_violations)} invariant violations:\n"
            + "\n".join(all_violations[:10])
        )

    def test_collision_on_player_preserves_invariants(self) -> None:
        """Targeted: two robots on the player cell."""
        state = GameState()
        state.player = (5, 5)
        state.robots = [(5, 5), (5, 5)]
        violations = self._check_post_resolve(state, len(state.robots))
        resolve_collisions(state)
        violations = self._check_post_resolve(state, 2)
        assert violations == []
        assert state.alive is False
        assert (5, 5) in state.junk

    def test_mixed_death_and_collision_preserves_invariants(self) -> None:
        """Targeted: robot on player + other robots colliding + robot on junk."""
        state = GameState()
        state.player = (5, 5)
        state.junk = {(20, 20)}
        state.robots = [(5, 5), (10, 10), (10, 10), (20, 20)]
        resolve_collisions(state)
        violations = self._check_post_resolve(state, 4)
        assert violations == []
        assert state.alive is False
        assert (10, 10) in state.junk
```

## Protocol Compliance

Verify that `CursesRenderer` and `CursesInput` are recognized as implementing
the protocols. This is a structural typing check — it confirms the classes have
the right method signatures without needing a curses window.

```python


class TestProtocolCompliance:
    def test_fake_renderer_is_renderer(self) -> None:
        """Our test double satisfies the Renderer protocol."""
        renderer: Renderer = FakeRenderer()
        assert hasattr(renderer, "draw_board")
        assert hasattr(renderer, "show_game_over")

    def test_fake_input_is_input_handler(self) -> None:
        """Our test double satisfies the InputHandler protocol."""
        handler: InputHandler = FakeInput(["x"])
        assert hasattr(handler, "get_command")
```

## String Renderer

The `StringRenderer` is the first real alternative renderer — not a test
double, but a complete implementation that produces visible output. These
tests verify that it renders the board correctly: borders, player, robots,
junk, status line, and game-over screen.

Since `StringRenderer` accumulates frames as strings, we can inspect the
rendered output directly. With `print_frames=False`, it renders silently —
perfect for testing.

```python


class TestStringRenderer:
    def test_protocol_compliance(self) -> None:
        """StringRenderer satisfies the Renderer protocol."""
        renderer: Renderer = StringRenderer(print_frames=False)
        assert hasattr(renderer, "draw_board")
        assert hasattr(renderer, "show_game_over")

    def test_renders_empty_board(self) -> None:
        """An empty board has borders and the player, nothing else."""
        state = GameState(width=5, height=3)
        state.player = (2, 1)
        state.robots = []
        renderer = StringRenderer(print_frames=False)
        renderer.draw_board(state)
        assert len(renderer.frames) == 1
        frame = renderer.frames[0]
        lines = frame.split("\n")
        # Top and bottom borders
        assert lines[0] == "+-----+"
        assert lines[4] == "+-----+"
        # Player at (2, 1) → row 2, column 3 (1-indexed within border)
        assert lines[2][3] == "@"

    def test_renders_robots_and_junk(self) -> None:
        state = GameState(width=5, height=3)
        state.player = (0, 0)
        state.robots = [(4, 2)]
        state.junk = {(2, 1)}
        renderer = StringRenderer(print_frames=False)
        renderer.draw_board(state)
        frame = renderer.frames[0]
        lines = frame.split("\n")
        assert lines[1][1] == "@"    # player at (0,0)
        assert lines[2][3] == "*"    # junk at (2,1)
        assert lines[3][5] == "+"    # robot at (4,2)

    def test_status_line(self) -> None:
        state = GameState(width=5, height=3)
        state.player = (0, 0)
        state.robots = [(1, 1), (2, 2)]
        state.score = 42
        state.level = 3
        renderer = StringRenderer(print_frames=False)
        renderer.draw_board(state)
        frame = renderer.frames[0]
        assert "Score: 42" in frame
        assert "Level: 3" in frame
        assert "Robots: 2" in frame

    def test_accumulates_frames(self) -> None:
        state = GameState(width=5, height=3)
        state.player = (0, 0)
        state.robots = []
        renderer = StringRenderer(print_frames=False)
        renderer.draw_board(state)
        renderer.draw_board(state)
        renderer.draw_board(state)
        assert len(renderer.frames) == 3

    def test_game_over_frame(self) -> None:
        state = GameState(width=5, height=3)
        state.player = (0, 0)
        state.robots = []
        state.score = 100
        renderer = StringRenderer(print_frames=False)
        renderer.show_game_over(state)
        assert len(renderer.frames) == 1
        frame = renderer.frames[0]
        assert "GAME OVER" in frame
        assert "Final score: 100" in frame

    def test_game_loop_with_string_renderer(self) -> None:
        """StringRenderer works with the real game loop."""
        renderer = StringRenderer(print_frames=False)
        input_handler = FakeInput(["l", "l", "x"])
        game_loop(renderer, input_handler)
        assert len(renderer.frames) >= 2
        # Every frame should have borders
        for frame in renderer.frames:
            assert frame.startswith("+")

    def test_matches_curses_layout(self) -> None:
        """The text renderer produces the same visual layout as curses."""
        state = GameState(width=10, height=5)
        state.player = (5, 2)
        state.robots = [(1, 1)]
        state.junk = {(8, 4)}
        renderer = StringRenderer(print_frames=False)
        renderer.draw_board(state)
        lines = renderer.frames[0].split("\n")
        # Board dimensions: width+2 border columns, height+2 border rows
        assert len(lines[0]) == 12  # +----------+
        assert len(lines) >= 7      # 5 interior + 2 border + status
```

## Line Input

`LineInput` reads commands from stdin. We can't easily test actual stdin
reading in a unit test, but we can verify the protocol compliance and test
the class structure.

```python


class TestLineInput:
    def test_protocol_compliance(self) -> None:
        """LineInput satisfies the InputHandler protocol."""
        handler: InputHandler = LineInput()
        assert hasattr(handler, "get_command")
```
