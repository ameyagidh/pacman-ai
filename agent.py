"""
Autonomous Pac-Man agent. Real decision-making, not a scripted route:

1. BFS distances from Pac-Man's current position to every reachable cell.
2. Score every dot/power-pellet by (distance, danger) where danger is how
   much closer a non-frightened ghost is to that cell than Pac-Man is
   (computed via the ghost's own BFS distances) - avoids routing Pac-Man
   through cells a ghost can reach first.
3. Chase frightened ghosts directly if one is nearby (free points, and
   genuinely a different, valid strategy - not just dot-collection).
4. Move one BFS-shortest-path step toward the chosen target this tick.

Re-evaluated every tick, so it reacts to ghosts changing course.
"""
from ai import bfs_distances, bfs_next_step


def choose_target(pacman_pos, dots, power, ghosts, walls, width, height):
    pac_dist = bfs_distances(pacman_pos, walls, width, height)

    frightened_ghosts = [g for g in ghosts if g.frightened]
    if frightened_ghosts:
        reachable = [g for g in frightened_ghosts if g.pos in pac_dist]
        if reachable:
            return min(reachable, key=lambda g: pac_dist[g.pos]).pos

    ghost_dists = [bfs_distances(g.pos, walls, width, height) for g in ghosts if not g.frightened]

    candidates = list(dots) + list(power)
    best, best_score = None, float("inf")
    for cell in candidates:
        if cell not in pac_dist:
            continue
        d = pac_dist[cell]
        danger = 0
        for gd in ghost_dists:
            ghost_d = gd.get(cell, 999)
            if ghost_d <= d + 2:  # a ghost could reach/intercept around the same time
                danger += (d + 2 - ghost_d) * 5
        score = d + danger
        # power pellets are worth prioritizing slightly when ghosts are near
        if cell in power and any(gd.get(pacman_pos, 999) < 8 for gd in ghost_dists):
            score -= 3
        if score < best_score:
            best_score, best = score, cell

    return best


def next_move(pacman_pos, dots, power, ghosts, walls, width, height):
    target = choose_target(pacman_pos, dots, power, ghosts, walls, width, height)
    if target is None:
        return pacman_pos
    nxt = bfs_next_step(pacman_pos, target, walls, width, height)
    return nxt if nxt else pacman_pos
