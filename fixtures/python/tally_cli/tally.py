#!/usr/bin/env python3
"""Tally fixture: ordered Map + int parse error path (W2 traps)."""


def tally(values: list[int]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for v in values:
        key = "even" if v % 2 == 0 else "odd"
        counts[key] = counts.get(key, 0) + 1
    return counts


def main(argv: list[str] | None = None) -> int:
    import sys

    args = sys.argv[1:] if argv is None else argv
    if not args:
        args = ["1", "2", "2", "3"]
    values = []
    for raw in args:
        try:
            values.append(int(raw))
        except ValueError:
            print(f"error: invalid int: {raw}", file=sys.stderr)
            return 2
    counts = tally(values)
    print(" ".join(f"{k}={v}" for k, v in counts.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
