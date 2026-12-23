#!/usr/bin/env python3
"""Integration verifier for the Fortran calculator (nine valid operations).

Usage: python3 test_calculadora.py <path-to-compiled-binary>

Cases 1–4 feed two scalars ("2 3"); cases 5–9 feed one scalar ("2").
Every case then sends menu choice "0" to exit.  The numeric result is
extracted from the equation line after '=' (not from menu or input) and
compared within absolute tolerance 1e-5.  PROCESS FINALIZADO must appear
after that result line.
"""

import math
import re
import subprocess
import sys

TOLERANCE = 1e-5
TIMEOUT = 10

# (case_number, expected_value, operation_label_substring)
CASES = [
    (1, 5.0,          "SOMA"),
    (2, -1.0,         "SUBTRAÇÃO"),
    (3, 6.0,          "MULTIPLICAÇÃO"),
    (4, 2.0 / 3.0,    "DIVISÃO"),
    (5, 4.0,          "ELEVAR NUMEROS AO QUADRADO"),
    (6, 8.0,          "ELEVAR NUMEROS AO CUBO"),
    (7, math.sqrt(2), "RAIZ QUADRADA"),
    (8, 2.0 ** (1.0 / 3.0), "RAIZ CUBICA"),
    (9, math.log(2),  "LOGARITMO"),
]


def build_input(choice: int) -> str:
    """Build stdin for one case.

    Cases 1-4 need two operands on one line; cases 5-9 need one scalar.
    Every case ends with menu choice 0 to exit cleanly.
    """
    if choice <= 4:
        return f"{choice}\n2 3\n0\n"
    return f"{choice}\n2\n0\n"


def extract_result(output: str) -> float:
    """Extract the numeric result from the equation line after '='.

    Scans for lines containing '=' and returns the first valid float
    found after that marker.  Raises RuntimeError if no numeric token
    exists after the result marker.
    """
    for line in output.splitlines():
        if "=" not in line:
            continue
        _, rhs = line.split("=", 1)
        # Match a standalone float (integer or decimal, optional sign/exponent)
        match = re.search(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?", rhs)
        if match:
            return float(match.group())
    raise RuntimeError("No numeric token found after '=' in output")


def run_case(binary: str, case_num: int, expected: float, label: str) -> None:
    """Run a single calculator case and assert correctness."""
    stdin_data = build_input(case_num)

    try:
        proc = subprocess.run(
            [binary],
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Case {case_num} ({label}): timed out after {TIMEOUT}s")

    if proc.returncode != 0:
        stderr_snippet = proc.stderr[:200] if proc.stderr else "(empty)"
        raise RuntimeError(
            f"Case {case_num} ({label}): exit code {proc.returncode}, "
            f"stderr: {stderr_snippet}"
        )

    output = proc.stdout

    # Verify the operation label is in its result banner, not just the menu.
    title_lines = [
        line for line in output.splitlines()
        if re.match(r"\s*\|\*\*\*.*\*\*\*\|\s*$", line)
    ]
    if not any(label in line for line in title_lines):
        raise RuntimeError(
            f"Case {case_num}: expected result banner for '{label}' not found"
        )

    # Extract and verify the numeric result from the equation line
    try:
        actual = extract_result(output)
    except RuntimeError as exc:
        raise RuntimeError(f"Case {case_num} ({label}): {exc}")

    if abs(actual - expected) > TOLERANCE:
        raise RuntimeError(
            f"Case {case_num} ({label}): expected {expected}, got {actual}"
        )

    # Verify PROCESSO FINALIZADO appears after the result line
    lines = output.splitlines()
    found_result = False
    found_finalizado = False
    for line in lines:
        if "=" in line and not found_result:
            # Check if this looks like a result equation (has digits after '=')
            _, rhs = line.split("=", 1)
            if re.search(r"[-+]?\d", rhs):
                found_result = True
                continue
        if found_result and "PROCESSO FINALIZADO" in line:
            found_finalizado = True
            break

    if not found_finalizado:
        raise RuntimeError(
            f"Case {case_num} ({label}): PROCESSO FINALIZADO not found after result"
        )


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path-to-compiled-binary>", file=sys.stderr)
        return 1

    binary = sys.argv[1]

    failures = []
    for case_num, expected, label in CASES:
        try:
            run_case(binary, case_num, expected, label)
            print(f"Case {case_num} ({label}): PASS")
        except RuntimeError as exc:
            msg = str(exc)
            print(f"Case {case_num} ({label}): FAIL — {msg}", file=sys.stderr)
            failures.append(msg)

    if failures:
        print(
            f"\n{len(failures)} case(s) failed out of {len(CASES)}.",
            file=sys.stderr,
        )
        return 1

    print(f"\nAll {len(CASES)} cases passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
