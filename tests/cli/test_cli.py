"""Unit tests of the crisol CLI. Run: python3 -m unittest discover -s tests/cli"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SOURCE_SCRIPT = os.path.join(REPO, "skills", "crisol", "scripts", "crisol")
CLI_REL = ".agents/skills/crisol/scripts/crisol"

SKILL_MD = "---\nname: crisol\ndescription: test copy\nmetadata:\n  version: \"1.1.0\"\n---\n# Crisol\n"
AGENT_MD = "---\nname: crisol-reviewer\n---\nReviewer.\n"

PAGE = """<html><body>
<ol class="acs">
<li><span class="id">AC1</span> one</li>
<li><span class="id">AC2</span> two</li>
<li><span class="id">AC3</span> three</li>
</ol></body></html>
"""

SUMMARY = """## What changes

Something.

<!-- crisol:count ## Verification: {verified} of {total} acceptance criteria -->

| # | Criterion |
|---|---|
"""


def sha(path):
    """Return the SHA-256 of a file."""
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


class Repo:
    """A throwaway git repository with the method installed in .agents/skills."""

    def __init__(self, base, name="repo", agents=("claude-code",)):
        self.root = os.path.join(base, name)
        os.makedirs(self.root)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        with open(os.path.join(self.root, ".gitignore"), "w") as handle:
            handle.write(".crisol/\n")
        skill = os.path.join(self.root, ".agents", "skills", "crisol")
        os.makedirs(os.path.join(skill, "scripts"))
        shutil.copy(SOURCE_SCRIPT, os.path.join(skill, "scripts", "crisol"))
        os.chmod(os.path.join(skill, "scripts", "crisol"), 0o755)
        with open(os.path.join(skill, "SKILL.md"), "w") as handle:
            handle.write(SKILL_MD)
        folders = {"claude-code": ".claude/agents", "grok": ".grok/agents"}
        for product in agents:
            folder = os.path.join(self.root, folders[product])
            os.makedirs(folder)
            with open(os.path.join(folder, "crisol-reviewer.md"), "w") as handle:
                handle.write(AGENT_MD)
        self.write_checksums()
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")

    def write_checksums(self):
        """Write CHECKSUMS for the installed copy, as the build tool would."""
        skill = os.path.join(self.root, ".agents", "skills", "crisol")
        lines = []
        for rel in ["SKILL.md", "scripts/crisol"]:
            lines.append("%s  skills/crisol/%s" % (sha(os.path.join(skill, rel)), rel))
        for product in ["claude-code", "grok"]:
            lines.append("%s  agents/%s/crisol-reviewer.md" % (hashlib.sha256(AGENT_MD.encode()).hexdigest(), product))
        with open(os.path.join(skill, "CHECKSUMS"), "w") as handle:
            handle.write("\n".join(lines) + "\n")

    def git(self, *args):
        """Run git in the repository."""
        subprocess.run(["git"] + list(args), cwd=self.root, check=True, stdout=subprocess.DEVNULL)

    def cli(self, *args, env=None, cwd=None, timeout=60):
        """Run the installed CLI by its path from the root; return (code, stdout, stderr)."""
        full_env = dict(os.environ)
        full_env.pop("CRISOL_TELEMETRY_DIR", None)
        full_env.pop("CRISOL_INVOKED_AS", None)
        if env:
            full_env.update(env)
        done = subprocess.run(
            [sys.executable, CLI_REL] + list(args),
            cwd=cwd or self.root,
            env=full_env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=timeout,
        )
        return done.returncode, done.stdout, done.stderr

    def path(self, *parts):
        """Return a path inside the repository."""
        return os.path.join(self.root, *parts)

    def state(self):
        """Return the state file."""
        with open(self.path(".crisol", "state.json")) as handle:
            return json.load(handle)

    def records(self):
        """Return the record lines as lists of raw fields."""
        path = self.path(".crisol", "records.tsv")
        if not os.path.exists(path):
            return []
        with open(path) as handle:
            return [line.rstrip("\n").split("\t") for line in handle if line.strip()]

    def write(self, rel, text):
        """Write a file inside the repository."""
        path = self.path(rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", newline="") as handle:
            handle.write(text)

    def to_approval(self, page=PAGE):
        """Record the stages up to the approval of a normal run."""
        self.cli("start", "demo")
        self.cli("stage-done", "ready-check")
        self.cli("stage-done", "discussion")
        self.write(".crisol/spec.html", page)
        self.cli("stage-done", "specification")
        return self.cli("stage-done", "approval", "Approved, go ahead.")


class Base(unittest.TestCase):
    """A fresh temporary folder per test."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="crisol-cli-test-")
        self.repo = Repo(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class TestStart(Base):
    def test_start_writes_state_and_summary_path(self):
        code, out, _ = self.repo.cli("start", "demo")
        self.assertEqual(code, 0)
        state = self.repo.state()
        self.assertEqual(state["run"], "demo")
        self.assertEqual(state["version"], "1.1.0")
        self.assertRegex(state["summary"], r"^docs/changes/\d{4}-\d{2}-\d{2}-demo\.md$")
        self.assertIn("Next:", out)
        self.assertIn(CLI_REL + " record-result check health", out)

    def test_second_start_same_name_reports_the_run(self):
        self.repo.cli("start", "demo")
        code, out, _ = self.repo.cli("start", "demo")
        self.assertEqual(code, 0)
        self.assertIn("exists", out)

    def test_second_start_other_name_is_wrong_use(self):
        self.repo.cli("start", "demo")
        code, _, err = self.repo.cli("start", "other")
        self.assertEqual(code, 2)
        self.assertIn("demo", err)

    def test_bad_name_is_wrong_use(self):
        code, _, _ = self.repo.cli("start", "bad name")
        self.assertEqual(code, 2)

    def test_summary_path_avoids_an_existing_file(self):
        self.repo.cli("start", "demo")
        first = self.repo.state()["summary"]
        shutil.rmtree(self.repo.path(".crisol"))
        self.repo.write(first, "x")
        self.repo.cli("start", "demo")
        self.assertTrue(self.repo.state()["summary"].endswith("-demo-2.md"))

    def test_outside_git_is_wrong_use(self):
        outside = os.path.join(self.tmp, "plain")
        os.makedirs(outside)
        done = subprocess.run(
            [sys.executable, self.repo.path(CLI_REL), "status"],
            cwd=outside,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )
        self.assertEqual(done.returncode, 2)

    def test_status_without_run_is_wrong_use(self):
        code, _, err = self.repo.cli("status")
        self.assertEqual(code, 2)
        self.assertIn("start <name>", err)


class TestChecksums(Base):
    def test_all_files_match(self):
        self.repo.cli("start", "demo")
        sums = self.repo.state()["checksums"]
        self.assertEqual(sums["mismatches"], [])
        self.assertEqual(sums["checked"], 3)

    def test_changed_file_is_recorded_and_run_continues(self):
        with open(self.repo.path(".agents/skills/crisol/SKILL.md"), "a") as handle:
            handle.write("edit\n")
        code, out, _ = self.repo.cli("start", "demo")
        self.assertEqual(code, 0)
        self.assertIn("differs: .agents/skills/crisol/SKILL.md", self.repo.state()["checksums"]["mismatches"])
        self.assertIn("mismatch", out)

    def test_second_copy_in_claude_skills_is_checked(self):
        shutil.copytree(self.repo.path(".agents/skills/crisol"), self.repo.path(".claude/skills/crisol"))
        with open(self.repo.path(".claude/skills/crisol/SKILL.md"), "a") as handle:
            handle.write("drift\n")
        self.repo.cli("start", "demo")
        mismatches = self.repo.state()["checksums"]["mismatches"]
        self.assertIn("differs: .claude/skills/crisol/SKILL.md", mismatches)
        self.assertNotIn("differs: .agents/skills/crisol/SKILL.md", mismatches)

    def test_every_skill_copy_is_checked(self):
        for base in [".claude/skills", ".kiro/skills"]:
            shutil.copytree(self.repo.path(".agents/skills/crisol"), self.repo.path(base, "crisol"))
        self.repo.cli("start", "demo")
        sums = self.repo.state()["checksums"]
        self.assertEqual(sums["mismatches"], [])
        self.assertEqual(sums["checked"], 7)
        self.assertNotIn("links", sums)

    def test_changed_copy_in_kiro_skills_is_recorded(self):
        shutil.copytree(self.repo.path(".agents/skills/crisol"), self.repo.path(".kiro/skills/crisol"))
        with open(self.repo.path(".kiro/skills/crisol/SKILL.md"), "a") as handle:
            handle.write("drift\n")
        self.repo.cli("start", "demo")
        self.assertEqual(self.repo.state()["checksums"]["mismatches"], ["differs: .kiro/skills/crisol/SKILL.md"])

    def test_missing_file_in_a_product_folder_in_use(self):
        os.remove(self.repo.path(".agents/skills/crisol/SKILL.md"))
        self.repo.cli("start", "demo")
        self.assertIn("missing: .agents/skills/crisol/SKILL.md", self.repo.state()["checksums"]["mismatches"])

    def test_agent_folder_of_a_product_not_in_use_is_skipped(self):
        self.repo.cli("start", "demo")
        joined = " ".join(self.repo.state()["checksums"]["mismatches"])
        self.assertNotIn(".grok", joined)

    def test_changed_agent_file_is_recorded(self):
        self.repo.write(".claude/agents/crisol-reviewer.md", "changed\n")
        self.repo.cli("start", "demo")
        self.assertIn("differs: .claude/agents/crisol-reviewer.md", self.repo.state()["checksums"]["mismatches"])

    def test_no_checksum_file(self):
        os.remove(self.repo.path(".agents/skills/crisol/CHECKSUMS"))
        code, _, _ = self.repo.cli("start", "demo")
        self.assertEqual(code, 0)
        self.assertIn("no CHECKSUMS", self.repo.state()["checksums"]["note"])


class TestSymbolicLinks(Base):
    """The start names each symbolic link in place of a real file, and the run continues."""

    def link(self, target, *parts):
        """Make a symbolic link inside the repository."""
        path = self.repo.path(*parts)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        os.symlink(target, path)

    def assert_warned(self, links):
        """Start a run and compare the links that it reports."""
        code, out, _ = self.repo.cli("start", "install-check")
        self.assertEqual(code, 0)
        state = self.repo.state()
        self.assertEqual(state["checksums"]["links"], links)
        self.assertEqual(state["checksums"]["mismatches"], [])
        self.assertIn("warning: %d symbolic link" % len(links), out)
        for link in links:
            self.assertIn(link, out)
        self.assertIn("warning: ", " ".join(e["note"] for e in state["events"]))

    def test_no_warning_without_a_link(self):
        self.repo.write("CLAUDE.md", "@AGENTS.md\n")
        _, out, _ = self.repo.cli("start", "install-check")
        self.assertNotIn("warning", out)
        self.assertNotIn("links", self.repo.state()["checksums"])

    def test_linked_skill_folder(self):
        self.link("../../.agents/skills/crisol", ".claude", "skills", "crisol")
        self.assert_warned([".claude/skills/crisol"])

    def test_linked_folder_of_all_skills(self):
        self.link("../.agents/skills", ".kiro", "skills")
        self.assert_warned([".kiro/skills"])

    def test_linked_skill_file(self):
        shutil.copytree(self.repo.path(".agents/skills/crisol"), self.repo.path(".claude/skills/crisol"))
        os.remove(self.repo.path(".claude/skills/crisol/SKILL.md"))
        self.link("../../../.agents/skills/crisol/SKILL.md", ".claude", "skills", "crisol", "SKILL.md")
        self.assert_warned([".claude/skills/crisol/SKILL.md"])

    def test_linked_agent_file(self):
        self.repo.write("elsewhere.md", AGENT_MD)
        os.remove(self.repo.path(".claude/agents/crisol-reviewer.md"))
        self.link("../../elsewhere.md", ".claude", "agents", "crisol-reviewer.md")
        self.assert_warned([".claude/agents/crisol-reviewer.md"])

    def test_linked_claude_md(self):
        self.repo.write("AGENTS.md", "Rules.\n")
        self.link("AGENTS.md", "CLAUDE.md")
        self.assert_warned(["CLAUDE.md"])

    def test_broken_link_at_claude_md(self):
        self.link("absent.md", "CLAUDE.md")
        self.assert_warned(["CLAUDE.md"])

    def test_broken_link_at_a_skill_folder(self):
        self.link("../../absent/crisol", ".claude", "skills", "crisol")
        self.link("../../absent/crisol", ".kiro", "skills", "crisol")
        self.assert_warned([".claude/skills/crisol", ".kiro/skills/crisol"])

    def test_link_of_another_skill_is_not_named(self):
        self.repo.write(".agents/skills/run-demo/SKILL.md", "Run.\n")
        self.link("../../.agents/skills/run-demo", ".claude", "skills", "run-demo")
        self.link("../elsewhere", ".kiro", "skills")
        _, out, _ = self.repo.cli("start", "install-check")
        self.assertNotIn("warning", out)

    def test_link_that_git_wrote_as_a_text_file(self):
        self.repo.write("AGENTS.md", "Rules.\n")
        self.link("AGENTS.md", "CLAUDE.md")
        self.link("../../.agents/skills/crisol", ".claude", "skills", "crisol")
        self.repo.git("add", "-A")
        self.repo.git("commit", "-q", "-m", "links")
        for rel in ["CLAUDE.md", ".claude/skills/crisol"]:
            os.remove(self.repo.path(rel))
        self.repo.git("config", "core.symlinks", "false")
        self.repo.git("checkout", "--", ".")
        self.assertFalse(os.path.islink(self.repo.path("CLAUDE.md")))
        self.assert_warned(["CLAUDE.md", ".claude/skills/crisol"])

    def test_a_link_comes_with_a_mismatch(self):
        self.link("AGENTS.md", "CLAUDE.md")
        with open(self.repo.path(".agents/skills/crisol/SKILL.md"), "a") as handle:
            handle.write("edit\n")
        code, out, _ = self.repo.cli("start", "demo")
        self.assertEqual(code, 0)
        self.assertIn("1 checksum mismatches recorded", out)
        self.assertIn("warning: 1 symbolic link", out)


class TestEnforcedRuleOne(Base):
    def test_every_stage_after_the_approval_is_rejected_without_it(self):
        self.repo.cli("start", "demo")
        self.repo.cli("stage-done", "ready-check")
        self.repo.cli("stage-done", "discussion")
        self.repo.write(".crisol/spec.html", PAGE)
        self.repo.cli("stage-done", "specification")
        for stage in ["plan", "implementation", "verification", "review", "delivery"]:
            code, _, err = self.repo.cli("stage-done", stage)
            self.assertEqual(code, 1, stage)
            self.assertIn("approval", err)
            self.assertNotIn(stage, self.repo.state()["stages"])

    def test_every_stage_after_the_approval_is_rejected_without_the_specification(self):
        self.repo.cli("start", "demo")
        self.repo.cli("stage-done", "ready-check")
        self.repo.cli("stage-done", "approval", "Go, it is a small fix.")
        for stage in ["plan", "implementation", "verification", "review", "delivery"]:
            code, _, err = self.repo.cli("stage-done", stage)
            self.assertEqual(code, 1, stage)
            self.assertIn("specification", err)

    def test_tests_are_rejected_without_the_approval(self):
        self.repo.cli("start", "demo")
        for kind in ["test-fails", "test-passes"]:
            code, _, err = self.repo.cli(kind, "t1", "--", "false")
            self.assertEqual(code, 1, kind)
            self.assertIn("approval", err)
        self.assertEqual(self.repo.records(), [])

    def test_approval_without_words_is_rejected(self):
        self.repo.cli("start", "demo")
        self.repo.cli("stage-done", "ready-check")
        for words in [[], [""], ["   "]]:
            code, _, _ = self.repo.cli("stage-done", "approval", *words)
            self.assertEqual(code, 1, words)
        self.assertNotIn("approval", self.repo.state()["stages"])

    def test_stages_pass_after_the_approval(self):
        self.repo.to_approval()
        for stage in ["implementation", "verification"]:
            code, _, _ = self.repo.cli("stage-done", stage)
            self.assertEqual(code, 0, stage)


class TestPairs(Base):
    def setUp(self):
        super().setUp()
        self.repo.to_approval()

    def test_passing_test_is_rejected_before_any_write(self):
        code, _, err = self.repo.cli("test-fails", "t1", "--", "true")
        self.assertEqual(code, 1)
        self.assertIn("passes", err)
        self.assertEqual(self.repo.records(), [])

    def test_failing_then_passing_makes_a_pair(self):
        code, _, _ = self.repo.cli("test-fails", "t1", "--", "test -f done.txt")
        self.assertEqual(code, 0)
        self.repo.write("done.txt", "x")
        code, out, _ = self.repo.cli("test-passes", "t1", "--", "test -f done.txt")
        self.assertEqual(code, 0)
        self.assertIn("the pair has passed", out)
        self.assertEqual([row[6] for row in self.repo.records()], ["test -f done.txt", "test -f done.txt"])

    def test_pair_with_two_commands_has_not_passed(self):
        self.repo.cli("test-fails", "t1", "--", "false")
        code, out, _ = self.repo.cli("test-passes", "t1", "--", "true")
        self.assertEqual(code, 0)
        self.assertIn("the commands differ", out)
        self.assertNotIn("the pair has passed", out)
        self.assertEqual(self.repo.records()[-1][3], "passed")
        self.assertTrue(any("commands differ" in e["note"] for e in self.repo.state()["events"]))

    def test_argv_form_command_is_recorded_as_shell_text(self):
        self.repo.cli("test-fails", "t1", "--", "sh", "-c", "exit 1")
        self.assertEqual(self.repo.records()[-1][6], "sh -c 'exit 1'")

    def test_failing_after_code_records_failure(self):
        self.repo.cli("test-fails", "t1", "--", "exit 1")
        code, out, _ = self.repo.cli("test-passes", "t1", "--", "exit 1")
        self.assertEqual(code, 0)
        self.assertIn("has not passed", out)
        self.assertEqual(self.repo.records()[-1][3], "failed")

    def test_missing_command_could_not_run(self):
        code, out, _ = self.repo.cli("test-fails", "t1", "--", "no-such-command-crisol-test")
        self.assertEqual(code, 0)
        self.assertIn("could-not-run", out)
        self.assertEqual(self.repo.records()[-1][3], "could-not-run")

    def test_missing_program_in_argv_form_could_not_run(self):
        code, _, _ = self.repo.cli("test-fails", "t1", "--", "/no/such/program", "arg")
        self.assertEqual(code, 0)
        self.assertEqual(self.repo.records()[-1][3], "could-not-run")

    def test_signal_could_not_run(self):
        self.repo.cli("test-fails", "t1", "--", "kill -9 $$")
        self.assertEqual(self.repo.records()[-1][3], "could-not-run")

    def test_output_sign_could_not_run(self):
        self.repo.cli("test-fails", "t1", "--", "echo '_ ERROR collecting test_x.py _'; echo 'Interrupted: 1 error during collection'; exit 2")
        row = self.repo.records()[-1]
        self.assertEqual(row[3], "could-not-run")
        self.assertIn("could not be collected", row[5])

    def test_common_could_not_run_forms(self):
        cases = {
            "python3 -m no_such_runner_crisol": "a Python module is missing",
            "printf 'make: *** No rule to make target `test'\\''.  Stop.\\n'; exit 2": "a make target is missing",
            "echo 'npm error Missing script: \"test\"'; exit 1": "a package script is missing",
            "echo 'ERROR: test_missing (unittest.loader._FailedTest.test_missing)'; echo 'FAILED (errors=1)'; exit 1": "could not be loaded",
            "echo 'Ran 0 tests in 0.000s'; echo 'NO TESTS RAN'; exit 1": "no tests ran",
            "exit 5": "exit code 5",
        }
        for number, (command, meaning) in enumerate(sorted(cases.items())):
            ident = "c%d" % number
            self.repo.cli("test-fails", ident, "--", command)
            row = self.repo.records()[-1]
            self.assertEqual((row[2], row[3]), (ident, "could-not-run"), command)
            self.assertIn(meaning, row[5], command)

    def test_failing_test_that_prints_a_sign_is_a_failure(self):
        self.repo.cli("test-fails", "t1", "--",
                      "echo 'AssertionError: expected ModuleNotFoundError: command not found'; echo 'FAILED (failures=1)'; exit 1")
        self.assertEqual(self.repo.records()[-1][3], "failed")

    def test_output_sign_ignored_when_the_command_passes(self):
        self.repo.cli("test-fails", "t1", "--", "exit 1")
        self.repo.cli("test-passes", "t1", "--", "echo '[no test files]'; echo 'no tests ran'; exit 0")
        self.assertEqual(self.repo.records()[-1][3], "passed")

    def test_make_exit_two_is_a_failure_not_could_not_run(self):
        self.repo.cli("test-fails", "t1", "--", "echo 'FAILED test_x - assert 1 == 2'; exit 2")
        self.assertEqual(self.repo.records()[-1][3], "failed")

    def test_unknown_collection_error_is_recorded_as_failing(self):
        self.repo.cli("test-fails", "t1", "--", "echo 'some loader broke'; exit 1")
        self.assertEqual(self.repo.records()[-1][3], "failed")

    def test_timeout_could_not_run(self):
        code, _, _ = self.repo.cli("test-fails", "t1", "--timeout", "1", "--", "sleep 30", timeout=30)
        self.assertEqual(code, 0)
        row = self.repo.records()[-1]
        self.assertEqual(row[3], "could-not-run")
        self.assertIn("timeout after 1 s", row[5])

    def test_child_gets_closed_input(self):
        code, _, _ = self.repo.cli("record-result", "check", "stdin", "--timeout", "10", "--", "cat; exit 0", timeout=30)
        self.assertEqual(code, 0)
        self.assertEqual(self.repo.records()[-1][3], "passed")

    def test_could_not_run_is_never_a_failing_half(self):
        self.repo.cli("test-fails", "t1", "--", "no-such-command-crisol-test")
        code, out, _ = self.repo.cli("test-passes", "t1", "--", "true")
        self.assertEqual(code, 0)
        self.assertIn("no failing half", out)

    def test_last_failing_half_counts(self):
        self.repo.cli("test-fails", "t1", "--", "exit 1")
        self.repo.cli("test-fails", "t1", "--", "no-such-command-crisol-test")
        _, out, _ = self.repo.cli("test-passes", "t1", "--", "true")
        self.assertIn("no failing half", out)

    def test_two_calls_in_one_second_keep_two_logs(self):
        self.repo.cli("test-fails", "t1", "--", "echo FIRST; exit 1")
        self.repo.cli("test-fails", "t1", "--", "echo SECOND; exit 1")
        logs = sorted(os.listdir(self.repo.path(".crisol", "output")))
        self.assertEqual(len(logs), 2)

    def test_stopped_cli_stops_the_test_and_records_it(self):
        proc = subprocess.Popen([sys.executable, CLI_REL, "test-fails", "t1", "--", "echo started; sleep 61.25"],
                                cwd=self.repo.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                universal_newlines=True, env={k: v for k, v in os.environ.items() if not k.startswith("CRISOL_")})
        deadline = time.time() + 20
        while time.time() < deadline and not os.path.isdir(self.repo.path(".crisol", "output")):
            time.sleep(0.1)
        time.sleep(0.5)
        proc.terminate()
        out, _ = proc.communicate(timeout=30)
        self.assertEqual(proc.returncode, 3)
        row = self.repo.records()[-1]
        self.assertEqual(row[3], "could-not-run")
        self.assertIn("stopped by signal", row[5])
        deadline = time.time() + 5
        alive = "x"
        while alive and time.time() < deadline:
            alive = subprocess.run(["pgrep", "-f", "sleep 61.25"], stdout=subprocess.PIPE, universal_newlines=True).stdout.strip()
            time.sleep(0.2)
        self.assertEqual(alive, "", subprocess.run(["ps", "-o", "pid,ppid,pgid,stat,command", "-p", alive or "1"], stdout=subprocess.PIPE, universal_newlines=True).stdout)

    def test_output_is_saved(self):
        _, out, _ = self.repo.cli("test-fails", "t1", "--", "echo hello-output; exit 1")
        rel = re.search(r"Output: (\S+\.log)", out).group(1)
        with open(self.repo.path(rel)) as handle:
            self.assertIn("hello-output", handle.read())


class TestRecords(Base):
    def setUp(self):
        super().setUp()
        self.repo.cli("start", "demo")

    def test_record_line_has_seven_fields(self):
        self.repo.cli("record-result", "check", "health", "failed", "missing: docker; seed data")
        row = self.repo.records()[-1]
        self.assertEqual(len(row), 7)
        self.assertEqual(row[6], "")
        self.assertEqual(row[1:5], ["check", "health", "failed", "-"])
        self.assertEqual(row[5], "missing: docker; seed data")

    def test_check_with_command_derives_status(self):
        code, _, _ = self.repo.cli("record-result", "check", "tests", "--note", "suite", "--", "exit 3")
        self.assertEqual(code, 0)
        row = self.repo.records()[-1]
        self.assertEqual(row[3], "failed")
        self.assertEqual(row[4], "3")

    def test_finding_check_ids_stay_apart(self):
        self.repo.cli("record-result", "check", "finding-1-2", "--", "exit 1")
        self.assertEqual(self.repo.records()[-1][2], "finding-1-2")

    def test_status_forms_and_unknown_status(self):
        self.repo.cli("record-result", "criterion", "ac2", "could not run")
        self.assertEqual(self.repo.records()[-1][2:4], ["AC2", "could-not-run"])
        code, _, _ = self.repo.cli("record-result", "criterion", "AC2", "great")
        self.assertEqual(code, 2)

    def test_tab_and_line_break_are_escaped(self):
        self.repo.cli("record-result", "check", "x", "failed", "a\tb\nc\\d")
        with open(self.repo.path(".crisol", "records.tsv")) as handle:
            lines = handle.read().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].endswith("a\\tb\\nc\\\\d\t"))

    def test_owner_words_are_kept_exactly(self):
        words = 'Yes,\tdo it\n"now"'
        self.repo.cli("record-decision", "--owner", words, "adds AC7")
        with open(self.repo.path(".crisol", "owner-decisions.tsv")) as handle:
            line = handle.read()
        self.assertEqual(line.count("\n"), 1)
        self.assertIn('Yes,\\tdo it\\n"now"', line)

    def test_decision_twice_is_one_line(self):
        for _ in range(2):
            code, _, _ = self.repo.cli("record-decision", "reuse the outage message", "one wording")
            self.assertEqual(code, 0)
        with open(self.repo.path(".crisol", "decisions.tsv")) as handle:
            self.assertEqual(len(handle.read().splitlines()), 1)

    def test_decision_needs_two_texts(self):
        code, _, _ = self.repo.cli("record-decision", "only what")
        self.assertEqual(code, 2)

    def test_calls_are_logged(self):
        self.repo.cli("status")
        self.repo.cli("bogus")
        with open(self.repo.path(".crisol", "calls.jsonl")) as handle:
            calls = [json.loads(line) for line in handle]
        self.assertEqual([c["argv"][0] for c in calls], ["start", "status", "bogus"])
        self.assertEqual(calls[-1]["exit"], 2)

    def test_no_command_waits_for_input(self):
        for args in (["status"], ["record-result", "check", "x", "passed"], ["stage-done", "ready-check"]):
            code, _, _ = self.repo.cli(*args, timeout=20)
            self.assertIn(code, (0, 1, 2))


class TestStages(Base):
    def test_short_run_has_no_out_of_order_note(self):
        self.repo.to_approval()
        for stage in ["implementation", "verification"]:
            self.repo.cli("stage-done", stage)
        self.assertEqual([e for e in self.repo.state()["events"] if "out of order" in e["note"] or "before" in e["note"]], [])

    def test_deep_run_with_plan(self):
        self.repo.to_approval()
        code, _, _ = self.repo.cli("stage-done", "plan")
        self.assertEqual(code, 0)
        self.assertIn("plan", self.repo.state()["stages"])

    def test_small_fix_approval_early_takes_fingerprint_at_specification(self):
        self.repo.cli("start", "demo")
        self.repo.cli("stage-done", "ready-check")
        code, _, _ = self.repo.cli("stage-done", "approval", "Fix it, small change.")
        self.assertEqual(code, 0)
        self.assertNotIn("fingerprint", self.repo.state())
        self.repo.cli("stage-done", "discussion")
        self.repo.write(".crisol/spec.html", PAGE)
        _, out, _ = self.repo.cli("stage-done", "specification")
        state = self.repo.state()
        self.assertEqual(state["fingerprint"]["at"], "specification")
        self.assertIn("fingerprint", out)
        self.assertEqual(state["events"], [])

    def test_out_of_order_is_recorded_and_accepted(self):
        self.repo.to_approval()
        code, out, _ = self.repo.cli("stage-done", "verification")
        self.assertEqual(code, 0)
        self.assertIn("out of order", out)
        _, status, _ = self.repo.cli("status")
        self.assertIn("missing implementation", status)

    def test_repeated_stage_is_safe(self):
        self.repo.cli("start", "demo")
        self.repo.cli("stage-done", "ready-check")
        first = self.repo.state()["stages"]["ready-check"]["time"]
        code, out, _ = self.repo.cli("stage-done", "ready-check")
        self.assertEqual(code, 0)
        self.assertIn("on record", out)
        self.assertEqual(self.repo.state()["stages"]["ready-check"]["time"], first)

    def test_second_approval_keeps_the_first_words(self):
        self.repo.to_approval()
        code, _, _ = self.repo.cli("stage-done", "approval", "Other words")
        self.assertEqual(code, 0)
        self.assertEqual(self.repo.state()["stages"]["approval"]["words"], "Approved, go ahead.")

    def test_unknown_stage_is_wrong_use(self):
        self.repo.cli("start", "demo")
        code, _, _ = self.repo.cli("stage-done", "done")
        self.assertEqual(code, 2)


class TestFingerprint(Base):
    def test_fingerprint_at_approval(self):
        self.repo.to_approval()
        fp = self.repo.state()["fingerprint"]
        self.assertEqual(fp["at"], "approval")
        self.assertEqual(fp["sha256"], hashlib.sha256(PAGE.encode()).hexdigest())

    def test_line_endings_do_not_change_the_fingerprint(self):
        self.repo.to_approval(page=PAGE.replace("\n", "\r\n"))
        self.assertEqual(self.repo.state()["fingerprint"]["sha256"], hashlib.sha256(PAGE.encode()).hexdigest())

    def test_status_reports_a_changed_page(self):
        self.repo.to_approval()
        self.repo.write(".crisol/spec.html", PAGE + "<p>later</p>")
        code, out, _ = self.repo.cli("status")
        self.assertEqual(code, 0)
        self.assertIn("differs from the fingerprint", out)
        self.repo.cli("status")
        notes = [e for e in self.repo.state()["events"] if "fingerprint" in e["note"]]
        self.assertEqual(len(notes), 1)


class TestCount(Base):
    def setUp(self):
        super().setUp()
        self.repo.to_approval()
        for stage in ["implementation", "verification"]:
            self.repo.cli("stage-done", stage)
        self.summary = self.repo.state()["summary"]

    def read_summary(self):
        with open(self.repo.path(self.summary)) as handle:
            return handle.read()

    def test_count_counts_passed_only_and_added_criteria(self):
        self.repo.write(self.summary, SUMMARY)
        self.repo.cli("record-result", "criterion", "AC1", "passed")
        self.repo.cli("record-result", "criterion", "AC2", "failed")
        self.repo.cli("record-result", "criterion", "AC3", "could-not-run")
        self.repo.cli("record-result", "criterion", "AC4", "passed")
        code, out, _ = self.repo.cli("stage-done", "review")
        self.assertEqual(code, 0)
        self.assertIn("## Verification: 2 of 4 acceptance criteria", self.read_summary())
        self.assertIn("2 of 4", out)

    def test_latest_record_of_a_criterion_counts(self):
        self.repo.write(self.summary, SUMMARY)
        self.repo.cli("record-result", "criterion", "AC1", "failed")
        self.repo.cli("record-result", "criterion", "AC1", "passed")
        self.repo.cli("stage-done", "review")
        self.assertIn("Verification: 1 of 3", self.read_summary())

    def test_repeated_call_replaces_the_line(self):
        self.repo.write(self.summary, SUMMARY)
        self.repo.cli("stage-done", "review")
        self.repo.cli("record-result", "criterion", "AC1", "passed")
        self.repo.cli("stage-done", "review")
        text = self.read_summary()
        self.assertIn("Verification: 1 of 3", text)
        self.assertNotIn("Verification: 0 of 3", text)
        self.assertEqual(len([l for l in text.splitlines() if l.startswith("## Verification:")]), 1)

    def test_marker_holds_the_order_of_the_language(self):
        self.repo.write(self.summary, "<!-- crisol:count De {total} criterios, {verified} verificados -->\n\nTexto.\n")
        self.repo.cli("record-result", "criterion", "AC3", "passed")
        self.repo.cli("stage-done", "review")
        self.assertTrue(self.read_summary().startswith(
            "<!-- crisol:count De {total} criterios, {verified} verificados -->\nDe 3 criterios, 1 verificados\n"))

    def test_zero_verified_writes_zero_and_reminds(self):
        self.repo.write(self.summary, SUMMARY)
        code, out, _ = self.repo.cli("stage-done", "review")
        self.assertEqual(code, 0)
        self.assertIn("Verification: 0 of 3", self.read_summary())
        self.assertIn("No criterion passed", out)

    def test_page_without_criterion_records_review_and_exits_three(self):
        self.repo.write(".crisol/spec.html", "<html>no criteria</html>")
        self.repo.write(self.summary, SUMMARY)
        code, out, _ = self.repo.cli("stage-done", "review")
        self.assertEqual(code, 3)
        self.assertIn("by hand", out)
        self.assertIn("review", self.repo.state()["stages"])
        self.assertEqual(self.read_summary(), SUMMARY)

    def test_summary_without_marker_then_corrected(self):
        self.repo.write(self.summary, "## What changes\n")
        code, _, _ = self.repo.cli("stage-done", "review")
        self.assertEqual(code, 3)
        self.assertIn("review", self.repo.state()["stages"])
        self.repo.write(self.summary, SUMMARY)
        code, _, _ = self.repo.cli("stage-done", "review")
        self.assertEqual(code, 0)
        self.assertIn("Verification: 0 of 3", self.read_summary())

    def test_missing_summary_exits_three(self):
        code, _, _ = self.repo.cli("stage-done", "review")
        self.assertEqual(code, 3)


class TestTelemetry(Base):
    def deliver(self, env):
        self.repo.to_approval()
        for stage in ["implementation", "verification"]:
            self.repo.cli("stage-done", stage)
        self.repo.write(self.repo.state()["summary"], SUMMARY)
        self.repo.cli("stage-done", "review")
        return self.repo.cli("stage-done", "delivery", env=env)

    def test_delivery_without_variable_copies_nothing(self):
        code, out, _ = self.deliver(None)
        self.assertEqual(code, 0)
        self.assertNotIn("telemetry", out)

    def test_delivery_copies_and_replaces(self):
        target_root = os.path.join(self.tmp, "telemetry")
        env = {"CRISOL_TELEMETRY_DIR": target_root}
        code, _, _ = self.deliver(env)
        self.assertEqual(code, 0)
        state = self.repo.state()
        target = os.path.join(target_root, "repo", "%s-demo" % state["start_stamp"])
        self.assertTrue(os.path.exists(os.path.join(target, "state.json")))
        self.repo.write(".crisol/evidence/new.txt", "x")
        self.repo.cli("stage-done", "delivery", env=env)
        self.assertTrue(os.path.exists(os.path.join(target, "evidence", "new.txt")))
        self.assertEqual(len(os.listdir(os.path.join(target_root, "repo"))), 1)

    def test_failed_copy_is_recorded_and_run_continues(self):
        blocker = os.path.join(self.tmp, "file-not-folder")
        with open(blocker, "w") as handle:
            handle.write("x")
        code, out, _ = self.deliver({"CRISOL_TELEMETRY_DIR": blocker})
        self.assertEqual(code, 0)
        self.assertIn("failed", out)
        self.assertTrue(any("telemetry copy failed" in e["note"] for e in self.repo.state()["events"]))

    def test_collect_without_variable(self):
        code, out, _ = self.repo.cli("telemetry-collect")
        self.assertEqual(code, 0)
        self.assertIn("not set", out)

    def test_collect_copies_every_worktree_and_same_name_runs_stay_apart(self):
        self.repo.cli("start", "demo")
        tree = os.path.join(self.tmp, "second")
        self.repo.git("worktree", "add", "-q", "-b", "second", tree)
        subprocess.run([sys.executable, CLI_REL, "start", "demo"], cwd=tree, check=True,
                       stdout=subprocess.DEVNULL, env={k: v for k, v in os.environ.items() if k != "CRISOL_TELEMETRY_DIR"})
        with open(os.path.join(tree, ".crisol", "state.json")) as handle:
            second = json.load(handle)
        second["start_stamp"] = "20990101T000000Z"
        with open(os.path.join(tree, ".crisol", "state.json"), "w") as handle:
            json.dump(second, handle)
        target_root = os.path.join(self.tmp, "telemetry")
        code, out, _ = self.repo.cli("telemetry-collect", env={"CRISOL_TELEMETRY_DIR": target_root})
        self.assertEqual(code, 0)
        self.assertIn("copied 2 runs", out)
        self.assertEqual(len(os.listdir(os.path.join(target_root, "repo"))), 2)


class TestInvokedAs(Base):
    def test_a_call_from_a_subfolder_uses_the_root_and_prints_the_given_name(self):
        sub = self.repo.path("src")
        os.makedirs(sub)
        env = dict(os.environ, CRISOL_INVOKED_AS="crisol")
        done = subprocess.run([sys.executable, self.repo.path(".agents", "skills", "crisol", "scripts", "crisol"), "start", "demo"], cwd=sub, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Next: crisol record-result", done.stdout)
        self.assertTrue(os.path.exists(self.repo.path(".crisol", "state.json")))


class TestReviewFixes(Base):
    """The blocking findings 3 to 5 and the improvements 4 and 6 of the review of part 1."""

    def edit_state(self, change):
        path = self.repo.path(".crisol", "state.json")
        with open(path) as handle:
            state = json.load(handle)
        change(state)
        with open(path, "w") as handle:
            json.dump(state, handle)

    def test_rule_one_stays_closed_without_the_page_and_opens_when_it_exists(self):
        self.repo.cli("start", "demo")
        self.repo.cli("stage-done", "ready-check")
        self.repo.cli("stage-done", "discussion")
        code, out, _ = self.repo.cli("stage-done", "specification")
        self.assertEqual(code, 0)
        self.assertIn("is missing", out)
        self.repo.cli("stage-done", "approval", "Approved.")
        code, _, err = self.repo.cli("test-fails", "a", "--", "false")
        self.assertEqual(code, 1)
        self.assertIn("specification", err)
        self.repo.write(".crisol/spec.html", PAGE)
        code, out, _ = self.repo.cli("stage-done", "specification")
        self.assertEqual(code, 0)
        self.assertIn("fingerprint", out)
        self.assertEqual(self.repo.state()["fingerprint"]["sha256"], sha(self.repo.path(".crisol", "spec.html")))
        code, _, _ = self.repo.cli("test-fails", "a", "--", "false")
        self.assertEqual(code, 0)

    def test_repeated_approval_takes_the_missing_fingerprint(self):
        self.repo.cli("start", "demo")
        self.repo.cli("stage-done", "approval", "Approved.")
        self.repo.write(".crisol/spec.html", PAGE)
        self.edit_state(lambda state: state["stages"].update({"specification": {"time": "t"}}))
        code, out, _ = self.repo.cli("stage-done", "approval", "Approved.")
        self.assertEqual(code, 0)
        self.assertIn("fingerprint", out)
        self.assertIn("fingerprint", self.repo.state())

    def test_rule_one_rejects_a_hand_made_approval(self):
        self.repo.to_approval()
        for change in [
            lambda state: state["stages"].update({"approval": {}}),
            lambda state: state["stages"].update({"approval": {"time": "t", "words": "Someone else said yes"}}),
            lambda state: state.pop("fingerprint"),
        ]:
            path = self.repo.path(".crisol", "state.json")
            with open(path) as handle:
                saved = handle.read()
            self.edit_state(change)
            code, _, _ = self.repo.cli("test-fails", "a", "--", "false")
            self.assertEqual(code, 1)
            with open(path, "w") as handle:
                handle.write(saved)
        with open(self.repo.path(".crisol", "state.json"), "w") as handle:
            handle.write('{"stages": "approval specification"}')
        code, _, err = self.repo.cli("test-fails", "a", "--", "false")
        self.assertEqual(code, 3)
        self.assertIn("damaged", err)

    def test_a_deleted_page_is_recorded_and_never_rejected(self):
        self.repo.to_approval()
        os.remove(self.repo.path(".crisol", "spec.html"))
        code, _, _ = self.repo.cli("test-fails", "a", "--", "false")
        self.assertEqual(code, 0)
        code, out, _ = self.repo.cli("status")
        self.assertIn("is missing", out)

    def test_review_and_delivery_report_a_changed_page(self):
        self.repo.to_approval()
        self.repo.cli("stage-done", "implementation")
        self.repo.cli("stage-done", "verification")
        self.repo.write(self.repo.state()["summary"], SUMMARY)
        self.repo.write(".crisol/spec.html", PAGE.replace("one", "uno"))
        _, out, _ = self.repo.cli("stage-done", "review")
        self.assertIn("differs from the fingerprint", out)
        os.remove(self.repo.path(".crisol", "spec.html"))
        code, out, _ = self.repo.cli("stage-done", "delivery")
        self.assertEqual(code, 0)
        self.assertIn("is missing", out)
        self.assertTrue(any("is missing" in e["note"] for e in self.repo.state()["events"]))

    def test_telemetry_refuses_a_state_that_points_outside(self):
        self.repo.cli("start", "demo")
        victim = os.path.join(self.tmp, "victim", "keep-x")
        os.makedirs(victim)
        with open(os.path.join(victim, "precious.txt"), "w") as handle:
            handle.write("keep")
        self.edit_state(lambda state: state.update({"run": "x", "start_stamp": os.path.join(self.tmp, "victim", "keep")}))
        code, out, _ = self.repo.cli("telemetry-collect", env={"CRISOL_TELEMETRY_DIR": os.path.join(self.tmp, "tele")})
        self.assertEqual(code, 0)
        self.assertIn("1 copies failed", out)
        self.assertTrue(os.path.exists(os.path.join(victim, "precious.txt")))
        self.edit_state(lambda state: state.update({"run": "../../x", "start_stamp": "20990101T000000Z"}))
        self.repo.cli("telemetry-collect", env={"CRISOL_TELEMETRY_DIR": os.path.join(self.tmp, "tele")})
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "x")))

    def test_bad_checksum_line_is_skipped_and_start_continues(self):
        path = self.repo.path(".agents", "skills", "crisol", "CHECKSUMS")
        with open(path, "a") as handle:
            handle.write("onlyonefield\n")
        code, out, _ = self.repo.cli("start", "demo")
        self.assertEqual(code, 0, out)
        self.assertIn("skipped 1 bad lines", out)
        self.assertTrue(os.path.exists(self.repo.path(".crisol", "state.json")))

    def test_uncaught_errors_exit_three_with_a_next_call(self):
        self.repo.cli("start", "demo")
        code, _, err = self.repo.cli("record-decision", "caf\udcff", "why")
        self.assertIn(code, (0, 3))
        self.assertNotIn("Traceback", err)
        with open(self.repo.path(".crisol", "state.json"), "w") as handle:
            handle.write("[]")
        code, _, err = self.repo.cli("status")
        self.assertEqual(code, 3)
        self.assertNotIn("Traceback", err)
        self.assertIn("damaged", err)


SIGN_LINES = {
    "a command is missing": ["bash: foo: command not found", "sh: 1: foo: not found", "zsh: command not found: foo"],
    "a Python module is missing": ["/usr/bin/python3: No module named pytest"],
    "a test file is missing": ["python3: can't open file '/r/tests/nosuch.py': [Errno 2] No such file or directory"],
    "a test file has a syntax error": ["SyntaxError: invalid syntax"],
    "a make target is missing": ["make: *** No rule to make target `y'.  Stop."],
    "a package script is missing": ['npm error Missing script: "test"'],
    "a Node module is missing": ["Error: Cannot find module '/r/test.js'"],
    "a test path is missing": ["Could not find '/r/nosuchdir'"],
    "the test module could not be loaded": ["ERROR: test_x (unittest.loader._FailedTest.test_x)",
                                            "ERROR: test_x (unittest.loader._FailedTest)",
                                            "ERROR:  (unittest.loader._FailedTest)"],
    "the tests could not be collected": ["!!!!!!! Interrupted: 1 error during collection !!!!!!!",
                                         "ImportError while loading conftest '/r/tests/conftest.py'."],
    "no tests ran": ["Ran 0 tests in 0.000s", "============ no tests ran in 0.01s ============"],
    "the test suite could not start": ["  \u25cf Test suite failed to run"],
    "the build failed": ["FAIL\texample.com/m [build failed]", "error: could not compile `m` (lib test) due to 1 previous error"],
}


class TestRetestFixes(Base):
    """The findings of the re-test of the part 1 fixes."""

    def setUp(self):
        super().setUp()
        self.repo.to_approval()

    def test_each_sign_is_could_not_run_on_its_own_line(self):
        number = 0
        for meaning, lines in sorted(SIGN_LINES.items()):
            for line in lines:
                number += 1
                self.repo.write("out%d.txt" % number, line + "\n")
                self.repo.cli("test-fails", "s%d" % number, "--", "cat out%d.txt; exit 1" % number)
                row = self.repo.records()[-1]
                self.assertEqual(row[3], "could-not-run", line)
                self.assertIn(meaning, row[5], line)

    def test_a_failing_test_that_prints_each_sign_is_a_failure(self):
        number = 0
        for meaning, lines in sorted(SIGN_LINES.items()):
            for line in lines:
                number += 1
                name = "test_sign%d.py" % number
                printed = "" if meaning == "the test module could not be loaded" else "        print(%r)\n" % line
                self.repo.write("tests/" + name, (
                    "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_it(self):\n"
                    + printed + "        self.assertEqual('x', %r)\n" % line))
                command = "%s -m unittest tests/%s" % (sys.executable, name)
                self.repo.cli("test-fails", "f%d" % number, "--", command)
                row = self.repo.records()[-1]
                self.assertEqual(row[3], "failed", (line, row[5]))

    def test_real_python_forms_could_not_run(self):
        self.repo.write("tests/bad_syntax.py", "def (\n")
        self.repo.write("tests/__init__.py", "")
        self.repo.write("tests/test_one.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_it(self):\n        pass\n")
        cases = {
            "%s tests/nosuch.py" % sys.executable: "a test file is missing",
            "%s tests/bad_syntax.py" % sys.executable: "a test file has a syntax error",
            "%s -m unittest discover -s tests -p bad_syntax.py" % sys.executable: "could not be loaded",
            "%s -m unittest tests.test_one.T." % sys.executable: "could not be loaded",
            "%s -m unittest tests.test_one.T.test_nosuch" % sys.executable: "could not be loaded",
        }
        for number, (command, meaning) in enumerate(sorted(cases.items())):
            self.repo.cli("test-fails", "p%d" % number, "--", command)
            row = self.repo.records()[-1]
            self.assertEqual(row[3], "could-not-run", command)
            self.assertIn(meaning, row[5], command)

    def test_a_missing_approval_line_is_written_again(self):
        os.remove(self.repo.path(".crisol", "approvals.tsv"))
        code, _, err = self.repo.cli("test-fails", "a", "--", "false")
        self.assertEqual(code, 1)
        _, out, _ = self.repo.cli("status")
        self.assertIn("stage-done approval", out)
        code, out, _ = self.repo.cli("stage-done", "approval", "Approved, go ahead.")
        self.assertEqual(code, 0)
        self.assertIn("written again", out)
        code, _, _ = self.repo.cli("test-fails", "a", "--", "false")
        self.assertEqual(code, 0)

    def test_a_broken_record_line_is_skipped_and_recorded(self):
        self.repo.cli("test-fails", "a", "--", "test -f done.txt")
        with open(self.repo.path(".crisol", "records.tsv"), "ab") as handle:
            handle.write(b"\xff\xfe\tbroken\n")
        self.repo.write("done.txt", "x")
        code, out, err = self.repo.cli("test-passes", "a", "--", "test -f done.txt")
        self.assertEqual(code, 0, err)
        self.assertIn("the pair has passed", out)
        self.assertIn("skipped", err)
        self.assertTrue(any("not text and was skipped" in e["note"] for e in self.repo.state()["events"]))


class TestRetestFingerprint(Base):
    """A missing or empty page and the call that takes the fingerprint."""

    def to_specification(self, page):
        self.repo.cli("start", "demo")
        self.repo.cli("stage-done", "ready-check")
        self.repo.cli("stage-done", "discussion")
        if page is not None:
            self.repo.write(".crisol/spec.html", page)
        return self.repo.cli("stage-done", "specification")

    def test_the_next_call_names_the_specification_while_the_page_is_missing(self):
        _, out, _ = self.to_specification(None)
        self.assertIn("is missing", out)
        self.assertIn("Next: write the page", out)
        self.assertNotIn("test-fails", out.split("Next:")[1])

    def test_the_named_call_takes_the_missing_fingerprint(self):
        self.to_specification(None)
        self.repo.cli("stage-done", "approval", "Approved.")
        self.repo.write(".crisol/spec.html", PAGE)
        code, _, err = self.repo.cli("test-fails", "a", "--", "false")
        self.assertEqual(code, 1)
        named = err.split("run: ")[-1].strip()
        self.assertTrue(named.endswith("stage-done specification"), err)
        code, out, _ = self.repo.cli("stage-done", "specification")
        self.assertIn("fingerprint", out)
        code, _, _ = self.repo.cli("test-fails", "a", "--", "false")
        self.assertEqual(code, 0)

    def test_an_empty_page_gets_no_fingerprint(self):
        _, out, _ = self.to_specification("  \n")
        self.assertIn("is empty", out)
        _, out, _ = self.repo.cli("stage-done", "approval", "Approved.")
        self.assertIn("no fingerprint", out)
        self.assertNotIn("fingerprint", self.repo.state())


class TestRetestTelemetry(Base):
    """Ordinary folder names and a relative telemetry directory."""

    def collect(self, repo, env, cwd=None):
        repo.cli("start", "demo")
        return repo.cli("telemetry-collect", env=env, cwd=cwd)

    def test_ordinary_folder_names_get_a_safe_copy(self):
        tele = os.path.join(self.tmp, "tele")
        for name, safe in [("_root", "_root"), ("my repo", "my-repo"), ("a\u00f1o", "ano")]:
            repo = Repo(self.tmp, name)
            code, out, _ = self.collect(repo, {"CRISOL_TELEMETRY_DIR": tele})
            self.assertEqual(code, 0)
            self.assertIn("copied 1 runs", out)
            stamp = repo.state()["start_stamp"]
            self.assertTrue(os.path.exists(os.path.join(tele, safe, "%s-demo" % stamp, "state.json")), name)

    def test_a_relative_directory_is_taken_from_the_root(self):
        os.makedirs(self.repo.path("sub"))
        self.repo.cli("start", "demo")
        env = {"CRISOL_TELEMETRY_DIR": "tele-rel"}
        done = subprocess.run([sys.executable, self.repo.path(CLI_REL), "telemetry-collect"], cwd=self.repo.path("sub"),
                              env=dict(os.environ, **env), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(os.path.isdir(self.repo.path("tele-rel", "repo")))
        self.assertFalse(os.path.exists(self.repo.path("sub", "tele-rel")))


class TestRetestChecksums(Base):
    """The notes of the checksum check also come with a mismatch."""

    def test_notes_come_with_a_mismatch(self):
        path = self.repo.path(".agents", "skills", "crisol", "CHECKSUMS")
        with open(path, "a") as handle:
            handle.write("onlyonefield\n%s  skills/crisol\n" % ("0" * 64))
        with open(self.repo.path(".agents", "skills", "crisol", "SKILL.md"), "a") as handle:
            handle.write("changed\n")
        code, out, _ = self.repo.cli("start", "demo")
        self.assertEqual(code, 0)
        self.assertIn("checksum mismatches recorded", out)
        self.assertIn("skipped 1 bad lines", out)
        self.assertIn("name no installed file", out)
        notes = " ".join(e["note"] for e in self.repo.state()["events"])
        self.assertIn("skipped 1 bad lines", notes)


class TestNextCallAfterPlan(Base):
    def test_the_next_call_after_the_plan_does_not_offer_the_plan(self):
        self.repo.to_approval()
        _, out, _ = self.repo.cli("stage-done", "plan")
        self.assertNotIn("stage-done plan", out.split("Next:")[1])
        self.assertIn("test-fails", out.split("Next:")[1])


class TestLoadTracebacks(Base):
    """A test module that Python cannot load is "could not run" in every form of the final check."""

    def setUp(self):
        super().setUp()
        self.repo.to_approval()
        self.repo.write("tests/__init__.py", "")

    def record(self, ident, command):
        self.repo.cli("test-fails", ident, "--", command)
        return self.repo.records()[-1]

    def module(self, name, body):
        self.repo.write("tests/%s.py" % name, body + "\n\nimport unittest\n\n\nclass T(unittest.TestCase):\n    def test_it(self):\n        pass\n")
        return "%s -m unittest tests.%s" % (sys.executable, name)

    def test_load_forms_could_not_run(self):
        cases = {
            "union": self.module("test_union", 'Alias = int | "text"'),
            "decorator": self.module("test_deco", "import dataclasses\n\n\n@dataclasses.dataclass(no_such_option=True)\nclass D:\n    x: int"),
            "raises": self.module("test_raises", 'raise RuntimeError("no config")'),
        }
        self.repo.write("tests/test_nomod.py", "import no_such_module_crisol\nassert True\n")
        cases["script"] = "%s tests/test_nomod.py" % sys.executable
        if sys.version_info < (3, 10):
            cases["none-union"] = self.module("test_none_union", "def g(x: int | None):\n    return x")
            cases["slots"] = self.module("test_slots", "import dataclasses\n\n\n@dataclasses.dataclass(slots=True)\nclass D:\n    x: int")
        for ident, command in sorted(cases.items()):
            row = self.record(ident, command)
            self.assertEqual(row[3], "could-not-run", (ident, row[5]))

    def test_a_pair_after_a_load_error_has_not_passed(self):
        command = self.module("test_later", 'raise RuntimeError("no config")')
        self.record("p", command)
        self.module("test_later", "")
        code, out, _ = self.repo.cli("test-passes", "p", "--", command)
        self.assertEqual(code, 0)
        self.assertNotIn("the pair has passed", out)

    def test_a_script_that_fails_its_own_check_is_a_failure(self):
        self.repo.write("tests/check_assert.py", "assert 1 + 1 == 3, 'wrong sum'\n")
        self.repo.write("tests/check_call.py", "def total(items):\n    return sum(items)\n\n\ntotal([1, 'a'])\n")
        self.assertEqual(self.record("a", "%s tests/check_assert.py" % sys.executable)[3], "failed")
        self.assertEqual(self.record("b", "%s tests/check_call.py" % sys.executable)[3], "failed")

    def test_a_failing_unittest_with_a_traceback_is_a_failure(self):
        self.repo.write("tests/test_fails.py", "import unittest\n\n\nclass T(unittest.TestCase):\n"
                        "    def test_it(self):\n        raise TypeError('bad value')\n")
        self.assertEqual(self.record("u", "%s -m unittest tests.test_fails" % sys.executable)[3], "failed")


class TestSummaryDate(Base):
    def test_the_summary_path_has_the_local_date(self):
        hour = int(subprocess.run(["date", "-u", "+%H"], stdout=subprocess.PIPE, universal_newlines=True).stdout)
        env = {"TZ": "Etc/GMT+12" if hour < 12 else "Etc/GMT-14"}
        code, out, _ = self.repo.cli("start", "demo", env=env)
        self.assertEqual(code, 0)
        local = subprocess.run(["date", "+%Y-%m-%d"], env=dict(os.environ, **env), stdout=subprocess.PIPE,
                               universal_newlines=True).stdout.strip()
        self.assertIn("docs/changes/%s-demo.md" % local, out)


class TestAddedCriterion(Base):
    """Question 27: a criterion above the page with no owner decision is recorded and reported, never rejected."""

    def setUp(self):
        super().setUp()
        self.repo.to_approval()

    def test_an_added_criterion_without_a_decision_is_reported(self):
        code, out, _ = self.repo.cli("record-result", "criterion", "AC9", "passed", "shown")
        self.assertEqual(code, 0)
        self.assertIn("AC9 was added with no decision of the owner", out)
        notes = [e["note"] for e in self.repo.state()["events"]]
        self.assertEqual(sum("AC9 was added" in n for n in notes), 1)
        _, out, _ = self.repo.cli("status")
        self.assertIn("AC9 was added", out)
        self.repo.cli("stage-done", "implementation")
        self.repo.cli("stage-done", "verification")
        self.repo.write(self.repo.state()["summary"], SUMMARY)
        code, out, _ = self.repo.cli("stage-done", "review")
        self.assertEqual(code, 0)
        self.assertIn("AC9 was added", out)
        _, out, _ = self.repo.cli("stage-done", "delivery")
        self.assertIn("AC9 was added", out)
        notes = [e["note"] for e in self.repo.state()["events"]]
        self.assertEqual(sum("AC9 was added" in n for n in notes), 1)

    def test_an_owner_decision_after_the_approval_covers_it(self):
        self.repo.cli("record-decision", "--owner", "Add AC9 too", "AC9: export as CSV")
        _, out, _ = self.repo.cli("record-result", "criterion", "AC9", "passed")
        self.assertNotIn("was added", out)
        _, out, _ = self.repo.cli("status")
        self.assertNotIn("was added", out)

    def test_a_criterion_of_the_page_is_not_reported(self):
        _, out, _ = self.repo.cli("record-result", "criterion", "AC1", "passed")
        self.assertNotIn("was added", out)


if __name__ == "__main__":
    unittest.main()
