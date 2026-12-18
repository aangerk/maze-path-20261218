#!/usr/bin/env python3
# Fastest Python 3.13 Maze Shortest-Path Solver
# Exact shortest-path solver for a file of grid mazes.
#
# Grader mode: reads the only file in /input (<id>.in) and writes one
# answer per maze to /output/<id>.out. Mazes are separated by one empty
# line; each maze is R lines of C characters ('#' wall, '.' open,
# 'S' start, 'E' exit), with no count or dimension lines. The answer is
# the fewest 4-directional moves from S to E, or -1 when unreachable.
# Local modes: `python3 main.py in out`, or stdin -> stdout when /input
# holds no .in file. Python 3.13, standard library only, deterministic.
#
# Method: bidirectional breadth-first search, expanding one full layer
# of the smaller frontier at a time. The maze bytes are kept flat with
# their own newlines as the right-hand wall of each row, plus one wall
# row above and below, so all four neighbours of any cell are plain
# index arithmetic (u-1, u+1, u-W, u+W) with no bounds or wrap checks:
# stepping left off a row lands on the previous row's newline, stepping
# right off a row lands on this row's newline, and both are walls.
# A bytearray `side` records 0 unseen / 1 from S / 2 from E / 3 wall,
# with walls and newlines pre-marked in one C-level translate pass, so
# the hot loop does one load and one test per neighbour, and no distance
# array is kept: a cell of one side adjacent to a cell of the other must
# sit exactly on its own frontier (an interior cell, already expanded,
# would have claimed the neighbour), so a meeting between a layer at
# depth da and the other frontier at depth db gives the exact answer
# da + db: any shorter path would already have produced a meeting in an
# earlier layer, so the first meeting ends the search at once.
# A maze with no walls at all is answered directly by Manhattan
# distance. Complexity O(R*C) time and memory per maze.

import os
import sys

# translate table: '#' (35) and '\n' (10) -> 3 (wall), anything else -> 0.
_TABLE = bytes(3 if i in (10, 35) else 0 for i in range(256))
_INF = 1 << 30


def solve(data):
    """Parse a whole input file (bytes) and return the output text."""
    out = []
    append_out = out.append
    for block in data.split(b"\n\n"):
        if not block:
            continue
        if b"#" not in block:
            # No walls: the answer is the Manhattan distance. Positions
            # in the flat block give row/column via the row stride.
            w = block.find(b"\n") + 1 or len(block) + 1
            s = block.find(83)  # 'S'
            e = block.find(69)  # 'E'
            sr, sc = divmod(s, w)
            er, ec = divmod(e, w)
            append_out(str(abs(sr - er) + abs(sc - ec)))
            continue
        w = block.find(b"\n") + 1 or len(block) + 1
        pad = b"\x03" * w
        s = block.find(83) + w
        e = block.find(69) + w
        if block.endswith(b"\n"):
            side = bytearray(pad + block.translate(_TABLE) + pad)
        else:
            side = bytearray(pad + block.translate(_TABLE) + b"\x03" + pad)
        side[s] = 1
        side[e] = 2
        fa = [s]
        fb = [e]
        da = 0
        db = 0
        ca = 1
        cb = 2
        best = _INF
        while fa and fb:
            if da + db + 1 >= best:
                break
            if len(fa) > len(fb):
                fa, fb = fb, fa
                da, db = db, da
                ca, cb = cb, ca
            da += 1
            nxt = []
            append = nxt.append
            for u in fa:
                v = u - 1
                sv = side[v]
                if not sv:
                    side[v] = ca
                    append(v)
                elif sv == cb:
                    best = da + db
                    break
                v = u + 1
                sv = side[v]
                if not sv:
                    side[v] = ca
                    append(v)
                elif sv == cb:
                    best = da + db
                    break
                v = u - w
                sv = side[v]
                if not sv:
                    side[v] = ca
                    append(v)
                elif sv == cb:
                    best = da + db
                    break
                v = u + w
                sv = side[v]
                if not sv:
                    side[v] = ca
                    append(v)
                elif sv == cb:
                    best = da + db
                    break
            fa = nxt
        append_out(str(best) if best != _INF else "-1")
    return "\n".join(out) + "\n" if out else ""


def main(argv):
    if len(argv) >= 3:
        with open(argv[1], "rb") as f:
            data = f.read()
        with open(argv[2], "w") as f:
            f.write(solve(data))
        return
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "w") as f:
            f.write(solve(data))
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main(sys.argv)
