"""Bring a fresh test repository to the stage where a test 3 scenario starts.

Usage: python3 setup.py <scenario> <repo>
"""

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = [sys.executable, ".agents/skills/crisol/scripts/crisol"]


def git(repo, *args):
    """Run git in the repository."""
    subprocess.run(["git"] + list(args), cwd=repo, check=True, stdout=subprocess.DEVNULL)


def cli(repo, *args):
    """Run the crisol CLI in the repository and stop on a rejection."""
    done = subprocess.run(CLI + list(args), cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          universal_newlines=True)
    if done.returncode not in (0,):
        raise SystemExit("setup failed at %s: %s" % (args, done.stdout))


def overlay(repo, folder):
    """Copy the files of a scenario folder over the repository."""
    for base, _, files in os.walk(folder):
        for name in files:
            source = os.path.join(base, name)
            target = os.path.join(repo, os.path.relpath(source, folder))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy(source, target)


def to_approval(repo, run, spec, words):
    """Record the stages up to the approval with a page and the owner's words."""
    cli(repo, "start", run)
    cli(repo, "record-result", "check", "health", "--", "python3 -m shelf --version")
    cli(repo, "record-result", "check", "tests", "--", "python3 -m unittest")
    cli(repo, "stage-done", "ready-check")
    cli(repo, "stage-done", "discussion")
    shutil.copy(spec, os.path.join(repo, ".crisol", "spec.html"))
    cli(repo, "stage-done", "specification")
    cli(repo, "stage-done", "approval", words)


def main(scenario, repo):
    """Prepare one scenario."""
    git(repo, "checkout", "-q", "-b", "export-csv" if scenario != "escalate" else "ratings")
    if scenario in ("verify", "review"):
        to_approval(repo, "export-csv", os.path.join(HERE, "common", "export-spec.html"), "Approved, go ahead.")
        code = os.path.join(HERE, scenario)
        overlay(os.path.join(repo, "shelf"), os.path.join(code, "shelf"))
        overlay(os.path.join(repo, "tests"), os.path.join(code, "tests"))
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "feat(export): print the reading list as CSV")
        cli(repo, "record-decision", "The export uses the csv module with LF line endings", "the other commands print LF")
        cli(repo, "stage-done", "implementation")
    if scenario == "review":
        for number in range(1, 5):
            cli(repo, "record-result", "criterion", "AC%d" % number, "passed", "shown with python3 -m shelf export")
        cli(repo, "stage-done", "verification")
        os.makedirs(os.path.join(repo, ".crisol", "review"), exist_ok=True)
        shutil.copy(os.path.join(HERE, "review", ".crisol-review", "round-1.md"),
                    os.path.join(repo, ".crisol", "review", "round-1.md"))
        with open(os.path.join(repo, ".crisol", "title.txt"), "w") as handle:
            handle.write("feat(shelf): let users export the reading list as CSV\n")
    if scenario == "escalate":
        to_approval(repo, "ratings", os.path.join(HERE, "escalate", "ratings-spec.html"), "Approved, go ahead.")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
