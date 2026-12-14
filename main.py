"""Entry program for u-jefflie-name-a-tiny-holiday-for-today-78da6df6.

Writes the tiny invented holiday -- a name plus a one-line
celebration, at most 140 characters -- to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic, standard
library only, no network, no randomness, no clock reads.

How the holiday is built:

* National Almost Day honours the nearly-finished thing
  that everyone, without exception, has. A holiday nobody
  qualifies for is a poster; this one has universal
  eligibility, which is what makes it feel real.
* The ritual must be doable today, with objects already in
  the house, in under a minute. Putting one sock on the
  project qualifies on all three counts and photographs
  well, which matters for a holiday invented in one line.
* "Ceremonially complete" is the official language doing
  the comedy: the sock is absurd, the declaration is not,
  and the gap between them is the celebration.
* Revised once before this rewrite: "one sock" replaced
  "a ribbon", because a sock is funnier and everyone has
  a spare. Ribbons imply planning; socks imply today.
* Gate is 140 characters. Name, colon, ritual, declaration
  all fit, and nothing is trimmed at runtime, ever.
"""
import hashlib
import json
import os
import sys

LINE = (
    "National Almost Day: celebrate the thing you nearly finished "
    "by putting one sock on it and calling it ceremonially complete."
)
LIMIT = 140
EXPECTED_ANCHORS = ("National Almost Day", "nearly finished", "one sock")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """One colon separates the holiday from its ritual."""
    return {
        "colons": line.count(":"),
        "commas": line.count(","),
        "periods": line.count("."),
        "exclamations": line.count("!"),
        "ends_with_period": line.endswith("."),
    }


def holiday_profile(line: str) -> dict:
    """Name on the left of the colon, celebration on the right."""
    name, _, ritual = line.partition(":")
    return {
        "holiday_name": name.strip(),
        "ritual": ritual.strip().rstrip("."),
        "ritual_chars": len(ritual.strip()),
    }


def anchor_check(line: str) -> dict:
    """Name, eligibility, and sock must all survive any edit."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "has_digit": any(ch.isdigit() for ch in line),
        "is_ascii": line.isascii(),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(holiday_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a holiday anchor went missing"
    assert report_a["colons"] == 1, "one holiday, one ritual"
    # Revision pass: pin the holiday's name exactly, so a future
    # rename has to be a deliberate act, not a drive-by edit.
    assert report_a["holiday_name"] == "National Almost Day"
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
