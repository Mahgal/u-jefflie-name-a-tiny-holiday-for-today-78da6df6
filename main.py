"""Entry program for u-jefflie-name-a-tiny-holiday-for-today-78da6df6.

Writes the tiny invented holiday (name plus one-line celebration,
at most 140 characters) to entry.txt under MAKEFUN_OUTPUT_DIR
(default /output). Deterministic, standard library only, no
network.
"""
import hashlib
import os
import sys

# National Almost Day honours the nearly-finished thing that
# everyone, without exception, has. The ritual is tiny and
# doable today: one sock on the
# project, declared ceremonially complete. Charm over grandeur.
# Revised once: "one sock" replaced "a ribbon" -- a sock is
# funnier, and everyone has a spare.
LINE = (
    "National Almost Day: celebrate the thing you nearly finished "
    "by putting one sock on it and calling it ceremonially complete."
)
LIMIT = 140


def entry_line() -> str:
    line = LINE.strip()
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    return line


def digest(line: str) -> str:
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def audit(line: str) -> dict:
    """Small deterministic audit of the entry's shape."""
    words = line.split()
    return {
        "chars": len(line),
        "words": len(words),
        "longest_word": max(len(w.strip(".,;")) for w in words),
        "has_digit": any(ch.isdigit() for ch in line),
        "digest": digest(line),
    }


def main(argv: list[str]) -> int:
    line = entry_line()
    if "--selftest" in argv:
        again = entry_line()
        assert again == line and digest(again) == digest(line)
        report = audit(line)
        assert report["chars"] == len(line)
        print(f"selftest ok: {len(line)}/{LIMIT} chars, digest {digest(line)}")
        return 0
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
