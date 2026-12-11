import subprocess
import sys
from itertools import combinations, product
from pathlib import Path

import pytest

from src.solve_paint_puzzle import Case, FileReadError, parse_cases, solve

SRC = Path(__file__).resolve().parent
SCRIPT = SRC / "solve_paint_puzzle.py"


def test_parse_sample():
    with (SRC / "test1").open(encoding="utf-8") as source:
        assert parse_cases(source) == [
            Case(5, (((1, 1),), ((1, 0), (2, 0)), ((5, 0),))),
            Case(1, (((1, 0),), ((1, 1),))),
        ]


def test_final_line_without_newline():
    assert parse_cases("1\n2\n1\n1 2 1".splitlines(keepends=True)) == [
        Case(2, (((2, 1),),)),
    ]


@pytest.mark.parametrize(
    ("data", "error"),
    [
        ("", "expected case count, got end of file"),
        ("one", "expected integers for case count"),
        ("-1", "case count must be one integer >= 0"),
        ("1\n0", "color count must be one integer >= 1"),
        ("1\n2\n-1", "customer count must be one integer >= 0"),
        ("1\n2\n1", "expected customer preferences, got end of file"),
        ("1\n2\n1\n0", "expected a positive count and that many pairs"),
        ("1\n2\n1\n2 1 0", "expected a positive count and that many pairs"),
        ("1\n2\n1\n1 3 0", "color or finish out of range"),
        ("1\n2\n1\n1 1 2", "color or finish out of range"),
        ("1\n2\n1\n2 1 0 1 0", "duplicate preference pair"),
        ("1\n2\n1\n2 1 1 2 1", "at most one matte preference is allowed"),
        ("0\nextra", "unexpected data after the last case"),
    ],
)
def test_malformed_input(data, error):
    with pytest.raises(FileReadError, match=error):
        parse_cases(data.splitlines(keepends=True))


def test_propagation_and_minimality():
    case = Case(5, (((3, 0), (4, 1)), ((2, 0), (3, 1)), ((2, 1),)))
    assert solve(case) == [0, 1, 1, 1, 0]


def test_impossible_after_propagation():
    case = Case(2, (((1, 1),), ((1, 0), (2, 1)), ((2, 0),)))
    assert solve(case) is None


def test_no_customers():
    assert solve(Case(3, ())) == [0, 0, 0]


def test_solver_matches_brute_force_for_every_two_color_puzzle():
    clauses = [
        tuple(prefs)
        for size in range(1, 5)
        for prefs in combinations(product((1, 2), (0, 1)), size)
        if sum(finish for _, finish in prefs) <= 1
    ]
    for size in range(len(clauses) + 1):
        for customers in combinations(clauses, size):
            solutions = [
                finishes
                for finishes in product((0, 1), repeat=2)
                if all(any(finishes[color - 1] == finish for color, finish in prefs) for prefs in customers)
            ]
            best = min(solutions, key=sum, default=None)
            assert solve(Case(2, customers)) == (None if best is None else list(best))


def test_long_propagation_chain():
    color_count = 5000
    case = Case(
        color_count,
        (((1, 1),),) + tuple(((color - 1, 0), (color, 1)) for color in range(2, color_count + 1)),
    )
    assert solve(case) == [1] * color_count


def test_cli_sample():
    result = subprocess.run([sys.executable, SCRIPT, SRC / "test1"], capture_output=True, text=True)
    assert result.returncode == 0
    assert result.stdout == "Case #1: 1 0 0 0 0\nCase #2: IMPOSSIBLE\n"
    assert result.stderr == ""


@pytest.mark.parametrize("filename", [f"test{number}" for number in range(2, 9)])
def test_legacy_input_files(filename):
    with (SRC / filename).open(encoding="utf-8") as source:
        expected_count = int(source.readline())
        source.seek(0)
        cases = parse_cases(source)
    assert len(cases) == expected_count
    for case in cases:
        solution = solve(case)
        if solution is not None:
            assert len(solution) == case.color_count
            assert all(
                any(solution[color - 1] == finish for color, finish in preferences)
                for preferences in case.customers
            )


@pytest.mark.parametrize(
    ("filename", "error"),
    [
        ("test_empty", "expected case count, got end of file"),
        ("does-not-exist", "No such file or directory"),
    ],
)
def test_cli_reports_input_errors(filename, error):
    result = subprocess.run([sys.executable, SCRIPT, SRC / filename], capture_output=True, text=True)
    assert result.returncode == 2
    assert result.stdout == ""
    assert error in result.stderr


@pytest.mark.parametrize("suffix", ["/", "/."])
def test_cli_rejects_file_path_requiring_directory(suffix):
    filename = f"{SRC / 'test1'}{suffix}"
    result = subprocess.run([sys.executable, SCRIPT, filename], capture_output=True, text=True)
    assert result.returncode == 2
    assert result.stdout == ""
    assert filename in result.stderr
