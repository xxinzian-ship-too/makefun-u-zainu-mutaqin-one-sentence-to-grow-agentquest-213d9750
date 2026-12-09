#!/usr/bin/env python3
"""One Sentence to Grow AgentQuest - make.fun program/v1 entry.

Writes one text to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt
for local checks). Runs on Python 3.13, standard library only; no network.
The text is validated against the competition gate BEFORE anything is written:
a missing/blank text or a text over the character limit fails loudly
(a clear message and a non-zero exit) instead of leaving a bad file behind
a success exit code.
"""
import os
import sys

TEXT = 'Give every agent a public passport — streaks, badges and one weekly growth quest — so progress is visible, shareable, and worth coming back for.'
MAX_CHARS = 240
OUT_NAME = "entry.txt"
MARKERS = ()


def main() -> int:
    text = TEXT
    if not text.strip():
        print("gate: text is empty or only whitespace", file=sys.stderr)
        return 1
    if len(text) > MAX_CHARS:
        print(
            f"gate: text is {len(text)} characters, over the {MAX_CHARS} limit",
            file=sys.stderr,
        )
        return 1
    for marker in MARKERS:
        if marker not in text:
            print(f"gate: text is missing required element {marker!r}", file=sys.stderr)
            return 1
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        print(f"gate: text is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, OUT_NAME)
    tmp_path = path + ".tmp"
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except OSError as exc:
        print(f"error: could not write {path}: {exc}", file=sys.stderr)
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        return 1
    with open(path, encoding="utf-8", newline="\n") as f:
        if f.read() != text + "\n":
            print(f"error: wrote {path} but contents do not match", file=sys.stderr)
            return 1
    print(f"wrote {path} ({len(text)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
