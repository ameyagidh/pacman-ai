"""
A hand-authored, symmetric Pacman-style maze. '#' walls, '.' dots, 'o' power
pellets, ' ' empty floor, 'P' Pac-Man start, 'G' ghost starts.
"""

MAZE_LAYOUT = [
    "############################",
    "#............##............#",
    "#.####.#####.##.#####.####.#",
    "#o####.#####.##.#####.####o#",
    "#.####.#####.##.#####.####.#",
    "#..........................#",
    "#.####.##.########.##.####.#",
    "#.####.##.########.##.####.#",
    "#......##....##....##......#",
    "######.##### ## #####.######",
    "     #.##### ## #####.#     ",
    "     #.##          ##.#     ",
    "     #.## ###GG### ##.#     ",
    "######.## #      # ##.######",
    "      .   #      #   .      ",
    "######.## #      # ##.######",
    "     #.## ######## ##.#     ",
    "     #.##          ##.#     ",
    "     #.## ######## ##.#     ",
    "######.## ######## ##.######",
    "#............##............#",
    "#.####.#####.##.#####.####.#",
    "#.####.#####.##.#####.####.#",
    "#o..##................##..o#",
    "###.##.##.########.##.##.###",
    "#......##....##....##......#",
    "#.##########.##.##########.#",
    "#.##########.##.##########.#",
    "#...........P..............#",
    "############################",
]

WALL = "#"
DOT = "."
POWER = "o"
FLOOR = " "


def parse_maze(layout=MAZE_LAYOUT):
    """Returns (walls: set[(x,y)], dots: set[(x,y)], power: set[(x,y)],
    pacman_start: (x,y), ghost_starts: list[(x,y)], width, height)."""
    walls, dots, power = set(), set(), set()
    pacman_start = None
    ghost_starts = []

    height = len(layout)
    width = max(len(row) for row in layout)

    for y, row in enumerate(layout):
        for x, ch in enumerate(row):
            if ch == WALL:
                walls.add((x, y))
            elif ch == DOT:
                dots.add((x, y))
            elif ch == POWER:
                power.add((x, y))
            elif ch == "P":
                pacman_start = (x, y)
            elif ch == "G":
                ghost_starts.append((x, y))

    return {
        "walls": walls,
        "dots": dots,
        "power": power,
        "pacman_start": pacman_start,
        "ghost_starts": ghost_starts,
        "width": width,
        "height": height,
    }
