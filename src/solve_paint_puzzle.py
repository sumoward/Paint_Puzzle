"""Solve paint-finish puzzles from an input file."""

import argparse
from collections import deque
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

Preference = tuple[int, int]


class FileReadError(ValueError):
    """The input does not follow the puzzle format."""


@dataclass(frozen=True)
class Case:
    color_count: int
    customers: tuple[tuple[Preference, ...], ...]


def parse_cases(lines: Iterable[str]) -> list[Case]:
    """Read and validate all declared cases before solving any of them."""
    source = enumerate(lines, start=1)

    def read_values(label: str) -> tuple[int, list[int]]:
        record = next(source, None)
        if record is None:
            raise FileReadError(f"expected {label}, got end of file")
        line_number, line = record
        try:
            return line_number, [int(token) for token in line.split()]
        except ValueError as error:
            raise FileReadError(f"line {line_number}: expected integers for {label}") from error

    def read_count(label: str, minimum: int) -> int:
        line_number, values = read_values(label)
        if len(values) != 1 or values[0] < minimum:
            raise FileReadError(f"line {line_number}: {label} must be one integer >= {minimum}")
        return values[0]

    cases = []
    for _ in range(read_count("case count", 0)):
        color_count = read_count("color count", 1)
        customers = []
        for _ in range(read_count("customer count", 0)):
            line_number, values = read_values("customer preferences")
            if not values or values[0] < 1 or len(values) != 1 + 2 * values[0]:
                raise FileReadError(f"line {line_number}: expected a positive count and that many pairs")
            preferences = tuple(zip(values[1::2], values[2::2]))
            if any(not 1 <= color <= color_count or finish not in (0, 1) for color, finish in preferences):
                raise FileReadError(f"line {line_number}: color or finish out of range")
            if len(set(preferences)) != len(preferences):
                raise FileReadError(f"line {line_number}: duplicate preference pair")
            if sum(finish for _, finish in preferences) > 1:
                raise FileReadError(f"line {line_number}: at most one matte preference is allowed")
            customers.append(preferences)
        cases.append(Case(color_count, tuple(customers)))

    for line_number, line in source:
        if line.strip():
            raise FileReadError(f"line {line_number}: unexpected data after the last case")
    return cases


def solve(case: Case) -> list[int] | None:
    """Return the unique minimum-matte assignment, or None if impossible."""
    finishes = [0] * case.color_count
    glossy_customers: list[list[int]] = [[] for _ in finishes]
    glossy_remaining = [0] * len(case.customers)
    matte_choice: list[int | None] = [None] * len(case.customers)

    for customer, preferences in enumerate(case.customers):
        for color, finish in preferences:
            index = color - 1
            if finish == 0:
                glossy_customers[index].append(customer)
                glossy_remaining[customer] += 1
            else:
                matte_choice[customer] = index

    forced = deque(customer for customer, count in enumerate(glossy_remaining) if count == 0)
    while forced:
        customer = forced.popleft()
        color = matte_choice[customer]
        if color is None:
            return None
        if finishes[color] == 1:
            continue
        finishes[color] = 1
        for affected in glossy_customers[color]:
            glossy_remaining[affected] -= 1
            if glossy_remaining[affected] == 0:
                forced.append(affected)

    return finishes


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filename", type=Path, help="path to the puzzle input file")
    args = parser.parse_args(argv)

    try:
        with args.filename.open(encoding="utf-8") as source:
            cases = parse_cases(source)
    except (OSError, UnicodeError, FileReadError) as error:
        parser.error(f"{args.filename}: {error}")

    for number, case in enumerate(cases, start=1):
        solution = solve(case)
        result = "IMPOSSIBLE" if solution is None else " ".join(map(str, solution))
        print(f"Case #{number}: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
