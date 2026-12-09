# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/0xsolsepatu/64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/0xsolsepatu/64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Shortest-path solver for batches of grid mazes, written for the [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty on make.fun.

## Task

For each maze in a batch, output the fewest 4-directional steps from `S`
to `E`, or `-1` if `E` is unreachable. Input line 1 is `T` (1..64); each
maze starts with `R C` (2..120 each) followed by `R` rows of `.`, `#`,
`S`, `E`. One answer line per maze.

## How it runs

The entry is `main.py` (Python 3.13, standard library only).

- **Grading (file mode):** reads the single file in `/input` and writes
  `/output/<id>.out`.
- **Sample check (stdin mode):** when `/input` holds no file, reads stdin
  and writes stdout, so `python3 main.py < sample.txt` works as the
  competition listing shows.

## Method

1. **Whole-grid bitset BFS.** Each maze is packed into one Python big
   int — one bit per cell, rows padded with a wall column on each side.
   One BFS layer is a handful of bigint shifts/ANDs over the whole grid,
   so wide open mazes cost very little per layer. Padding makes shifts
   unable to wrap into a real cell.
2. **Corridor fallback.** Bitset BFS costs the same per layer no matter
   how small the frontier is, so long thin corridors (serpentine /
   perfect mazes with answers in the thousands) are its weak spot. If
   the frontier is still at most 4 bits after 300 layers, the maze is
   restarted with a flat layer-list BFS (bytearray grid, visited cells
   consumed in place), which costs per cell instead of per layer.

Both searches are exact BFS, so the answer is always the true shortest
path length; the switch only changes speed, never the result.

## Local verification

Against the kit's public examples (`examples/input/*.in` vs
`examples/reference/*.out`): all three cases pass exactly
(`ex1-brief`, `ex2-edges`, `p1-practice`). The solver is deterministic:
two runs on the same input produce byte-identical output.

Benchmarks (this VM, Python 3.12, median of 5 runs, solve time only):

| test | time |
| --- | --- |
| practice (40 mazes, 212k cells) | ~13 ms |
| 39 serpentine mazes (~190k cells) | ~50 ms |
| 31 perfect/braided mazes (~265k cells) | ~43 ms |
| 19 open 81–120 mazes (~189k cells) | ~15 ms |
| 37 dense random-wall mazes (~233k cells) | ~1 ms |

Every case above is far inside the 0.75 s per-test cap (Python startup
excluded here; measured separately it is ~20–30 ms on this VM).

## License

MIT — see `LICENSE`.
