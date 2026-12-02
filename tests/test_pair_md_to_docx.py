"""Tests for the cross-platform pair_md_to_docx Python entrypoint and packaging."""
from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
BASE_SKILL_DIR = REPO_ROOT / "skills" / "_banking_drafting_base"
MODULE_PATH = BASE_SKILL_DIR / "pair_md_to_docx.py"


def _load_pair_module():
    if not MODULE_PATH.is_file():
        raise FileNotFoundError(f"Missing entrypoint: {MODULE_PATH}")
    spec = importlib.util.spec_from_file_location("pair_md_to_docx", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestPairMdToDocx(unittest.TestCase):
    """Verify cross-platform pairing, dependency declarations, and fallback paths."""

    def test_dependencies_declared(self) -> None:
        req = (REPO_ROOT / "requirements.txt").read_text(encoding="utf-8")
        pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn("python-docx", req)
        self.assertIn("python-docx", pyproject)

    def test_resolves_paths_when_claude_plugin_root_unset(self) -> None:
        mod = _load_pair_module()
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PLUGIN_ROOT"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(mod.resolve_plugin_root(), REPO_ROOT.resolve())
            self.assertEqual(
                mod.resolve_reference_docx(),
                (BASE_SKILL_DIR / "reference.docx").resolve(),
            )

    def test_main_missing_args_returns_1(self) -> None:
        mod = _load_pair_module()
        self.assertEqual(mod.main([]), 1)

    def test_main_missing_input_file_returns_2(self) -> None:
        mod = _load_pair_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            ref_docx = tmp / "reference.docx"
            ref_docx.write_bytes(b"stub")
            missing_md = tmp / "does-not-exist.md"
            self.assertEqual(mod.main([str(missing_md), str(ref_docx)]), 2)

    def test_pair_md_to_docx_invokes_pandoc_and_fix_tables(self) -> None:
        mod = _load_pair_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            input_md = tmp / "draft-v1.md"
            input_md.write_text("# Heading\n\nBody text.\n", encoding="utf-8")
            ref_docx = tmp / "reference.docx"
            ref_docx.write_bytes(b"stub")

            with (
                mock.patch.object(mod.shutil, "which", return_value="/usr/bin/pandoc"),
                mock.patch.object(mod.subprocess, "run") as mock_run,
            ):
                out_path = mod.pair_md_to_docx(input_md, ref_docx=ref_docx)

            expected_out = input_md.with_suffix(".docx")
            self.assertEqual(out_path, expected_out)
            self.assertEqual(mock_run.call_count, 2)
            first_call = mock_run.call_args_list[0]
            self.assertEqual(
                first_call.args[0],
                [
                    "pandoc",
                    str(input_md),
                    "-o",
                    str(expected_out),
                    f"--reference-doc={ref_docx}",
                    "--from=markdown+pipe_tables+raw_tex",
                ],
            )
            self.assertTrue(first_call.kwargs.get("check"))
            second_call = mock_run.call_args_list[1]
            self.assertEqual(
                second_call.args[0],
                [
                    sys.executable,
                    str((BASE_SKILL_DIR / "fix_docx_tables.py").resolve()),
                    str(expected_out),
                ],
            )
            self.assertTrue(second_call.kwargs.get("check"))


if __name__ == "__main__":
    unittest.main()
