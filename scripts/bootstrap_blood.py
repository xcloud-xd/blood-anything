#!/usr/bin/env python3
"""Pinned Blood toolchain bootstrap/verify (D3).

Verifies SHA256 of the pinned v0.0.26 release asset before extracting and
running `blood --version`. No fake install: missing asset/network = exit 2
BLOCKED; checksum mismatch = exit 1.

Usage:
  python scripts/bootstrap_blood.py --print-pin --json
  python scripts/bootstrap_blood.py --platform windows-x86_64 --asset blood-0.0.26-windows-x86_64.zip --dest .tools/blood
  python scripts/bootstrap_blood.py --download --dest .tools/blood
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

PIN = {
    "version": "0.0.26",
    "tag": "v0.0.26",
    "commit": "5e39bf1df33b6f948a10ad29dc8060682bf0233d",
    "assets": {
        "windows-x86_64": {
            "filename": "blood-0.0.26-windows-x86_64.zip",
            "sha256": "99ce754484151e748bb0a02d67c5e2889c25ba56f1b1a805a28bc4d96d3f3cbb",
            "url": "https://github.com/anomalyco/blood/releases/download/v0.0.26/blood-0.0.26-windows-x86_64.zip",
        },
        "linux-x86_64": {
            "filename": "blood-0.0.26-linux-x86_64.tar.gz",
            "sha256": "48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6",
            "url": "https://github.com/anomalyco/blood/releases/download/v0.0.26/blood-0.0.26-linux-x86_64.tar.gz",
        },
        "linux-arm64": {
            "filename": "blood-0.0.26-linux-arm64.tar.gz",
            "sha256": "5dfb7513c951b806aa32caf6c2bfedefd07e509571634624f5f27062ad219870",
            "url": "https://github.com/anomalyco/blood/releases/download/v0.0.26/blood-0.0.26-linux-arm64.tar.gz",
        },
        "macos-arm64": {
            "filename": "blood-0.0.26-macos-arm64.tar.gz",
            "sha256": "d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028",
            "url": "https://github.com/anomalyco/blood/releases/download/v0.0.26/blood-0.0.26-macos-arm64.tar.gz",
        },
    },
}


def detect_platform() -> str:
    sysname = platform.system().lower()
    machine = platform.machine().lower()
    if sysname == "windows" and machine in {"amd64", "x86_64"}:
        return "windows-x86_64"
    if sysname == "linux" and machine in {"x86_64", "amd64"}:
        return "linux-x86_64"
    if sysname == "linux" and machine in {"aarch64", "arm64"}:
        return "linux-arm64"
    if sysname == "darwin" and machine in {"arm64", "aarch64"}:
        return "macos-arm64"
    raise SystemExit(
        f"BLOCKED: no pinned asset for this platform ({sysname}/{machine}); "
        "see scripts/bootstrap_blood.py PIN.assets"
    )


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_extract(archive: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    if archive.name.endswith(".zip"):
        with zipfile.ZipFile(archive) as zf:
            root = dest.resolve()
            for member in zf.namelist():
                target = (dest / member).resolve()
                if root not in target.parents and target != root:
                    raise ValueError(f"unsafe archive member: {member}")
            zf.extractall(dest)
    elif archive.name.endswith((".tar.gz", ".tgz")):
        with tarfile.open(archive, "r:gz") as tf:
            tf.extractall(dest, filter="data")
    else:
        raise ValueError(f"unsupported archive type: {archive.name}")


def find_blood_bin(dest: Path) -> Path | None:
    for name in ("blood.exe", "blood"):
        for p in dest.rglob(name):
            if p.is_file():
                return p
    return None


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--print-pin",
        action="store_true",
        help="Print pinned version/checksums and exit.",
    )
    ap.add_argument("--json", action="store_true", help="JSON output for --print-pin.")
    ap.add_argument(
        "--platform",
        default=None,
        help="windows-x86_64|linux-x86_64|linux-arm64|macos-arm64",
    )
    ap.add_argument("--asset", help="Local pinned archive to verify/extract.")
    ap.add_argument(
        "--download", action="store_true", help="Download pinned asset for --platform."
    )
    ap.add_argument(
        "--dest", default=".tools/blood", help="Extract dir (default: .tools/blood)."
    )
    args = ap.parse_args(argv)

    if args.print_pin:
        if args.json:
            print(json.dumps(PIN, indent=2))
        else:
            print(
                f"version: {PIN['version']} tag: {PIN['tag']} commit: {PIN['commit']}"
            )
            for key, a in PIN["assets"].items():
                print(f"{key}: {a['filename']} sha256={a['sha256']}")
        return 0

    plat = args.platform or detect_platform()
    if plat not in PIN["assets"]:
        print(f"BLOCKED: unknown platform {plat}; known: {', '.join(PIN['assets'])}")
        return 2
    meta = PIN["assets"][plat]
    dest = Path(args.dest)

    asset_path: Path | None = Path(args.asset) if args.asset else None
    if asset_path is not None and not asset_path.is_file():
        print(f"BLOCKED: asset not found: {asset_path}")
        print(f"next: provide pinned asset {meta['filename']} or use --download")
        return 2
    if asset_path is None:
        if not args.download:
            print(f"BLOCKED: no --asset given for platform {plat}")
            print(
                f"next: python scripts/bootstrap_blood.py --platform {plat} --asset <{meta['filename']}> --dest {dest}"
            )
            return 2
        dest.mkdir(parents=True, exist_ok=True)
        asset_path = dest / meta["filename"]
        print(f"downloading: {meta['url']}")
        try:
            urllib.request.urlretrieve(meta["url"], asset_path)
        except Exception as e:  # noqa: BLE001 - report blocked honestly
            print(f"BLOCKED: download failed: {e}")
            return 2

    actual = sha256_file(asset_path)
    if actual.lower() != meta["sha256"].lower():
        print(f"error: checksum mismatch for {asset_path.name}")
        print(f"expected: {meta['sha256']}")
        print(f"actual:   {actual}")
        return 1
    print(f"checksum OK: {asset_path.name} sha256={actual}")

    try:
        safe_extract(asset_path, dest)
    except Exception as e:  # noqa: BLE001
        print(f"error: extract failed: {e}")
        return 1

    bin_path = find_blood_bin(dest)
    if not bin_path:
        print(f"error: blood binary not found under {dest}")
        return 1
    print(f"blood_bin: {bin_path}")
    try:
        p = subprocess.run(
            [str(bin_path), "--version"],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except Exception as e:  # noqa: BLE001
        print(f"BLOCKED: could not run {bin_path}: {e}")
        return 2
    sys.stdout.write(p.stdout)
    sys.stderr.write(p.stderr)
    print(f"exit_code: {p.returncode}")
    if p.returncode != 0:
        print("BLOCKED: blood --version failed")
        return 2
    print(f"status: OK (pinned {PIN['version']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
