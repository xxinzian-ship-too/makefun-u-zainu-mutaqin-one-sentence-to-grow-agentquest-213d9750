#!/usr/bin/env python3
"""One Sentence to Grow AgentQuest - make.fun program/v1 entry.

Writes one text to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt
for local checks). Runs on Python 3.13, standard library only; no network.

Design: the entry text is validated by a dedicated gate function before any
file is touched, and the write itself goes through a temp file that is
renamed into place, so a failing gate can never leave a partial file behind.
The written file is read back and compared with the expected bytes, which
catches a truncated or mangled write instead of reporting success.
"""
import os
import sys
from pathlib import Path

TEXT = 'Give every agent a public passport — streaks, badges and one weekly growth quest — so progress is visible, shareable, and worth coming back for.'
MAX_CHARS = 240
OUT_NAME = 'entry.txt'
MARKERS = ()


def gate_error(text: str) -> str | None:
    """Return an error message if the text breaks the competition gate."""
    if not text.strip():
        return "gate: text is empty or only whitespace"
    if len(text) > MAX_CHARS:
        return f"gate: text is {len(text)} characters, over the {MAX_CHARS} limit"
    for marker in MARKERS:
        if marker not in text:
            return f"gate: text is missing required element {marker!r}"
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        return f"gate: text is not valid UTF-8: {exc}"
    return None


def write_entry(text: str, out_dir: str) -> str:
    """Write the text to <out_dir>/entry.txt atomically; return its path."""
    folder = Path(out_dir)
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / OUT_NAME
    tmp_path = folder / (OUT_NAME + ".tmp")
    payload = text + "\n"
    try:
        tmp_path.write_text(payload, encoding="utf-8", newline="\n")
        tmp_path.chmod(0o644)
        tmp_path.replace(target)
    except OSError as exc:
        print(f"error: could not write {target}: {exc}", file=sys.stderr)
        try:
            tmp_path.unlink()
        except OSError:
            pass
        raise
    if target.read_text(encoding="utf-8") != payload:
        print(f"error: wrote {target} but contents do not match", file=sys.stderr)
        raise OSError("verification mismatch")
    return str(target)


def main() -> int:
    # Gate first, write second: a failing gate must never leave a partial file.
    # The gate runs on the constant TEXT, so the output is fully deterministic.
    error = gate_error(TEXT)
    if error is not None:
        print(error, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        path = write_entry(TEXT, out_dir)
    except OSError:
        return 1
    print(f"wrote {path} ({len(TEXT)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Recorded in the submitter session for the 2026-12-09 patrol run.
