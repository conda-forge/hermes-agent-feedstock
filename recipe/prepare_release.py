"""Align Python metadata and the install stamp with the recipe's release."""

import os
from pathlib import Path
import re
import subprocess
import sys


version = os.environ["HERMES_RELEASE_VERSION"]
commit = os.environ["HERMES_RELEASE_COMMIT"]

# The tagged source can still report the previous release in Python metadata.
for filename, section in (("pyproject.toml", "[project]"), ("uv.lock", "[[package]]")):
    path = Path(filename)
    prefix = re.escape(f'{section}\nname = "hermes-agent"\nversion = "')
    updated, count = re.subn(
        rf'(?m)^({prefix})[^"\n]+(")',
        lambda match: f"{match[1]}{version}{match[2]}",
        path.read_text(encoding="utf-8"),
    )
    if count != 1:
        raise SystemExit(f"Expected exactly one Hermes Agent version in {filename}, found {count}")
    path.write_text(updated, encoding="utf-8", newline="\n")

subprocess.run(
    [
        sys.executable, "scripts/write_install_stamp.py", "--output", "install-stamp.json",
        "--base-version", version, "--distance", "0", "--commit", commit,
        "--source", "build", "--update-mechanism", "external",
    ],
    check=True,
)
