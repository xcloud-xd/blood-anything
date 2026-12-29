# hello_cli (Python fixture)

Tiny source fixture for **blood-anything** (clone/adaptation of `rust-anything` for the Blood language).

## Purpose

- Smallest end-to-end port target (M1 direction): Python CLI/module -> Blood.
- Used by characterization cases (`cases/`) to record expected behavior before porting.

## Files

- `hello.py` - minimal CLI: `python hello.py [name]` prints `Hello, <name>!` (default `world`).

## Expected behavior (baseline)

- `python hello.py` -> exit 0, stdout `Hello, world!`
- `python hello.py Alice` -> exit 0, stdout `Hello, Alice!`
