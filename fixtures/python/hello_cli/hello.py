#!/usr/bin/env python3
"""Tiny Python CLI fixture for blood-anything porting pipeline.

Source fixture to be ported to Blood (clone/adaptation of rust-anything flow).
"""


def greet(name: str) -> str:
    return f"Hello, {name}!"


def main(argv: list[str] | None = None) -> int:
    import sys

    args = sys.argv[1:] if argv is None else argv
    name = args[0] if args else "world"
    print(greet(name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
