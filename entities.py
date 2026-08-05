"""Pac-Man and Ghost entities: grid position + sub-cell interpolation for
smooth rendering, built on top of the real pathfinding in ai.py."""
from ai import bfs_next_step, bfs_distances

GHOST_COLORS = [(255, 0, 0), (255, 184, 255), (0, 255, 255)]  # Blinky, Pinky, Inky
SCATTER_TICKS = 200
CHASE_TICKS = 400
FRIGHTENED_TICKS = 150


class Ghost:
    def __init__(self, start, color, personality):
        self.pos = start
        self.start = start
        self.color = color
        self.personality = personality  # "chaser" | "ambusher" | "random"
        self.mode = "scatter"
        self.mode_timer = SCATTER_TICKS
        self.frightened = False
        self.frightened_timer = 0

    def scatter_target(self, width, height):
        # Each personality retreats to a different corner when scattering -
        # matches the original game's per-ghost scatter corners.
        corners = {"chaser": (width - 2, 1), "ambusher": (1, 1), "random": (width - 2, height - 2)}
        return corners.get(self.personality, (1, 1))

    def choose_target(self, pacman_pos, pacman_dir, width, height):
        if self.frightened:
            return None  # handled by random-valid-move logic in step()
        if self.mode == "scatter":
            return self.scatter_target(width, height)
        # chase mode: behavior differs per personality, like the original ghosts
        if self.personality == "chaser":
            return pacman_pos
        if self.personality == "ambusher":
            dx, dy = pacman_dir
            return (pacman_pos[0] + dx * 4, pacman_pos[1] + dy * 4)
        return pacman_pos  # "random" still chases in chase mode, scatters otherwise

    def step(self, pacman_pos, pacman_dir, walls, width, height, rng):
        self.mode_timer -= 1
        if self.frightened:
            self.frightened_timer -= 1
            if self.frightened_timer <= 0:
                self.frightened = False
        elif self.mode_timer <= 0:
            self.mode = "chase" if self.mode == "scatter" else "scatter"
            self.mode_timer = CHASE_TICKS if self.mode == "chase" else SCATTER_TICKS

        if self.frightened:
            options = [n for n in _neighbors(self.pos, walls, width, height)]
            self.pos = rng.choice(options) if options else self.pos
            return

        target = self.choose_target(pacman_pos, pacman_dir, width, height)
        target = _clamp(target, width, height)
        nxt = bfs_next_step(self.pos, target, walls, width, height)
        if nxt:
            self.pos = nxt

    def frighten(self):
        self.frightened = True
        self.frightened_timer = FRIGHTENED_TICKS

    def reset(self):
        self.pos = self.start
        self.frightened = False


def _neighbors(pos, walls, width, height):
    from ai import DIRS
    x, y = pos
    out = []
    for dx, dy in DIRS:
        nx, ny = (x + dx) % width, y + dy
        if 0 <= ny < height and (nx, ny) not in walls:
            out.append((nx, ny))
    return out


def _clamp(pos, width, height):
    x, y = pos
    return (max(0, min(width - 1, x)), max(0, min(height - 1, y)))
