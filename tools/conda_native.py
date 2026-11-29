# SPDX-License-Identifier: MIT
"""Bind explicitly selected native files to installed Conda package records."""

import hashlib
import json
import re
import sys
from pathlib import Path

from cross_type import relative


def owned_file(prefix, relative_path):
    path = (prefix / relative(relative_path)).resolve(strict=True)
    if not path.is_relative_to(prefix) or not path.is_file():
        raise ValueError(f"Conda file escapes the installed prefix or is not a file: {relative_path}")
    return path


def ownership(spec):
    prefix = Path(spec["producer"]).resolve(strict=True)
    metadata = prefix / "conda-meta"
    if not metadata.is_dir() or not metadata.resolve().is_relative_to(prefix):
        raise ValueError("missing or escaping conda-meta directory")

    records = {}
    owners = {}
    for file in sorted(metadata.glob("*.json")):
        record = json.loads(owned_file(prefix, file.relative_to(prefix).as_posix()).read_text())
        name = record["name"]
        if name in records:
            raise ValueError(f"duplicate installed Conda package record: {name}")
        records[name] = record
        for path in record["files"]:
            owners.setdefault(path, set()).add(name)

    packages = {}
    for name, expected in spec["packages"].items():
        record = records.get(name)
        digest = expected["sha256"]
        if (
            not re.fullmatch(r"[0-9a-f]{64}", digest)
            or record is None
            or record.get("sha256") != digest
            or record.get("fn") != expected["filename"]
        ):
            raise ValueError(f"installed Conda package does not match the locked archive: {name}")
        packages[name] = {key: record[key] for key in ("version", "build", "subdir", "fn", "sha256")}

    selected = {}
    for label, target in spec["targets"].items():
        files = {}
        for relative_path, name in [(target["library"], target["owner"]), *target.get("headers", {}).items()]:
            path = owned_file(prefix, relative_path)
            resolved = path.relative_to(prefix).as_posix()
            if owners.get(relative_path) != {name} or owners.get(resolved) != {name}:
                raise ValueError(f"Conda file is not exclusively owned by {name}: {relative_path}")
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            files[relative_path] = {"owner": name, "resolved": resolved, "sha256": digest}
        selected[label] = files
    return {"packages": packages, "targets": selected}


if __name__ == "__main__":
    try:
        result = ownership(json.loads(Path(sys.argv[1]).read_text()))
        Path(sys.argv[2]).write_text(json.dumps(result, sort_keys=True) + "\n")
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"purifier: {error}")
