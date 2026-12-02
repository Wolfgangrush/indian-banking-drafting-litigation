"""Cross-platform Markdown-to-DOCX output-pairing entrypoint.

Converts a Markdown output artifact to a paired .docx using pandoc with the
shipped reference.docx and the post-pandoc fix_docx_tables.py script.
Works on Windows, macOS, and Linux, and resolves paths relative to the plugin
directory when CLAUDE_PLUGIN_ROOT is unset (e.g., Gemini CLI or local shells).

Usage:
    python3 pair_md_to_docx.py <input.md> [<reference.docx>] [<output.docx>]
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path


def resolve_plugin_root() -> Path:
    """Resolve the plugin root from CLAUDE_PLUGIN_ROOT or relative to this file."""
    env_root = os.environ.get("CLAUDE_PLUGIN_ROOT", "").strip()
    if env_root:
        candidate = Path(env_root)
        if candidate.is_dir():
            return candidate
    return Path(__file__).resolve().parents[2]


def resolve_reference_docx(explicit_ref: str | Path | None = None) -> Path:
    """Resolve the reference.docx path, defaulting to the shipped template."""
    if explicit_ref:
        return Path(explicit_ref)
    local_ref = Path(__file__).resolve().parent / "reference.docx"
    if local_ref.is_file():
        return local_ref
    return resolve_plugin_root() / "skills" / "_banking_drafting_base" / "reference.docx"


def pair_md_to_docx(
    input_md: str | Path,
    ref_docx: str | Path | None = None,
    output_docx: str | Path | None = None,
) -> Path:
    """Render input_md to output_docx via pandoc and apply fix_docx_tables.py."""
    input_path = Path(input_md)
    ref_path = resolve_reference_docx(ref_docx)
    out_path = Path(output_docx) if output_docx else input_path.with_suffix(".docx")

    if not ref_path.is_file():
        raise FileNotFoundError(f"reference.docx not found at {ref_path}")
    if not input_path.is_file():
        raise FileNotFoundError(f"input markdown not found at {input_path}")
    if shutil.which("pandoc") is None:
        raise FileNotFoundError(
            "pandoc executable not found on PATH; install pandoc to render .docx files"
        )

    subprocess.run(
        [
            "pandoc",
            str(input_path),
            "-o",
            str(out_path),
            f"--reference-doc={ref_path}",
            "--from=markdown+pipe_tables+raw_tex",
        ],
        check=True,
    )

    fix_script = Path(__file__).resolve().parent / "fix_docx_tables.py"
    if fix_script.is_file():
        subprocess.run([sys.executable, str(fix_script), str(out_path)], check=True)

    return out_path


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Markdown-to-DOCX pairing."""
    args = sys.argv[1:] if argv is None else argv
    if not args or not args[0].strip():
        print(
            "Usage: pair_md_to_docx.py <input.md> [<reference.docx>] [<output.docx>]",
            file=sys.stderr,
        )
        return 1

    input_md = args[0]
    ref_docx = args[1] if len(args) >= 2 and args[1].strip() else None
    output_docx = args[2] if len(args) >= 3 and args[2].strip() else None

    try:
        out_path = pair_md_to_docx(input_md, ref_docx=ref_docx, output_docx=output_docx)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as exc:
        print(
            f"ERROR: conversion command failed with exit code {exc.returncode}",
            file=sys.stderr,
        )
        return exc.returncode or 1

    print(f"OK · paired {input_md} → {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
