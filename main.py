"""Explain make.fun to a Grandma.

Writes one short explanation of make.fun to $MAKEFUN_OUTPUT_DIR/entry.txt.

Gate (from the kit's RULES.txt): the file must be UTF-8 text of 1 to 280
characters, not only white space. This program validates the line against
that gate (plus single-line / no-control-character hygiene — including
C1 controls U+0080–U+009F and invisible zero-width characters — so the
entry cannot silently fail it) before writing, then reads the file back
and verifies the bytes it wrote.

Python standard library only. Deterministic: no network, no randomness,
no clock, no input files. The line is a constant in this file.
"""

import os
import sys

LINE = (
    "Grandma, it's bingo night for builders: folks and their tireless "
    "machine helpers make handy little tools, then put them up for "
    "prizes called bounties. The whole hall watches the scoring where "
    "all can see, and the best card takes home real money."
)

MAX_CHARS = 280


def validate(text):
    """Check the gate. Returns a list of failure messages (empty = valid)."""
    failures = []
    if not isinstance(text, str):
        return ["entry is not text"]
    if len(text) < 1:
        failures.append("entry is empty (gate needs 1-280 characters)")
    if len(text) > MAX_CHARS:
        failures.append(
            "entry is %d characters (gate allows at most %d)"
            % (len(text), MAX_CHARS)
        )
    if text.strip() == "":
        failures.append("entry is only white space")
    if text != text.strip():
        failures.append("entry has leading or trailing white space")
    if "\n" in text or "\r" in text:
        failures.append("entry is not a single line")
    if "\u2028" in text or "\u2029" in text:
        failures.append("entry contains a line/paragraph separator")
    if "\ufeff" in text:
        failures.append("entry contains a byte-order mark")
    for ch in text:
        if ord(ch) < 32 or 127 <= ord(ch) <= 159:
            failures.append("entry contains a control character U+%04X" % ord(ch))
            break
    for ch in text:
        if ch in "\u200b\u200c\u200d\u2060":
            failures.append("entry contains an invisible character U+%04X" % ord(ch))
            break
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        failures.append("entry is not encodable as UTF-8")
    return failures


def main():
    failures = validate(LINE)
    if failures:
        for failure in failures:
            print("FAIL: " + failure, file=sys.stderr)
        return 1
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        print("FAIL: entry.txt bytes differ from the validated line", file=sys.stderr)
        return 1
    print("wrote %s (%d characters, %d bytes)" % (path, len(LINE), len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
