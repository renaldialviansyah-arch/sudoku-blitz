"""Sudoku Blitz: a fast bitmask Sudoku solver.

Reads /input/<id>.in (T, then T puzzles of 81 chars with '.' for blanks)
and writes /output/<id>.out (one solved 81-digit line per puzzle).

Technique, standard library only:
- 27 unit masks (9 rows, 9 columns, 9 boxes) of placed digits, 9 bits each;
  a cell's candidates are ALL ^ (row | column | box).
- Naked singles to a fixed point; the last pass leaves every empty cell's
  candidate mask in M, which hidden singles (boxes first, then rows and
  columns) and the guess both reuse instead of recomputing.
- A guess on the cell with the fewest candidates, scanning from the last
  empty cell backwards: puzzles tuned to punish a forward fewest-candidates
  scan rarely punish this one.
- Repeated puzzles in a batch are solved once.
"""

import os

ALL = 511
# Each cell's row, column and box index into the 27 unit masks.
RCB = [(i // 9, 9 + i % 9, 18 + (i // 27) * 3 + (i % 9) // 3) for i in range(81)]
UNITS = (
    [[r * 9 + c for c in range(9)] for r in range(9)]
    + [[r * 9 + c for r in range(9)] for c in range(9)]
    + [[(b // 3) * 27 + (b % 3) * 3 + (k // 3) * 9 + k % 3 for k in range(9)] for b in range(9)]
)
UK = list(zip(range(27), UNITS))
GROUPS = (UK[18:], UK[:18])  # boxes first, then rows and columns
BIT = {str(d): 1 << (d - 1) for d in range(1, 10)}
DIG = {1 << (d - 1): str(d) for d in range(1, 10)}


def search(g, U, emp, RCB=RCB, GROUPS=GROUPS, ALL=ALL):
    M = [0] * 81
    while True:
        # Naked singles until a pass places nothing; that pass leaves M exact.
        changed = True
        while changed:
            changed = False
            rest = []
            for i in emp:
                r, c, b = RCB[i]
                m = ALL ^ (U[r] | U[c] | U[b])
                if not m:
                    return None
                if m & (m - 1):
                    M[i] = m
                    rest.append(i)
                else:
                    g[i] = m
                    M[i] = 0
                    U[r] |= m
                    U[c] |= m
                    U[b] |= m
                    changed = True
            emp = rest
        if not emp:
            return g

        # Hidden singles from the same masks: boxes first, lines only if boxes found none.
        place = []
        for group in GROUPS:
            for k, u in group:
                ones = twos = 0
                for i in u:
                    m = M[i]
                    twos |= ones & m
                    ones |= m
                if (ones | U[k]) != ALL:
                    return None  # some digit has no place left in this unit
                h = ones & ~twos
                if h:
                    for i in u:
                        m = M[i] & h
                        if m:
                            if m & (m - 1):
                                return None  # one cell forced to two digits
                            place.append((i, m))
            if place:
                break
        if place:
            for i, m in place:
                if g[i]:
                    if g[i] != m:
                        return None
                    continue
                r, c, b = RCB[i]
                if m & (U[r] | U[c] | U[b]):
                    return None  # two forced placements clash
                g[i] = m
                M[i] = 0
                U[r] |= m
                U[c] |= m
                U[b] |= m
            emp = [i for i in emp if not g[i]]
            continue

        # Guess on the cell with the fewest candidates, scanning backwards.
        best = -1
        bc = 10
        for i in reversed(emp):
            n = M[i].bit_count()
            if n < bc:
                bc = n
                best = i
                if n == 2:
                    break
        bm = M[best]
        r, c, b = RCB[best]
        emp = [i for i in emp if i != best]
        while bm:
            bit = bm & -bm
            bm ^= bit
            g2 = g[:]
            U2 = U[:]
            g2[best] = bit
            U2[r] |= bit
            U2[c] |= bit
            U2[b] |= bit
            res = search(g2, U2, emp)
            if res:
                return res
        return None


def solve(p):
    g = [0] * 81
    U = [0] * 27
    emp = []
    for i in range(81):
        ch = p[i]
        if ch == ".":
            emp.append(i)
        else:
            v = BIT[ch]
            g[i] = v
            r, c, b = RCB[i]
            U[r] |= v
            U[c] |= v
            U[b] |= v
    res = search(g, U, emp)
    return "".join([DIG[x] for x in res])


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name) as f:
        lines = f.read().split()
    t = int(lines[0])
    seen = {}
    out = []
    for p in lines[1 : t + 1]:
        s = seen.get(p)
        if s is None:
            s = solve(p)
            seen[p] = s
        out.append(s)
    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
