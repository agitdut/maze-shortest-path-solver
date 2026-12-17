"""Fastest maze shortest-path solver.

Reads every maze from the single file in /input and writes one answer
per maze (fewest 4-directional moves from S to E, or -1) to the matching
file in /output. Mazes in the input are separated by one empty line.

Method: bidirectional breadth-first search, one level at a time, always
expanding the smaller frontier. The maze bytes are padded with a wall
row top and bottom and keep their newline separators, so the newline at
each row end and the padding rows act as walls: neighbour offsets are
simply +-1 and +-stride with no bounds checks and no wrap-around.

Visited state lives in one list of ints built at C speed by translating
the padded bytes: 0 = unvisited open cell, 1 = wall/newline,
d+2 = reached from S in d moves, -(d+1) = reached from E in d moves.
Meeting the other side's territory yields a candidate path length; the
search stops once the two frontier depths prove no shorter path exists.
A maze with no walls at all is answered directly by Manhattan distance,
and a large maze first gets a bitset check for a monotone (Manhattan
length) path, which is optimal when one exists.
"""

import os
import sys

# Byte translation table: '#' and '\n' become 1 (wall), everything else 0.
_TABLE = bytes(1 if b in (35, 10) else 0 for b in range(256))
# Byte translation table: '#' becomes '0', everything else '1', so a row
# segment reversed and read in base 2 gives one bit per cell.
_BITS = bytes(48 if b == 35 else 49 for b in range(256))


def monotone(maze, stride, sr, sc, er, ec):
    """True if a path of Manhattan length exists (only moves toward E).

    Bitset DP over the rectangle between S and E: each row's reachable
    set is one big int, flooded horizontally through open cells with
    doubling shifts. Such a path is automatically a shortest path.
    """
    c0, c1 = (sc, ec) if sc <= ec else (ec, sc)
    width = c1 - c0 + 1
    right = ec >= sc
    rows = range(sr, er + 1) if er >= sr else range(sr, er - 1, -1)
    reach = 0
    for i, r in enumerate(rows):
        seg = maze[r * stride + c0:r * stride + c1 + 1]
        open_mask = int(seg[::-1].translate(_BITS), 2)
        if i == 0:
            reach = 1 << (sc - c0)
        else:
            reach = open_mask & reach
            if not reach:
                return False
        # Flood reach sideways (toward E's column) through open cells.
        m = open_mask
        step = 1
        if right:
            while step < width:
                reach |= m & (reach << step)
                m &= m << step
                step <<= 1
        else:
            while step < width:
                reach |= m & (reach >> step)
                m &= m >> step
                step <<= 1
    return bool(reach >> (ec - c0) & 1)


def solve(maze):
    """Return the shortest S->E move count for one maze, or -1."""
    nl = maze.find(b"\n")
    width = len(maze) if nl < 0 else nl
    stride = width + 1
    spos = maze.find(b"S")
    epos = maze.find(b"E")

    sr, sc = divmod(spos, stride)
    er, ec = divmod(epos, stride)
    manhattan = abs(sr - er) + abs(sc - ec)
    if b"#" not in maze:
        return manhattan
    if len(maze) > 2048 and monotone(maze, stride, sr, sc, er, ec):
        return manhattan

    wall = b"#" * width
    grid = wall + b"\n" + maze + b"\n" + wall
    dist = list(grid.translate(_TABLE))
    start = spos + stride
    goal = epos + stride
    dist[start] = 2   # from S in 0 moves
    dist[goal] = -1   # from E in 0 moves

    front_s = [start]
    front_e = [goal]
    depth_s = 0
    depth_e = 0
    # Shortest complete path found so far; a huge sentinel means none yet,
    # which keeps the candidate update in the hot loop to one comparison.
    best = 1 << 30

    while front_s and front_e:
        # Any path not yet met across the two searches is longer than
        # depth_s + depth_e, so once best reaches that bound it is final.
        if best <= depth_s + depth_e + 1:
            return best
        if len(front_s) <= len(front_e):
            nd = depth_s + 1
            code = nd + 2
            new = []
            append = new.append
            for u in front_s:
                v = u - 1
                dv = dist[v]
                if dv == 0:
                    dist[v] = code
                    append(v)
                elif dv < 0:
                    cand = nd - dv - 1
                    if cand < best:
                        best = cand
                v = u + 1
                dv = dist[v]
                if dv == 0:
                    dist[v] = code
                    append(v)
                elif dv < 0:
                    cand = nd - dv - 1
                    if best < 0 or cand < best:
                        best = cand
                v = u - stride
                dv = dist[v]
                if dv == 0:
                    dist[v] = code
                    append(v)
                elif dv < 0:
                    cand = nd - dv - 1
                    if best < 0 or cand < best:
                        best = cand
                v = u + stride
                dv = dist[v]
                if dv == 0:
                    dist[v] = code
                    append(v)
                elif dv < 0:
                    cand = nd - dv - 1
                    if best < 0 or cand < best:
                        best = cand
            front_s = new
            depth_s = nd
        else:
            nd = depth_e + 1
            code = -(nd + 1)
            new = []
            append = new.append
            for u in front_e:
                v = u - 1
                dv = dist[v]
                if dv == 0:
                    dist[v] = code
                    append(v)
                elif dv > 1:
                    cand = nd + dv - 2
                    if best < 0 or cand < best:
                        best = cand
                v = u + 1
                dv = dist[v]
                if dv == 0:
                    dist[v] = code
                    append(v)
                elif dv > 1:
                    cand = nd + dv - 2
                    if best < 0 or cand < best:
                        best = cand
                v = u - stride
                dv = dist[v]
                if dv == 0:
                    dist[v] = code
                    append(v)
                elif dv > 1:
                    cand = nd + dv - 2
                    if best < 0 or cand < best:
                        best = cand
                v = u + stride
                dv = dist[v]
                if dv == 0:
                    dist[v] = code
                    append(v)
                elif dv > 1:
                    cand = nd + dv - 2
                    if best < 0 or cand < best:
                        best = cand
            front_e = new
            depth_e = nd
    # A frontier ran dry: best is final if the searches ever met.
    return best if best < (1 << 30) else -1


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        name = os.listdir("/input")[0]
        in_path = os.path.join("/input", name)
        out_path = os.path.join("/output", name.rsplit(".", 1)[0] + ".out")
    with open(in_path, "rb") as fh:
        data = fh.read().rstrip(b"\n")
    answers = [str(solve(maze)) for maze in data.split(b"\n\n")]
    with open(out_path, "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
