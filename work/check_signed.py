"""Cherri helpers for test4.py."""
from __future__ import annotations

import argparse
import difflib
import hashlib
from pathlib import Path
import plistlib
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CHERRI = HERE / "compiler" / "cherri.exe"
EXE_SHA = "1774b3d9a581a738f7e408402e48ade0f64baa253b3a53fb63ed94b3d6823c4e"
ALLOW = {"www.iesdouyin.com"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def import_local(payload: bytes) -> tuple[str, str]:
    """Use Cherri's supported file importer. Never feed the supplied name to its CLI."""
    need(hashlib.sha256(CHERRI.read_bytes()).hexdigest() == EXE_SHA, "Unexpected local Cherri binary")
    with tempfile.TemporaryDirectory(prefix="check-local-", dir=HERE) as tmp:
        root = Path(tmp)
        (root / "check.shortcut").write_bytes(payload)
        result = subprocess.run(
            [str(CHERRI), "--import=check.shortcut", "--debug", "--no-toolkit", "--no-ansi"],
            cwd=root, stdin=subprocess.DEVNULL, capture_output=True,
            timeout=30, encoding="utf-8", errors="replace", shell=False,
        )
        output = root / "check.cherri"
        need(result.returncode == 0 and output.is_file(),
             f"Cherri import failed (code {result.returncode}): "
             + (result.stderr or result.stdout)[-320:])
        return output.read_text(encoding="utf-8"), result.stdout


def canonical(source: str) -> list[str]:
    # Include order and icon/name metadata can differ across platforms. Keep
    # executable lines, exact patterns, control flow, headers and message text.
    return [s.strip() for s in source.splitlines()
            if s.strip() and not s.lstrip().startswith(("//", "#include ", "#define "))]
