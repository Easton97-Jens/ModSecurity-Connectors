#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Read and validate the HAProxy HTX overlay version contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


CONTRACT_ROOT = Path(__file__).resolve().parent
DEFAULT_CONTRACT = CONTRACT_ROOT / "version-contract.json"


def _ascii_digits(value: str) -> bool:
    return bool(value) and all("0" <= character <= "9" for character in value)


def _valid_version(value: object) -> bool:
    return (
        isinstance(value, str)
        and len(value.split(".")) == 3
        and all(_ascii_digits(part) for part in value.split("."))
    )


def _valid_patch_name(value: object) -> bool:
    if not isinstance(value, str) or not value.endswith(".patch"):
        return False
    stem = value[:-len(".patch")]
    return bool(stem) and Path(value).name == value and all(
        "A" <= character <= "Z"
        or "a" <= character <= "z"
        or "0" <= character <= "9"
        or character in "._-"
        for character in stem
    )


def _valid_sha256(value: object) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all("0" <= character <= "9" or "a" <= character <= "f" for character in value)
    )


def _valid_native_source_name(value: object) -> bool:
    if not isinstance(value, str):
        return False
    parts = value.split("/")
    return len(parts) > 1 and parts[0] in {"src", "include"} and all(
        part not in {"", ".", ".."}
        and all(character.isascii() and (character.isalnum() or character in "._-") for character in part)
        for part in parts
    )


def _valid_native_hashes(value: object) -> bool:
    return (
        isinstance(value, dict)
        and set(value) == {"before", "after"}
        and _valid_sha256(value["before"])
        and _valid_sha256(value["after"])
        and value["before"] != value["after"]
    )


def _validate_native_patch(value: object) -> None:
    if not isinstance(value, dict) or set(value) != {"file", "sha256", "source_files"}:
        raise ValueError("native_source_patch must select a patch and source hashes")
    if not _valid_patch_name(value["file"]) or not _valid_sha256(value["sha256"]):
        raise ValueError("native source patch needs a safe filename and SHA-256 digest")
    sources = value["source_files"]
    if not isinstance(sources, dict) or not sources:
        raise ValueError("native source patch must pin its changed files")
    if not all(_valid_native_source_name(name) and _valid_native_hashes(hashes) for name, hashes in sources.items()):
        raise ValueError("native source patch contains an invalid path or source digest")


def _regular_bytes(path: Path) -> bytes:
    candidate = path.absolute()
    if candidate.is_symlink() or candidate.resolve(strict=True) != candidate:
        raise ValueError("native patch input must not resolve through a symlink")
    descriptor = os.open(candidate, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(descriptor, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("native patch input must be a regular file")
        return stream.read()


def _verify_native_sources(root: Path, sources: dict, state: str) -> None:
    for name, hashes in sources.items():
        actual = hashlib.sha256(_regular_bytes(root / name)).hexdigest()
        if actual != hashes[state]:
            raise ValueError(f"native source {state} digest mismatch: {name}")


def apply_native_source_patch(contract: dict, worktree: Path) -> None:
    specification = contract.get("native_source_patch")
    if specification is None:
        raise ValueError("this version contract does not select a native source patch")
    root = worktree.absolute()
    if root.is_symlink() or root.resolve(strict=True) != root or not root.is_dir():
        raise ValueError("native patch worktree must be a real directory")
    payload = _regular_bytes(CONTRACT_ROOT / specification["file"])
    if hashlib.sha256(payload).hexdigest() != specification["sha256"]:
        raise ValueError("native source patch digest mismatch")
    sources = specification["source_files"]
    headers = [line for line in payload.splitlines() if line.startswith((b"--- ", b"+++ "))]
    expected = sorted(sources)
    old = [line[6:].decode("ascii") for line in headers if line.startswith(b"--- a/")]
    new = [line[6:].decode("ascii") for line in headers if line.startswith(b"+++ b/")]
    if len(headers) != 2 * len(sources) or sorted(old) != expected or sorted(new) != expected:
        raise ValueError("native patch paths differ from the selected source contract")
    _verify_native_sources(root, sources, "before")
    command = ["patch", "-p1", "--fuzz=0", "--posix"]
    subprocess.run([*command, "--dry-run"], input=payload, cwd=root, check=True)
    subprocess.run(command, input=payload, cwd=root, check=True)
    _verify_native_sources(root, sources, "after")


def _read_contract(path: Path | None) -> object:
    requested = path or DEFAULT_CONTRACT
    root = CONTRACT_ROOT
    candidate = requested.absolute()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError("HAProxy HTX version contract is outside the allowed root") from exc
    if candidate.is_symlink():
        raise ValueError("HAProxy HTX version contract must not be a symlink")
    resolved = candidate.resolve(strict=True)
    if resolved != candidate:
        raise ValueError("HAProxy HTX version contract resolves through a symlink")
    if not resolved.is_file():
        raise ValueError("HAProxy HTX version contract must be a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(candidate, flags)
    except OSError as exc:
        raise ValueError(f"cannot open HAProxy HTX version contract: {exc}") from exc
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("HAProxy HTX version contract must be a regular file")
        with os.fdopen(descriptor, "r", encoding="utf-8") as stream:
            descriptor = -1
            return json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read HAProxy HTX version contract: {exc}") from exc
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def load_contract(path: Path | None = None) -> dict[str, object]:
    try:
        raw = _read_contract(path)
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read HAProxy HTX version contract: {exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError("HAProxy HTX version contract must be a JSON object")
    if raw.get("schema_version") != 1 or raw.get("component") != "haproxy-htx-overlay":
        raise ValueError("unsupported HAProxy HTX version-contract schema or component")
    version = raw.get("version")
    version_file = raw.get("source_version_file")
    patch = raw.get("makefile_patch")
    source_url = raw.get("source_url")
    sha256 = raw.get("sha256")
    if not _valid_version(version):
        raise ValueError("contract version must be a semantic numeric version")
    if version_file != "VERSION":
        raise ValueError("contract source_version_file must be VERSION")
    if not _valid_patch_name(patch):
        raise ValueError("contract makefile_patch must be a safe .patch filename")
    series = ".".join(version.split(".")[:2])
    expected_url = f"https://www.haproxy.org/download/{series}/src/haproxy-{version}.tar.gz"
    if source_url != expected_url:
        raise ValueError("contract source_url does not match the selected HAProxy version")
    if not _valid_sha256(sha256):
        raise ValueError("contract sha256 must be a SHA-256 digest")
    contract: dict[str, object] = {
        "schema_version": 1,
        "component": "haproxy-htx-overlay",
        "version": version,
        "source_url": source_url,
        "sha256": sha256,
        "source_version_file": version_file,
        "makefile_patch": patch,
    }
    if "native_source_patch" in raw:
        _validate_native_patch(raw["native_source_patch"])
        contract["native_source_patch"] = raw["native_source_patch"]
    return contract


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--field", choices=("version", "source_url", "sha256", "source_version_file", "makefile_patch"))
    operation.add_argument("--apply-native-source", type=Path, metavar="WORKTREE")
    parser.add_argument("--contract", type=Path)
    args = parser.parse_args(argv)
    try:
        contract = load_contract(args.contract)
        if args.apply_native_source is not None:
            apply_native_source_patch(contract, args.apply_native_source)
            return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"version-contract: {exc}", file=sys.stderr)
        return 1
    print(contract[args.field])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
