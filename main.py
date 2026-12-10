"""Fastest Python maze solver: bidirectional BFS over a flat padded grid.

Reads the batch from /input/<id>.in, writes answers to /output/<id>.out
(falls back to stdin/stdout when /input holds no file, for the sample check).

Speed tricks:
- Whole input tokenised at once with bytes.split (C speed).
- Grid flattened with a one-cell '#' padding, so every neighbour index is
  valid and no bounds checks are needed.
- One bytearray holds wall/visited state: 0 open, 1 seen from S, 2 seen
  from E, 3 wall -- a single lookup decides wall / visited / meeting.
- Bidirectional BFS, always expanding the smaller frontier: open grids
  cost ~half the cells of one-sided BFS, and an S or E shut in a small
  pocket ends the search as soon as the small side exhausts.
- Neighbours written out explicitly (no tuple built per cell).
"""

import os
import sys

_TAB = bytes(35) + b"\x03" + bytes(220)  # '#' -> 3, everything else -> 0


def _solve_one(rows, r, c):
    w = c + 2
    pad = b"#" * w
    grid = pad + b"".join(b"#" + row + b"#" for row in rows) + pad
    s = grid.find(b"S")
    e = grid.find(b"E")
    if b"#" not in b"".join(rows):
        # No walls at all: shortest path is the Manhattan distance.
        sr, sc = divmod(s, w)
        er, ec = divmod(e, w)
        return abs(sr - er) + abs(sc - ec)
    state = bytearray(grid.translate(_TAB))
    state[s] = 1
    state[e] = 2
    qf = [s]
    qb = [e]
    df = 0
    db = 0
    while qf and qb:
        if len(qf) <= len(qb):
            df += 1
            nxt = []
            ap = nxt.append
            for u in qf:
                v = u - 1
                st = state[v]
                if st == 0:
                    state[v] = 1
                    ap(v)
                elif st == 2:
                    return df + db
                v = u + 1
                st = state[v]
                if st == 0:
                    state[v] = 1
                    ap(v)
                elif st == 2:
                    return df + db
                v = u - w
                st = state[v]
                if st == 0:
                    state[v] = 1
                    ap(v)
                elif st == 2:
                    return df + db
                v = u + w
                st = state[v]
                if st == 0:
                    state[v] = 1
                    ap(v)
                elif st == 2:
                    return df + db
            qf = nxt
        else:
            db += 1
            nxt = []
            ap = nxt.append
            for u in qb:
                v = u - 1
                st = state[v]
                if st == 0:
                    state[v] = 2
                    ap(v)
                elif st == 1:
                    return df + db
                v = u + 1
                st = state[v]
                if st == 0:
                    state[v] = 2
                    ap(v)
                elif st == 1:
                    return df + db
                v = u - w
                st = state[v]
                if st == 0:
                    state[v] = 2
                    ap(v)
                elif st == 1:
                    return df + db
                v = u + w
                st = state[v]
                if st == 0:
                    state[v] = 2
                    ap(v)
                elif st == 1:
                    return df + db
            qb = nxt
    return -1


def solve(data):
    toks = data.split()
    t = int(toks[0])
    idx = 1
    out = []
    ap = out.append
    for _ in range(t):
        r = int(toks[idx])
        c = int(toks[idx + 1])
        idx += 2
        ap(str(_solve_one(toks[idx:idx + r], r, c)))
        idx += r
    return "\n".join(out) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        base = name[:-3] if name.endswith(".in") else name
        with open("/output/" + base + ".out", "wb") as f:
            f.write(result.encode())
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
