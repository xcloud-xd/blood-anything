#!/usr/bin/env python3
"""Integer floor-division fixture (W2 trap: Python floors, Blood truncates)."""


def calc(a: int, b: int = 2) -> tuple[int, int]:
    return a // b, a % b


def main(argv: list[str] | None = None) -> int:
    import sys

    args = sys.argv[1:] if argv is None else argv
    a = int(args[0]) if args else 7
    b = int(args[1]) if len(args) > 1 else 2
    q, r = calc(a, b)
    print(f"{q} {r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
