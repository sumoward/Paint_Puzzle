# Paint Puzzle

Choose a finish for each paint color so that every customer gets at least one
paint they like, using as few matte batches as possible. The command-line solver
uses only the Python standard library and runs on Python 3.10 or later.

## Run the solver

From the repository root:

```sh
python3 src/solve_paint_puzzle.py src/test1
```

```text
Case #1: 1 0 0 0 0
Case #2: IMPOSSIBLE
```

In the first case, the first customer requires color 1 to be matte. The second
customer still gets glossy color 2, and the third gets glossy color 5. In the
second case, two customers require opposite finishes for the same color.

## Input format

Pass a UTF-8 text file with one record per line:

1. A non-negative integer `C`, the number of cases.
2. For each case, a positive color count `N` and then a non-negative customer
   count `M`, each on its own line.
3. For each of those `M` customers, one line with a positive preference count
   `T` followed by exactly `T` space-separated pairs `X Y`. Color `X` is
   between 1 and `N`; finish `Y` is `0` (glossy) or `1` (matte).
   A customer cannot repeat a pair or have more than one matte preference.

For example, one case with two colors and one customer who will accept only
matte color 2 is:

```text
1
2
1
1 2 1
```

Its output is `Case #1: 0 1`. Each case produces one line containing the finishes
in color order or `IMPOSSIBLE` if no assignment satisfies every customer.
Malformed or unreadable input produces an error on standard error and exits
with status 2; `IMPOSSIBLE` is a valid result, not an input error.

## How it works

Start with all colors glossy. If a customer has no glossy preference left,
their only matte preference is forced in every valid solution. If they have no
matte preference either, the case is impossible. Repeat after each forced
change; every color left glossy can stay that way without upsetting any
customer. Because every matte choice was forced, the result is the unique
minimum-matte assignment.

The solver tracks which customers lose a glossy choice when each color changes
finish. It uses O(N + M + P) time and space per case, where P is the total
number of preference pairs.

## Development

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m pytest
```

See [REVIEW.md](REVIEW.md) for the findings from the repository review.

## Documentation

- Wiki seed (to be published to the GitHub wiki): [wiki/Home.md](wiki/Home.md); once published: https://github.com/sumoward/Paint_Puzzle/wiki
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security: [SECURITY.md](SECURITY.md)
- Code of conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## Licence

MIT — see [LICENSE](LICENSE).
