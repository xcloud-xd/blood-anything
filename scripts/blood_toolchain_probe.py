#!/usr/bin/env python3
"""Probe for Blood toolchain and print pinned-version guidance (no fake install).

Evidence-only: reports what is found/missing.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys

from bootstrap_blood import PIN

PINNED_VERSION = PIN["version"]
PINNED_RELEASE = f"https://github.com/anomalyco/blood/releases/tag/{PIN['tag']}"
PINNED_WINDOWS_SHA256 = PIN["assets"]["windows-x86_64"]["sha256"]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--blood", default="blood")
    args = ap.parse_args(argv)

    path = shutil.which(args.blood)
    print(f"pinned_version: {PINNED_VERSION}")
    print(f"pinned_release: {PINNED_RELEASE}")
    for key, asset in PIN["assets"].items():
        print(f"pinned_{key.replace('-', '_')}_sha256: {asset['sha256']}")
    print(f"blood_arg: {args.blood}")
    print(f"blood_found: {path or 'NOT FOUND'}")
    if not path:
        print("status: BLOCKED (blood not found)")
        print(
            "next: download pinned release asset, verify SHA256, then rerun with --blood <path>"
        )
        return 2

    p = subprocess.run([path, "--version"], capture_output=True, text=True, check=False)
    sys.stdout.write(p.stdout)
    sys.stderr.write(p.stderr)
    print(f"exit_code: {p.returncode}")
    if p.returncode != 0:
        print("status: BLOCKED (blood --version failed)")
        return 2
    print("status: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
