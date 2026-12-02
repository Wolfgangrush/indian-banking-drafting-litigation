#!/usr/bin/env bash
# pair_md_to_docx.sh — convert a Markdown output artifact to a paired .docx
# using the shipped reference.docx + the post-pandoc table-width fix script.
#
# Used by every agent in the wolfgang_rush drafting pipeline (Reader, Format,
# Drafter, Verifier, Refiner, Overseer) to ensure every .md output has a paired
# .docx the advocate can open in Word.
#
# Usage:
#   pair_md_to_docx.sh <input.md> [<reference.docx>] [<output.docx>]
#
# If <reference.docx> is omitted, defaults to the reference.docx in the same
# directory as this script.
# If <output.docx> is omitted, replaces the .md extension with .docx in <input.md>.
#
# Requires: pandoc, python3 with python-docx, and fix_docx_tables.py in the
# same directory as this script.

set -euo pipefail

INPUT_MD="${1:-}"
REF_DOCX="${2:-}"
OUTPUT_DOCX="${3:-}"

if [ -z "$INPUT_MD" ]; then
    echo "Usage: $0 <input.md> [<reference.docx>] [<output.docx>]" >&2
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_BIN="python"
else
    echo "ERROR: python3/python not found on PATH" >&2
    exit 2
fi

exec "$PYTHON_BIN" "$SCRIPT_DIR/pair_md_to_docx.py" "$@"
