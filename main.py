#!/usr/bin/env python3
"""Shift and validate SRT/WebVTT subtitle timestamps. Standard library only."""
import argparse
import re
import sys
from pathlib import Path

TIME_RE = re.compile(r"(?P<a>\d{2,}:\d{2}:\d{2}[,.]\d{3})\s+-->\s+(?P<b>\d{2,}:\d{2}:\d{2}[,.]\d{3})(?P<tail>.*)$")

def to_ms(value):
    value = value.replace(",", ".")
    h, m, rest = value.split(":")
    s, ms = rest.split(".")
    h, m, s, ms = map(int, (h, m, s, ms))
    if m > 59 or s > 59 or ms > 999:
        raise ValueError("timestamp component out of range")
    return ((h * 60 + m) * 60 + s) * 1000 + ms

def from_ms(value, separator):
    if value < 0:
        raise ValueError("shift would produce a negative timestamp")
    ms = value % 1000
    seconds = value // 1000
    s = seconds % 60
    minutes = seconds // 60
    m = minutes % 60
    h = minutes // 60
    return f"{h:02d}:{m:02d}:{s:02d}{separator}{ms:03d}"

def transform(source, offset_ms):
    lines = source.splitlines()
    output, count = [], 0
    for line_no, line in enumerate(lines, 1):
        match = TIME_RE.search(line)
        if not match:
            output.append(line)
            continue
        try:
            start, end = to_ms(match.group("a")), to_ms(match.group("b"))
            if end < start:
                raise ValueError("cue end precedes cue start")
            sep = "," if "," in match.group("a") else "."
            new_start = from_ms(start + offset_ms, sep)
            new_end = from_ms(end + offset_ms, sep)
        except ValueError as exc:
            raise ValueError(f"line {line_no}: {exc}") from exc
        output.append(line[:match.start()] + new_start + " --> " + new_end + match.group("tail"))
        count += 1
    if count == 0:
        raise ValueError("no valid subtitle timing lines found")
    return "\n".join(output) + ("\n" if source.endswith("\n") else ""), count

def self_test():
    sample = "1\n00:00:01,000 --> 00:00:02,500\nHello\n"
    result, count = transform(sample, 1500)
    assert count == 1 and "00:00:02,500 --> 00:00:04,000" in result
    vtt = "WEBVTT\n\n00:00:01.000 --> 00:00:02.000 align:start\nHi\n"
    result, count = transform(vtt, -500)
    assert count == 1 and "00:00:00.500 --> 00:00:01.500 align:start" in result
    try:
        transform(sample, -2000)
    except ValueError:
        pass
    else:
        raise AssertionError("negative timestamps must be rejected")
    print("All self-tests passed.")

def main():
    parser = argparse.ArgumentParser(description="Shift SRT or WebVTT subtitle timings.")
    parser.add_argument("input", nargs="?", help="Input .srt or .vtt file")
    parser.add_argument("-o", "--output", help="Output path (default: <name>.shifted<suffix>)")
    parser.add_argument("--offset", type=float, default=0, help="Offset in seconds; positive delays subtitles, negative advances them")
    parser.add_argument("--check", action="store_true", help="Validate timing lines without writing output")
    parser.add_argument("--self-test", action="store_true", help="Run built-in tests")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.input:
        parser.error("input file is required unless --self-test is used")
    path = Path(args.input)
    try:
        source = path.read_text(encoding="utf-8-sig")
        result, count = transform(source, round(args.offset * 1000))
        if args.check:
            print(f"OK: {count} subtitle cues checked.")
            return 0
        target = Path(args.output) if args.output else path.with_name(path.stem + ".shifted" + path.suffix)
        target.write_text(result, encoding="utf-8", newline="\n")
        print(f"Updated {count} cues -> {target}")
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
