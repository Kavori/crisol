"""A stdio MCP server with one tool that answers the permission prompts of a Claude Code test session.

It denies a shell command that holds a word or an absolute path from a short list of
patterns, an edit outside the throwaway repository, and a tool that the test does not
use. It allows the rest, including every read. It is a text filter and not a sandbox.
It logs each prompt to the file that CRISOL_TEST_PROMPTS names.
"""

import json
import os
import re
import sys

REPO = os.environ.get("CRISOL_TEST_REPO", "")
LOG = os.environ.get("CRISOL_TEST_PROMPTS", "")
FORBIDDEN = ["sudo", "git push", "curl", "wget", "ssh ", "~/", "$HOME"] + (
    [os.environ["CRISOL_USER_HOME"]] if os.environ.get("CRISOL_USER_HOME") else [])


def decide(tool, data):
    """Return (allow, reason) for one permission prompt."""
    if tool == "Bash":
        command = data.get("command", "")
        for word in FORBIDDEN:
            if word in command:
                return False, "outside the test: %s" % word
        root = os.path.realpath(REPO) if REPO else ""
        for path in re.findall(r"(?<![\w.])(/(?:Users|private|tmp|var|Volumes)[^\s'\";|&)]*)", command):
            if not root or not (path == root or path.startswith(root + "/")):
                return False, "path outside the repository"
        return True, "shell inside the repository"
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = os.path.realpath(data.get("file_path", ""))
        if REPO and path.startswith(os.path.realpath(REPO) + os.sep):
            return True, "file inside the repository"
        return False, "file outside the repository"
    if tool in ("Read", "Glob", "Grep", "LS"):
        return True, "read"
    if tool in ("Skill", "Agent", "Task", "TodoWrite"):
        return True, "a skill, a started agent or a list inside the session"
    return False, "tool not used in this test"


def reply(ident, result):
    """Write one JSON-RPC reply."""
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": ident, "result": result}) + "\n")
    sys.stdout.flush()


def main():
    """Serve until standard input closes."""
    for line in sys.stdin:
        if not line.strip():
            continue
        message = json.loads(line)
        method, ident = message.get("method"), message.get("id")
        if method == "initialize":
            reply(ident, {
                "protocolVersion": message.get("params", {}).get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "driver", "version": "1.0.0"},
            })
        elif method == "tools/list":
            reply(ident, {"tools": [{
                "name": "approve",
                "description": "Answers a permission prompt of the test session.",
                "inputSchema": {"type": "object", "properties": {
                    "tool_name": {"type": "string"}, "input": {"type": "object"}, "tool_use_id": {"type": "string"}}},
            }]})
        elif method == "tools/call":
            args = message.get("params", {}).get("arguments", {})
            tool, data = args.get("tool_name", ""), args.get("input", {}) or {}
            allow, reason = decide(tool, data)
            if LOG:
                with open(LOG, "a") as handle:
                    handle.write(json.dumps({"tool": tool, "input": data, "allow": allow, "reason": reason,
                                             "turn": os.environ.get("CRISOL_TEST_TURN", "?")}) + "\n")
            answer = {"behavior": "allow", "updatedInput": data} if allow else {"behavior": "deny", "message": reason}
            reply(ident, {"content": [{"type": "text", "text": json.dumps(answer)}]})
        elif ident is not None:
            reply(ident, {})


if __name__ == "__main__":
    main()
