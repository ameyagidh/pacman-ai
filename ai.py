"""
Real pathfinding, not scripted/canned movement:
- BFS for shortest-path grid distance (used by ghosts to chase, and by the
  Pac-Man agent to know how dangerous each candidate move is).
- A* for the autonomous Pac-Man agent's route to its chosen target dot.
"""
import heapq
from collections import deque

DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]  # up, down, left, right


def neighbors(pos, walls, width, height):
    x, y = pos
    for dx, dy in DIRS:
        nx, ny = x + dx, y + dy
        nx %= width  # side tunnels wrap around, like the real game
        if 0 <= ny < height and (nx, ny) not in walls:
            yield (nx, ny)


def bfs_distances(start, walls, width, height):
    """Full-maze shortest-path distances from `start`, unweighted BFS."""
    dist = {start: 0}
    q = deque([start])
    while q:
        cur = q.popleft()
        for nxt in neighbors(cur, walls, width, height):
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                q.append(nxt)
    return dist


def bfs_next_step(start, goal, walls, width, height):
    """First step on a shortest path from start to goal, or None if start==goal
    or unreachable."""
    if start == goal:
        return None
    prev = {start: None}
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur == goal:
            break
        for nxt in neighbors(cur, walls, width, height):
            if nxt not in prev:
                prev[nxt] = cur
                q.append(nxt)
    if goal not in prev:
        return None
    step = goal
    while prev[step] != start:
        step = prev[step]
        if step is None:
            return None
    return step


def astar_path(start, goal, walls, width, height):
    """Full A* path (list of positions, including start and goal) using
    Manhattan distance as the heuristic."""
    def h(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1])

    open_set = [(h(start), 0, start)]
    came_from = {}
    g_score = {start: 0}
    visited = set()

    while open_set:
        _, g, cur = heapq.heappop(open_set)
        if cur in visited:
            continue
        visited.add(cur)
        if cur == goal:
            path = [cur]
            while cur in came_from:
                cur = came_from[cur]
                path.append(cur)
            return list(reversed(path))
        for nxt in neighbors(cur, walls, width, height):
            tentative = g + 1
            if tentative < g_score.get(nxt, float("inf")):
                g_score[nxt] = tentative
                came_from[nxt] = cur
                heapq.heappush(open_set, (tentative + h(nxt), tentative, nxt))
    return None
