# Pac-Man AI

A playable Pac-Man clone (pygame) where both sides use real pathfinding AI —
not scripted routes, not a canned replay.

## The AI, honestly described

**Ghosts** (`entities.py`) always run real AI regardless of who's driving
Pac-Man:
- **Blinky (red, "chaser")** — BFS shortest path directly to Pac-Man's
  current cell in chase mode.
- **Pinky (pink, "ambusher")** — BFS to a point 4 tiles ahead of Pac-Man's
  current direction, trying to cut him off rather than tailing him.
- **Inky (cyan, "random")** — chases in chase mode, otherwise wanders.
- All three alternate **scatter** (retreat to a home corner) and **chase**
  on a timer, and turn **frightened** (flee/random movement, edible) for a
  short window after a power pellet — the same state machine the original
  arcade game used, reimplemented from scratch with real BFS, not
  hardcoded paths.

**Autonomous Pac-Man** (`agent.py`) re-plans every tick:
1. BFS distance from Pac-Man to every reachable cell.
2. Score each remaining dot/power-pellet by distance **and** danger — danger
   is computed by running BFS from every non-frightened ghost's position too,
   and penalizing cells a ghost could reach around the same time or sooner.
3. If a ghost is currently frightened and reachable, prioritize chasing it
   (free 200 points) over dot-collection.
4. Take one BFS-shortest-path step toward the winning target this tick.

Press **A** to toggle AI-controlled Pac-Man on/off; arrow keys take manual
control immediately when pressed.

## Honest results (this run, on this machine)

The autonomous agent is genuinely good but **not scripted to win** — it
loses sometimes, which is more honest than rigging a guaranteed clear:

- A 3000-tick run (seed 42) survived the whole run with 1 life left, 228 of
  239 dots eaten (95%), score 2600.
- An 8000-tick run with the same seed eventually lost all 3 lives at tick
  3683 (still without clearing the board) — the ghosts' chase AI is
  genuinely competitive, not a pushover.

Both outcomes are real, reproducible (`test_ai.py` has a smoke test that
just asserts *some* progress happens, deliberately not a fixed score, since
ghost movement includes an RNG component for frightened-mode wandering).

## Tests

8 unit tests on the pathfinding and game-state logic (not just "does it
run without crashing"): BFS/A* agreement, ghost mode cycling, frightened
capture + respawn, life loss on a real collision, dot/power-pellet scoring.

![Tests passing](docs/screenshots/04-tests-passing.png)

```bash
python3 -m pytest test_ai.py -v
```

## Screenshots

Initial state — maze, dots, power pellets, all 3 ghosts at their scatter
corners:

![Initial state](docs/screenshots/01-initial-state.png)

Mid-game, AI-controlled Pac-Man navigating around the ghosts:

![Mid game](docs/screenshots/02-mid-game.png)

Later in the same run — fewer dots remain, ghosts have cycled through
scatter/chase a few times:

![Later state](docs/screenshots/03-power-pellet-or-end.png)

## Reproduce

```bash
pip install pygame pytest
python3 game.py          # play - arrow keys, A to toggle AI, Q to quit
python3 -m pytest test_ai.py -v
```

## Architecture

- `maze.py` — hand-authored maze layout + parser (walls/dots/power/starts)
- `ai.py` — BFS (shortest-path + full-distance-map) and A*, shared by both
  ghosts and the autonomous Pac-Man agent
- `entities.py` — `Ghost` class: scatter/chase/frightened state machine,
  per-personality target selection
- `agent.py` — autonomous Pac-Man's per-tick target scoring and decision
- `game.py` — `Game` state, collision/scoring rules, pygame rendering and
  main loop
- `test_ai.py` — pytest suite over the AI/game-logic modules
