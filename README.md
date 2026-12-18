# maze-path-20261218 — main.py

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/aangerk/maze-path-20261218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/aangerk/maze-path-20261218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Exact, fast shortest-path solver for a file of grid mazes, written for
the make.fun bounty "Fastest Python 3.13 Maze Shortest-Path Solver"
(Dec 2026). See the bounty:
https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447

## What it solves

The input file holds one or more mazes separated by one empty line,
with no count or dimension lines. Each maze is a rectangle of `#`
(wall), `.` (open), `S` (start) and `E` (exit) characters; mazes may
differ in size, may have no wall border, and may be a single row or
column. For each maze, in order, the program writes the fewest
4-directional moves from `S` to `E`, or `-1` when `E` is unreachable.
Moves never wrap around an edge.

## Approach

Bidirectional breadth-first search, expanding one full layer of the
smaller frontier at a time — this halves the explored area on open
grids, lattices and rooms, and ends almost immediately when one end
sits in a small walled pocket of an otherwise open grid.

- The maze bytes stay flat: each row's own newline is its right-hand
  wall, with one added wall row above and below, so all four
  neighbours are plain index arithmetic with no bounds or wrap checks
  (stepping off either side of a row lands on a newline wall).
- A `bytearray` records unseen / from-`S` / from-`E` / wall, with walls
  and newlines pre-marked in one C-level `translate` pass, so the hot
  loop does one load and one test per neighbour.
- No distance array is kept. A cell of one side adjacent to a cell of
  the other must lie exactly on its own frontier — an interior cell
  would already have claimed that neighbour when it was expanded — so
  a meeting between a layer at depth `da` and the other frontier at
  depth `db` gives the exact answer `da + db` — any shorter path
  would already have produced a meeting in an earlier layer — so the
  first meeting ends the search immediately.
- A maze with no walls at all is answered directly by Manhattan
  distance.

Complexity O(R·C) time and memory per maze. Python 3.13, standard
library only, deterministic (no clock, randomness or network).

## How to run

```sh
python3 main.py            # grader mode: /input/<id>.in -> /output/<id>.out
python3 main.py in out     # local test mode: explicit files
python3 main.py < in       # stdin -> stdout when /input holds no .in file
```

## Test results

Differential tests against an independent tuple/set BFS reference:
600 random mazes (sizes 1×1–60×60 shapes, wall densities 0–0.65,
including single row/column, S adjacent to E, wrap-around traps,
walled-in E and other unreachable cases) plus structured perfect,
braided, serpentine and lattice mazes — 0 mismatches. Two runs on the
same input produce byte-identical output (`cmp` clean).

Large single mazes at the ~320,000-cell bound (solver time only,
this machine, Python 3.12; the grader runs Python 3.13 with a 1.9 s
cap per test file of ~320,000 cells in total):

| maze | answer | time |
|---|---|---|
| perfect maze 401×801 | 33152 | ~40 ms |
| braided maze 301×401 | 696 | ~79 ms |
| serpentine 400×800 | 159400 | ~216 ms |
| pillar lattice 500×640 | 1138 | ~197 ms |
| open grid 400×800 | 1198 | <1 ms |
| random walls 37%, 400×800 (unreachable) | -1 | ~1 ms |
| open grid, E in walled pocket (unreachable) | -1 | <1 ms |
