#!/usr/bin/env python3
"""Integration runner for the three tested Prolog exercises.

Each case starts a fresh ``swipl`` process, preventing predicate redefinitions
between source files from affecting results.  SWI-Prolog must be available on
PATH (CI installs ``swi-prolog-nox``).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import NamedTuple


SOURCE_DIR = Path(__file__).resolve().parents[1] / "lista 1 (David)"
TIMEOUT_SECONDS = 10.0
SUCCESS_MARKER = "PROLOG_CASE_OK"


class Case(NamedTuple):
    name: str
    source: str
    query: str
    expected_success: bool


CASES = (
    Case("ex6_leia_han_true", "Ex6.pl", "esta_viajando(leia, han)", True),
    Case("ex6_han_leia_true", "Ex6.pl", "esta_viajando(han, leia)", True),
    Case("ex6_marcelo_juliana_false", "Ex6.pl", "esta_viajando(marcelo, juliana)", False),
    Case("ex6_juliana_marcelo_false", "Ex6.pl", "esta_viajando(juliana, marcelo)", False),
    Case("ex7_marcos_true", "Ex7.pl", "esta_viajando_negocios(marcos)", True),
    Case("ex7_juliana_false", "Ex7.pl", "esta_viajando_negocios(juliana)", False),
    Case("ex8_juliana_true", "Ex8.pl", "vai_comprar_nos_eua(juliana)", True),
    Case("ex8_marcelo_false_no_trip", "Ex8.pl", "vai_comprar_nos_eua(marcelo)", False),
    Case("ex8_marcos_false_control", "Ex8.pl", "vai_comprar_nos_eua(marcos)", False),
)


def _run_case(case: Case) -> tuple[int, str, str]:
    source = SOURCE_DIR / case.source
    if not source.is_file():
        return 2, "", f"missing source file: {source}"

    # Build goal that succeeds only for expected result
    if case.expected_success:
        goal_str = f"{case.query}, format('{SUCCESS_MARKER}~n'), halt(0)"
    else:
        goal_str = f"\\+ ({case.query}), format('{SUCCESS_MARKER}~n'), halt(0)"

    argv = [
        "swipl",
        "--quiet",
        "--on-error=halt",
        "-s", str(source),
        "-g", goal_str,
        "-t", "halt",
    ]

    try:
        completed = subprocess.run(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=TIMEOUT_SECONDS,
            check=False,
        )
    except FileNotFoundError:
        return 127, "", "swipl executable was not found on PATH"
    except subprocess.TimeoutExpired:
        return 124, "", f"timed out after {TIMEOUT_SECONDS:g} seconds"

    return completed.returncode, completed.stdout, completed.stderr


def _diagnostic(stdout: str, stderr: str) -> str:
    combined = (stdout + stderr).strip()
    if len(combined) > 800:
        combined = combined[:797] + "..."
    return combined or "<no output>"


def main() -> int:
    failures: list[str] = []

    for case in CASES:
        expected = "true" if case.expected_success else "false"
        exit_code, stdout, stderr = _run_case(case)
        accepted = exit_code == 0 and any(
            line.strip() == SUCCESS_MARKER for line in stdout.splitlines()
        )

        print(
            f"[{'PASS' if accepted else 'FAIL'}] {case.name}: "
            f"{case.source} {case.query} expected={expected} exit={exit_code}"
        )
        if not accepted:
            detail = _diagnostic(stdout, stderr)
            failures.append(f"{case.name}: exit={exit_code}; output={detail}")

    if failures:
        print("\nProlog integration failures:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print(f"\nAll {len(CASES)} Prolog integration cases passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
