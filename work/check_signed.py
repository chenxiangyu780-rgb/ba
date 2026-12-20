"""Read-only Cherri import and local comparison with the known Douyin workflow.

Usage: python work/check_signed.py work/installed.shortcut
       python work/check_signed.py work/installed.shortcut --reference work/DouyinSave_unsigned.shortcut

Does not run the workflow, sign it, alter its contents, or validate Apple's trust
chain. The operating system performs the signature trust check during import.
"""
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


def check(source: str, log: str) -> list[str]:
    lines = canonical(source)
    data = "\n".join(lines)
    calls = re.findall(r"(?m)^(?:const\s+\w+\s*=\s*)?(\w+)\(", data)
    domains = sorted(set(re.findall(r'https?://([a-zA-Z0-9.-]+)(?=[/?#" \t]|$)', data)))
    debug = [ln for ln in log.splitlines() if ln.startswith("parameters map[")]
    requests = [ln for ln in debug if "WFURL:map[" in ln]
    methods = []
    for req in requests:
        m = re.search(r"\bWFHTTPMethod:([A-Za-z]+)", req)
        methods.append(m[1] if m else "GET(default)")
    print("Cherri calls:", ", ".join(calls) or "(empty)")
    print("HTTP:", ", ".join(methods) or "(none)", "| Literal hosts:", ", ".join(domains) or "(none)")
    for action, count in (("getClipboard", 1), ("matchText", 2), ("downloadURL", 2),
                          ("getMatchGroup", 1), ("savePhoto", 1)):
        need(calls.count(action) == count, f"Expected {count} x {action}")
    need(len(methods) == 2 and all(m in ("GET", "GET(default)") for m in methods),
         "Not exactly two GET requests")
    need(set(domains) == ALLOW, "Unexpected literal origin")
    need("User-Agent" in requests[0] and "iPhone" in requests[0], "Missing mobile web user agent")
    need("v[.]douyin[.]com/" in data and "(?:ies)?douyin[.]com/" in data,
         "Missing Douyin link restriction")
    need("https://www.iesdouyin.com/share/video/$1/" in data, "Bad share URL")
    need("play_addr" in data and "uri" in data, "Missing video extraction fields")
    need("https://www.iesdouyin.com/aweme/v1/play/?video_id={vid}&ratio=720p&line=0" in data,
         "Incorrect video endpoint")
    need("savePhoto(movie)" in lines, "Downloaded item not linked to Photos")
    print("Share link pattern allows v.douyin.com and the approved douyin.com / iesdouyin.com variants.")
    return lines


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("shortcut", type=Path)
    cli.add_argument("--reference", type=Path, help="known local unsigned plist for exact comparison")
    cli.add_argument("--test-unsigned", action="store_true", help="test only on a local unsigned plist")
    cli.add_argument("--show", action="store_true", help="print Cherri's imported code")
    args = cli.parse_args()
    inp = args.shortcut.resolve(strict=True)
    need(inp.is_relative_to(HERE) and inp.suffix == ".shortcut", "Input must be a .shortcut under work/")
    need(0 < inp.stat().st_size <= 3_000_000, "Unexpected input size")
    payload = inp.read_bytes()
    if args.test_unsigned:
        need(payload.startswith((b"bplist00", b"<?xml")), "Expected unsigned plist for local test")
        fmt = "UNSIGNED TEST ONLY"
    else:
        need(payload.startswith(b"AEA1"), "Not a signed .shortcut container (missing AEA1)")
        fmt = "AEA1 container"
    print(fmt, len(payload), "bytes", hashlib.sha256(payload).hexdigest())
    imported, log = import_local(payload)
    print("Cherri imported the file successfully.")
    if args.show:
        print(imported)
    lines = check(imported, log)
    refs = ([args.reference] if args.reference else
            [HERE / "DouyinSave_unsigned.shortcut", HERE / "抖音视频保存-待签名.shortcut"])
    comparison = None
    for ref in refs:
        if not ref.is_file():
            continue
        need(ref.resolve().is_relative_to(HERE), "Reference must be under work/")
        trusted = ref.read_bytes()
        expected = canonical(import_local(trusted)[0])
        if expected == lines:
            n = len(plistlib.loads(trusted)["WFWorkflowActions"])
            print(f"PASS: imported code matches {ref.name} ({n} reference actions).")
            print("Content comparison only. Apple signature trust and iOS runtime not verified.")
            return
        if comparison is None:
            comparison = list(difflib.unified_diff(expected, lines, "reference", "candidate", n=1))
    if comparison:
        print("\n".join(comparison[:24]))
    raise ValueError("No matching local reference. Do not distribute before manual review.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError, plistlib.InvalidFileException) as error:
        print("FAIL:", error)
        sys.exit(1)
