"""
Pac-Man, playable by a human or by the autonomous AI agent (agent.py).
Ghosts always run real BFS-based chase/scatter/frightened AI (entities.py) -
that part is never scripted regardless of who's driving Pac-Man.

Controls: arrow keys to move. Press A to toggle AI-controlled Pac-Man.
Press Q to quit.
"""
import random
import sys

import pygame

from maze import parse_maze
from entities import Ghost, GHOST_COLORS
import agent as ai_agent
from ai import bfs_next_step

CELL = 20
MOVE_EVERY = 6  # frames per grid-cell move; lower = faster
DIR_KEYS = {
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
}


class Game:
    def __init__(self, seed=None, ai_controlled=True):
        self.rng = random.Random(seed)
        m = parse_maze()
        self.walls = m["walls"]
        self.dots = set(m["dots"])
        self.power = set(m["power"])
        self.width = m["width"]
        self.height = m["height"]
        self.pacman_pos = m["pacman_start"]
        self.pacman_dir = (0, -1)
        self.pending_dir = (0, -1)

        starts = m["ghost_starts"]
        while len(starts) < 3:
            starts.append(starts[0])
        personalities = ["chaser", "ambusher", "random"]
        self.ghosts = [Ghost(starts[i], GHOST_COLORS[i], personalities[i]) for i in range(3)]

        self.score = 0
        self.lives = 3
        self.frame = 0
        self.ai_controlled = ai_controlled
        self.game_over = False
        self.won = False

    def total_dots(self):
        return len(self.dots) + len(self.power)

    def tick(self):
        if self.game_over:
            return
        self.frame += 1
        if self.frame % MOVE_EVERY != 0:
            return

        if self.ai_controlled:
            nxt = ai_agent.next_move(
                self.pacman_pos, self.dots, self.power, self.ghosts, self.walls, self.width, self.height
            )
            if nxt != self.pacman_pos:
                self.pacman_dir = (nxt[0] - self.pacman_pos[0], nxt[1] - self.pacman_pos[1])
            self.pacman_pos = nxt
        else:
            self._move_human()

        self._eat()
        for g in self.ghosts:
            g.step(self.pacman_pos, self.pacman_dir, self.walls, self.width, self.height, self.rng)
        self._check_collisions()

        if not self.dots and not self.power:
            self.won = True
            self.game_over = True

    def _move_human(self):
        from ai import neighbors
        valid = set(neighbors(self.pacman_pos, self.walls, self.width, self.height))
        cand = (self.pacman_pos[0] + self.pending_dir[0], self.pacman_pos[1] + self.pending_dir[1])
        cand = (cand[0] % self.width, cand[1])
        if cand in valid:
            self.pacman_dir = self.pending_dir
            self.pacman_pos = cand
        else:
            cand2 = (self.pacman_pos[0] + self.pacman_dir[0], self.pacman_pos[1] + self.pacman_dir[1])
            cand2 = (cand2[0] % self.width, cand2[1])
            if cand2 in valid:
                self.pacman_pos = cand2

    def _eat(self):
        if self.pacman_pos in self.dots:
            self.dots.remove(self.pacman_pos)
            self.score += 10
        if self.pacman_pos in self.power:
            self.power.remove(self.pacman_pos)
            self.score += 50
            for g in self.ghosts:
                g.frighten()

    def _check_collisions(self):
        for g in self.ghosts:
            if g.pos == self.pacman_pos:
                if g.frightened:
                    g.reset()
                    self.score += 200
                else:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                    else:
                        self.pacman_pos = parse_maze()["pacman_start"]
                        for gg in self.ghosts:
                            gg.reset()

    def set_pending_dir(self, d):
        self.pending_dir = d


def render(screen, game, font):
    screen.fill((0, 0, 0))
    for (x, y) in game.walls:
        pygame.draw.rect(screen, (33, 33, 222), (x * CELL, y * CELL, CELL, CELL), border_radius=3)
    for (x, y) in game.dots:
        pygame.draw.circle(screen, (255, 222, 150), (x * CELL + CELL // 2, y * CELL + CELL // 2), 3)
    for (x, y) in game.power:
        pygame.draw.circle(screen, (255, 222, 150), (x * CELL + CELL // 2, y * CELL + CELL // 2), 7)

    px, py = game.pacman_pos
    pygame.draw.circle(screen, (255, 255, 0), (px * CELL + CELL // 2, py * CELL + CELL // 2), CELL // 2 - 1)

    for g in game.ghosts:
        gx, gy = g.pos
        color = (30, 30, 200) if g.frightened else g.color
        pygame.draw.circle(screen, color, (gx * CELL + CELL // 2, gy * CELL + CELL // 2), CELL // 2 - 1)

    hud = font.render(
        f"Score: {game.score}   Lives: {game.lives}   Mode: {'AI' if game.ai_controlled else 'Human'}",
        True, (255, 255, 255),
    )
    screen.blit(hud, (8, game.height * CELL + 6))

    if game.game_over:
        msg = "YOU WIN!" if game.won else "GAME OVER"
        text = font.render(msg, True, (255, 60, 60))
        screen.blit(text, (game.width * CELL // 2 - 60, game.height * CELL // 2))


def main():
    pygame.init()
    game = Game(ai_controlled=True)
    screen = pygame.display.set_mode((game.width * CELL, game.height * CELL + 32))
    pygame.display.set_caption("Pac-Man AI")
    font = pygame.font.SysFont("menlo", 16)
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_a:
                    game.ai_controlled = not game.ai_controlled
                if event.key in DIR_KEYS:
                    game.set_pending_dir(DIR_KEYS[event.key])
                    game.ai_controlled = False

        game.tick()
        render(screen, game, font)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
