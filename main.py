"""64-Maze Blitz: fastest Python shortest-path solver for batches of grid mazes.

Reads a batch of mazes and writes one shortest-path length per maze.
File mode (grading): reads the single file in /input, writes /output/<id>.out.
Stdin mode (the listing's sample check): reads stdin, writes stdout.

Method: whole-grid bitset BFS with Python big ints (one bit per cell, rows
padded with a wall column on each side so shifts never wrap into a real
cell), with a fallback to a flat layer-list BFS when the search turns out
to be a long thin corridor (frontier still tiny after 300 layers).

Written from scratch for the make.fun competition
u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.
"""

import os
import sys

# '#' -> 0, anything else -> 1 (used to build the open-cell bitmask).
_TR_MASK = bytes(48 if b == 35 else 49 for b in range(256))
# '#' -> 0, anything else -> 1 (used to build the flat 0/1 grid).
_TR_01 = bytes(0 if b == 35 else 1 for b in range(256))

# Switch to the flat BFS once the bitset search has run this many layers
# with a frontier of at most SWITCH_FRONTIER bits: a long thin corridor.
SWITCH_DEPTH = 300
SWITCH_FRONTIER = 4


def solve_bitset(open_mask, start, exit_bit, width):
    """Bitset BFS over the whole padded grid. Returns distance or -1.

    open_mask: int, bit j set iff padded-grid cell j is open.
    start / exit_bit: single-bit ints. width: padded row width (C + 2).
    Shifts by +-1 move sideways (landing on wall padding at row edges),
    shifts by +-width move one row up/down.
    """
    frontier = start
    seen = start
    depth = 0
    while True:
        depth += 1
        nxt = (frontier << 1 | frontier >> 1
               | frontier << width | frontier >> width) & open_mask & ~seen
        if nxt & exit_bit:
            return depth
        if not nxt:
            return -1
        if depth == SWITCH_DEPTH and nxt.bit_count() <= SWITCH_FRONTIER:
            return None  # corridor: caller restarts with the flat BFS
        seen |= nxt
        frontier = nxt


def solve_flat(rows, r, c):
    """Flat layer-list BFS. Returns distance or -1.

    The grid is a bytearray with a wall border; visited cells are consumed
    (set to 0), so one lookup both tests openness and visitedness.
    """
    w = c + 2
    flat = bytearray(w * (r + 2))
    start = exit_i = -1
    for i, row in enumerate(rows):
        base = (i + 1) * w + 1
        flat[base:base + c] = row.translate(_TR_01)
        j = row.find(b"S")
        if j >= 0:
            start = base + j
        j = row.find(b"E")
        if j >= 0:
            exit_i = base + j
    flat[start] = 0
    cur = [start]
    depth = 0
    while cur:
        depth += 1
        nxt = []
        append = nxt.append
        for x in cur:
            a = x - 1
            if flat[a]:
                if a == exit_i:
                    return depth
                flat[a] = 0
                append(a)
            a = x + 1
            if flat[a]:
                if a == exit_i:
                    return depth
                flat[a] = 0
                append(a)
            a = x - w
            if flat[a]:
                if a == exit_i:
                    return depth
                flat[a] = 0
                append(a)
            a = x + w
            if flat[a]:
                if a == exit_i:
                    return depth
                flat[a] = 0
                append(a)
        cur = nxt
    return -1


def solve_maze(rows, r, c):
    """Shortest path length for one maze, or -1 if E is unreachable."""
    # One padded string: '#' + rows joined by '##' + '#'.  Each row is
    # C cells plus one wall pad on each side, so the padded width is C+2
    # and a shift by C+2 moves exactly one row.
    raw = b"#" + b"##".join(rows) + b"#"
    s = raw.find(b"S")
    e = raw.find(b"E")
    open_mask = int(raw.translate(_TR_MASK)[::-1], 2)
    dist = solve_bitset(open_mask, 1 << s, 1 << e, c + 2)
    if dist is None:
        dist = solve_flat(rows, r, c)
    return dist


def solve_batch(data):
    """Solve a whole input batch; returns the output text."""
    lines = data.split(b"\n")
    t = int(lines[0])
    out = []
    i = 1
    for _ in range(t):
        r, c = lines[i].split()
        r = int(r)
        c = int(c)
        i += 1
        out.append(str(solve_maze(lines[i:i + r], r, c)))
        i += r
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = "/input"
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = solve_batch(data)
        out_dir = "/output"
        os.makedirs(out_dir, exist_ok=True)
        stem = name[:-3] if name.endswith(".in") else name
        with open(os.path.join(out_dir, stem + ".out"), "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
