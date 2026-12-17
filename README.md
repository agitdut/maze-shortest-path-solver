# Maze Shortest-Path Solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/agitdut/maze-shortest-path-solver/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/agitdut/maze-shortest-path-solver/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A fast, deterministic Python 3 program (standard library only) that finds
the shortest path through grid mazes. It reads every maze from the single
file in `/input` (mazes separated by one empty line, cells `#`, `.`, `S`,
`E`) and writes one answer per maze to the matching file in `/output`:
the fewest 4-directional moves from `S` to `E`, or `-1` when no path
exists.

## How it works

Bidirectional breadth-first search, one level at a time, always expanding
the smaller frontier. The maze bytes keep their newline separators and get
a wall row padded top and bottom, so newlines and padding act as walls
and neighbour offsets are plain `+-1` / `+-stride` with no bounds checks
and no wrap-around. Visited state is a single list of ints built at C
speed by translating the padded bytes (wall / from-S distance / from-E
distance in one signed encoding). A maze with no walls is answered
directly by Manhattan distance.

## Run

```sh
python3 main.py            # reads /input/<id>.in, writes /output/<id>.out
python3 main.py in.txt out.txt   # explicit paths, for local testing
```

Output is byte-identical on every run for the same input.
