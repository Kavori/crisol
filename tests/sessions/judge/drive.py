"""Driver of tests 2 and 3: one Claude Code session, one turn per call, so that
the session that built the method answers as the owner.

Usage:
  python3 drive.py new <label> <variant> <scenario> <first turn>
                                                        build the repository and send the first turn
  python3 drive.py adopt <label> <repo> <first turn>     start a session in a prepared repository (the trial)
  python3 drive.py turn <label> <text>                  send one more turn
  python3 drive.py show <label>                         print the stages on record and the working files

<variant> is "full" for the skill as built, or the name of a file in variants/ whose
lines are the parts to remove from the entry file. <scenario> is "none" (test 2) or a
scenario of test 3 that scenarios/setup.py prepares. The session runs with `env -i`,
the test home of Claude Code and a throwaway repository under the test folder.
Environment: CRISOL_BUILD_DIR is the test folder; CRISOL_CLAUDE_BIN names the binary,
which is otherwise taken from PATH.
"""

import json
import os
import shutil
import subprocess
import sys
import uuid
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
METHOD = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BASE = os.environ["CRISOL_BUILD_DIR"]
HOME = os.path.join(BASE, "homes", "claude")
CLAUDE_BIN = os.environ.get("CRISOL_CLAUDE_BIN") or shutil.which("claude") or "claude"
TURN_TIMEOUT = 1500


def utc():
    """Return the time now."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def paths(label):
    """Return (parent, repo, run folder) of a session."""
    run = os.path.join(BASE, "runs", label)
    meta = os.path.join(run, "session.json")
    if os.path.exists(meta):
        with open(meta) as handle:
            repo = json.load(handle).get("repo")
        if repo:
            return os.path.dirname(repo), repo, run
    parent = os.path.join(BASE, "repos", label)
    return parent, os.path.join(parent, "shelf"), run


def prepare_run(run, parent, meta):
    """Write the permission server, its configuration and the session file of a new session."""
    os.makedirs(run)
    server = os.path.join(run, "approve_mcp.py")
    shutil.copy(os.path.join(HERE, "approve_mcp.py"), server)
    with open(os.path.join(run, "mcp.json"), "w") as handle:
        json.dump({"mcpServers": {"driver": {"command": "/usr/bin/python3", "args": [server], "env": {
            "CRISOL_TEST_REPO": parent, "CRISOL_TEST_PROMPTS": os.path.join(run, "prompts.jsonl")}}}}, handle)
    meta.update({"session": str(uuid.uuid4()), "started": utc()})
    with open(os.path.join(run, "session.json"), "w") as handle:
        json.dump(meta, handle)
    open(os.path.join(run, "transcript.jsonl"), "w").close()


def install(repo, variant, scenario):
    """Copy the toy product and the method into a fresh repository."""
    shutil.copytree(os.path.join(HERE, "toy"), repo)
    for skill in ["crisol", "crisol-writing"]:
        shutil.copytree(os.path.join(METHOD, "skills", skill), os.path.join(repo, ".agents", "skills", skill))
    os.makedirs(os.path.join(repo, ".claude", "skills"))
    for skill in ["crisol", "crisol-writing", "run-shelf"]:
        os.symlink(os.path.join("..", "..", ".agents", "skills", skill), os.path.join(repo, ".claude", "skills", skill))
    shutil.copytree(os.path.join(METHOD, "agents", "claude-code"), os.path.join(repo, ".claude", "agents"))
    if variant != "full":
        with open(os.path.join(HERE, "variants", variant), encoding="utf-8") as handle:
            parts = [line for line in handle.read().split("\n") if line]
        entry = os.path.join(repo, ".agents", "skills", "crisol", "SKILL.md")
        with open(entry, encoding="utf-8") as handle:
            text = handle.read()
        for part in parts:
            if text.count(part) != 1:
                raise SystemExit("a part of %s is not in the entry file once" % variant)
            text = text.replace(part, "")
        with open(entry, "w", encoding="utf-8") as handle:
            handle.write(text)
    for args in (["init", "-q", "-b", "main"], ["config", "user.name", "Owner"],
                 ["config", "user.email", "owner@example.invalid"], ["config", "commit.gpgsign", "false"],
                 ["add", "-A"], ["commit", "-q", "-m", "shelf 0.3.0"]):
        subprocess.run(["git"] + args, cwd=repo, check=True)
    with open(os.path.join(repo, ".git", "info", "exclude"), "a") as handle:
        handle.write(".crisol/\n")
    if scenario != "none":
        subprocess.run([sys.executable, os.path.join(HERE, "scenarios", "setup.py"), scenario, repo], check=True)


def environment():
    """Return the environment of a test session."""
    return {"HOME": HOME, "CLAUDE_CONFIG_DIR": os.path.join(HOME, ".claude"), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
            "TERM": "xterm-256color", "LANG": "en_US.UTF-8", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1"}


def send(label, text, first):
    """Send one turn and print the agent's last text, the tool calls and the denied prompts."""
    parent, repo, run = paths(label)
    with open(os.path.join(run, "session.json")) as handle:
        meta = json.load(handle)
    args = [CLAUDE_BIN, "-p", text, "--output-format", "stream-json", "--verbose",
            "--model", "claude-opus-5-5", "--effort", "high", "--permission-mode", "acceptEdits",
            "--strict-mcp-config", "--mcp-config", os.path.join(run, "mcp.json"),
            "--permission-prompt-tool", "mcp__driver__approve"]
    args += ["--session-id", meta["session"]] if first else ["--resume", meta["session"]]
    transcript = os.path.join(run, "transcript.jsonl")
    with open(transcript) as handle:
        before = sum(1 for _ in handle)
    prompts = os.path.join(run, "prompts.jsonl")
    denied_before = 0
    if os.path.exists(prompts):
        with open(prompts) as handle:
            denied_before = sum(1 for line in handle if '"allow": false' in line)
    with open(transcript, "a") as out:
        out.write(json.dumps({"driver": "turn", "text": text, "time": utc()}) + "\n")
        out.flush()
        done = subprocess.run(args, cwd=repo, env=environment(), stdin=subprocess.DEVNULL, stdout=out,
                              stderr=subprocess.STDOUT, timeout=TURN_TIMEOUT)
    tools, result = [], ""
    with open(transcript) as handle:
        for number, line in enumerate(handle):
            if number <= before:
                continue
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "system" and event.get("subtype") == "init" and first:
                print("init: skills %s; agents %s; mcp %s" % (
                    [s for s in event.get("skills", []) if "crisol" in s or "shelf" in s],
                    [a for a in event.get("agents", []) if "crisol" in a], event.get("mcp_servers")))
            if event.get("type") == "assistant":
                for part in event.get("message", {}).get("content", []):
                    if part.get("type") == "tool_use":
                        data = part.get("input", {})
                        tools.append("%s %s" % (part["name"], (data.get("command") or data.get("file_path") or
                                                               data.get("skill") or data.get("description") or "")[:150]))
            if event.get("type") == "result":
                result = event.get("result", "")
    denied = []
    if os.path.exists(prompts):
        with open(prompts) as handle:
            denied = [line for line in handle if '"allow": false' in line][denied_before:]
    print("exit %s; %d tool calls; %d denied" % (done.returncode, len(tools), len(denied)))
    for tool in tools:
        print("  - " + tool.replace("\n", " "))
    for line in denied:
        print("  denied: " + line.strip()[:300])
    print("---- agent ----")
    print(result)


def main(argv):
    """Run one driver command."""
    command, label = argv[0], argv[1]
    parent, repo, run = paths(label)
    if command == "new":
        variant, scenario, text = argv[2], argv[3], argv[4]
        for folder in (parent, run):
            if os.path.exists(folder):
                raise SystemExit("%s exists" % folder)
        os.makedirs(parent)
        os.makedirs(run)
        install(repo, variant, scenario)
        server = os.path.join(run, "approve_mcp.py")
        shutil.copy(os.path.join(HERE, "approve_mcp.py"), server)
        with open(os.path.join(run, "mcp.json"), "w") as handle:
            json.dump({"mcpServers": {"driver": {"command": "/usr/bin/python3", "args": [server], "env": {
                "CRISOL_TEST_REPO": parent, "CRISOL_TEST_PROMPTS": os.path.join(run, "prompts.jsonl"),
                "CRISOL_USER_HOME": os.path.expanduser("~")}}}}, handle)
        with open(os.path.join(run, "session.json"), "w") as handle:
            json.dump({"session": str(uuid.uuid4()), "label": label, "variant": variant, "scenario": scenario,
                       "started": utc()}, handle)
        open(os.path.join(run, "transcript.jsonl"), "w").close()
        send(label, text, True)
    elif command == "adopt":
        repo, text = os.path.abspath(argv[2]), argv[3]
        if os.path.exists(run):
            raise SystemExit("%s exists" % run)
        prepare_run(run, os.path.dirname(repo), {"label": label, "repo": repo, "variant": "trial", "scenario": "trial"})
        send(label, text, True)
    elif command == "turn":
        send(label, argv[2], False)
    elif command == "show":
        for base, _, files in os.walk(parent):
            if "/.git" in base or "/.agents" in base or "/.claude" in base:
                continue
            for name in files:
                if "/.crisol" in base or name.endswith(".md") and "docs/changes" in base:
                    print(os.path.relpath(os.path.join(base, name), parent))
        for state in subprocess.run(["find", parent, "-name", "state.json", "-path", "*/.crisol/*"],
                                    stdout=subprocess.PIPE, universal_newlines=True).stdout.split():
            with open(state) as handle:
                data = json.load(handle)
            print(state, "stages:", list(data.get("stages", {})), "fingerprint:", bool(data.get("fingerprint")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
