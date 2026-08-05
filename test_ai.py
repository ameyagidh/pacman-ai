"""Unit tests for the pathfinding and agent decision logic - not just a
smoke test that the game runs, but that the AI actually behaves correctly."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from maze import parse_maze
from ai import bfs_distances, bfs_next_step, astar_path, neighbors
from entities import Ghost
from game import Game


def test_bfs_distance_matches_astar_path_length():
    m = parse_maze()
    walls, w, h = m["walls"], m["width"], m["height"]
    start, goal = m["pacman_start"], m["ghost_starts"][0]
    dist = bfs_distances(start, walls, w, h)
    path = astar_path(start, goal, walls, w, h)
    assert path is not None
    assert len(path) - 1 == dist[goal]


def test_bfs_next_step_moves_toward_goal():
    m = parse_maze()
    walls, w, h = m["walls"], m["width"], m["height"]
    start, goal = m["pacman_start"], m["ghost_starts"][0]
    dist = bfs_distances(start, walls, w, h)
    step = bfs_next_step(start, goal, walls, w, h)
    assert step in list(neighbors(start, walls, w, h))
    assert bfs_distances(step, walls, w, h)[goal] == dist[goal] - 1


def test_ghost_scatter_then_chase_cycles():
    g = Ghost((5, 5), (255, 0, 0), "chaser")
    assert g.mode == "scatter"
    g.mode_timer = 1
    m = parse_maze()
    import random
    rng = random.Random(0)
    g.step((10, 10), (0, 1), m["walls"], m["width"], m["height"], rng)
    assert g.mode == "chase"


def test_frightened_ghost_is_edible_and_resets_on_capture():
    m = parse_maze()
    game = Game(seed=1, ai_controlled=True)
    ghost = game.ghosts[0]
    ghost.pos = game.pacman_pos
    ghost.frighten()
    assert ghost.frightened
    game._check_collisions()
    assert ghost.pos == ghost.start
    assert game.score >= 200


def test_normal_ghost_costs_a_life():
    game = Game(seed=2, ai_controlled=True)
    ghost = game.ghosts[0]
    ghost.pos = game.pacman_pos
    ghost.frightened = False
    lives_before = game.lives
    game._check_collisions()
    assert game.lives == lives_before - 1


def test_eating_dot_increases_score_and_removes_dot():
    game = Game(seed=3, ai_controlled=True)
    some_dot = next(iter(game.dots))
    game.pacman_pos = some_dot
    score_before = game.score
    game._eat()
    assert some_dot not in game.dots
    assert game.score == score_before + 10


def test_power_pellet_frightens_all_ghosts():
    game = Game(seed=4, ai_controlled=True)
    some_power = next(iter(game.power))
    game.pacman_pos = some_power
    game._eat()
    assert all(g.frightened for g in game.ghosts)


def test_ai_agent_makes_progress_over_time():
    game = Game(seed=42, ai_controlled=True)
    total = game.total_dots()
    for _ in range(1000):
        game.tick()
        if game.game_over:
            break
    remaining = len(game.dots) + len(game.power)
    assert remaining < total, "AI agent should have eaten at least some dots"
    assert game.score > 0


if __name__ == "__main__":
    import sys
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))
