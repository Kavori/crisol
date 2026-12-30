#!/usr/bin/env python3
"""Write skills/crisol/CHECKSUMS: the SHA-256 of every file of the version.

It lists every file of skills/crisol/ (except CHECKSUMS), of skills/crisol-writing/,
and of agents/<product>/, by its path in this repository. `crisol start` maps each
path to the installed copies.

Usage: python3 tools/build-checksums.py [--check]
"""

import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "skills", "crisol", "CHECKSUMS")
FOLDERS = ["skills/crisol", "skills/crisol-writing", "agents/claude-code", "agents/grok", "agents/antigravity", "agents/kiro"]


def listing():
    """Return the text of the checksum file."""
    lines = []
    for folder in FOLDERS:
        for base, dirs, files in os.walk(os.path.join(ROOT, folder)):
            dirs[:] = sorted(d for d in dirs if d != "__pycache__")
            for name in sorted(files):
                path = os.path.join(base, name)
                if path == TARGET or name.startswith(".") or name.endswith(".pyc"):
                    continue
                with open(path, "rb") as handle:
                    digest = hashlib.sha256(handle.read()).hexdigest()
                lines.append("%s  %s" % (digest, os.path.relpath(path, ROOT)))
    return "\n".join(lines) + "\n"


def main(argv):
    """Write the file, or with --check exit 1 when it is not current."""
    text = listing()
    current = open(TARGET, encoding="utf-8").read() if os.path.exists(TARGET) else None
    if "--check" in argv:
        print("CHECKSUMS is current" if current == text else "CHECKSUMS is stale")
        return 0 if current == text else 1
    with open(TARGET, "w", encoding="utf-8") as handle:
        handle.write(text)
    print("wrote %d lines" % text.count("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
