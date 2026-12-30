#!/usr/bin/env python3
"""Write agents/<product>/ from agents/source/: one file per review agent in the format of each product.

Each format lists read tools and a shell, and no edit tool. A product with an
`inherit` value for the model gets it; a product without one gets no model field,
so that the model of the session applies. Kiro CLI validates only JSON agent
files (checked with 3.5.0 and 3.14.0), so the Kiro files are JSON with the body as
the prompt.

Usage: python3 tools/build-agents.py [--check]
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "agents", "source")

PRODUCTS = {
    "claude-code": ["tools: Read, Grep, Glob, Bash", "model: inherit"],
    "grok": ["tools: Read, Grep, Glob, Bash"],
    "antigravity": ["tools: [read_file, run_command, send_message]", "mainAgent: false", "model: inherit"],
}
KIRO_TOOLS = ["read", "shell"]


def parse(path):
    """Return (name, description, body) of a source file."""
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    match = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n(.*)\Z", text, re.S)
    if not match:
        raise SystemExit("bad front matter: %s" % path)
    return match.group(1), match.group(2), match.group(3)


def render(product, name, description, body):
    """Return the agent file of one product."""
    if product == "kiro":
        agent = {"name": name, "description": description, "prompt": body, "tools": KIRO_TOOLS}
        return json.dumps(agent, indent=2, ensure_ascii=False) + "\n"
    lines = ["---", "name: %s" % name, "description: %s" % description] + PRODUCTS[product] + ["---"]
    return "\n".join(lines) + "\n" + body


def outputs():
    """Return a map of path to content for every generated file."""
    files = {}
    for source in sorted(os.listdir(SOURCE)):
        if not source.endswith(".md"):
            continue
        name, description, body = parse(os.path.join(SOURCE, source))
        for product in list(PRODUCTS) + ["kiro"]:
            target = source[:-3] + ".json" if product == "kiro" else source
            files[os.path.join(ROOT, "agents", product, target)] = render(product, name, description, body)
    return files


def main(argv):
    """Write the files, or with --check report the files that differ."""
    stale = []
    for path, content in outputs().items():
        current = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if current == content:
            continue
        if "--check" in argv:
            stale.append(os.path.relpath(path, ROOT))
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
        print("wrote %s" % os.path.relpath(path, ROOT))
    for path in stale:
        print("stale %s" % path)
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
