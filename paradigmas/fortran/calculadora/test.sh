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

# Run nine operation cases with input generated only in temp dir
INPUT_FILE="$TEMP_DIR/input.txt"

for op in 1 2 3 4 5 6 7 8 9; do
    echo "Operacao: $op"

    # Generate input file inside temp directory (original case: op, 2 3, 0)
    printf '%s\n' "$op" '2 3' '0' > "$INPUT_FILE" || exit 1

    # Print label separately from stdin
    printf '%s\n' 'Numeros:'

    # Run compiled program with input from temp dir, propagate failure
    "$COMPILED" < "$INPUT_FILE" || exit 1
    printf '\n\n\n'
done
