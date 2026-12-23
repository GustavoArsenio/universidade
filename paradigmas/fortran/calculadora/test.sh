#!/bin/sh

# Portable path to the Fortran source file
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SOURCE_FILE="$SCRIPT_DIR/calculadora_seletiva.f90"

# Create a private temporary directory
TEMP_DIR=$(mktemp -d) || {
    echo "ERROR: Failed to create temporary directory" >&2
    exit 1
}

# Cleanup function that only removes the exact temp dir created by this invocation
cleanup() {
    rm -rf "$TEMP_DIR"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# Compile inside the temp directory
COMPILED="$TEMP_DIR/my_program"
gfortran "$SOURCE_FILE" -o "$COMPILED" || {
    echo "ERROR: Compilation failed" >&2
    exit 1
}

# Run Python integration verifier with the temporary binary path
python3 "$SCRIPT_DIR/test_calculadora.py" "$COMPILED"
exit $?
