"""Tests of the entry file, the templates, the agent files and the checksums. Run: python3 -m unittest discover -s tests/repo"""

import json
import os
import re
import subprocess
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILL = os.path.join(REPO, "skills", "crisol")
REFS = os.path.join(SKILL, "references")
ENTRY = os.path.join(SKILL, "SKILL.md")
CLI_PATH = ".agents/skills/crisol/scripts/crisol"
STAGES = ["ready-check", "discussion", "specification", "approval", "plan", "implementation", "verification", "review", "delivery"]
COMMANDS = ["start", "stage-done", "status", "test-fails", "test-passes", "record-result", "record-decision"]


def read(path):
    """Return the text of a file."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


class TestEntryFile(unittest.TestCase):
    def setUp(self):
        self.text = read(ENTRY)

    def test_size(self):
        self.assertLessEqual(len(self.text), 15750)
        self.assertLess(self.text.count("\n"), 500)

    def test_front_matter(self):
        match = re.match(r"---\n(.*?)\n---\n", self.text, re.S)
        self.assertIsNotNone(match)
        head = match.group(1)
        self.assertIn("name: crisol\n", head + "\n")
        self.assertNotIn("disable-model-invocation", head)
        self.assertRegex(head, r'version: "1\.3\.0"')
        description = re.search(r"^description: (.*)$", head, re.M).group(1)
        self.assertLess(len(description), 1024)
        self.assertIn("Start a run yourself for any change you are given, even when the request does not name Crisol", description)
        self.assertIn("stop at the specification page until the owner approves it", description)

    def test_a_given_change_starts_a_run_and_approves_nothing(self):
        body = self.text.split("---\n", 2)[2]
        self.assertIn("Start a run yourself for any change you are given", body)
        self.assertIn("The request for the change is not the approval", body)
        self.assertIn("a request without words of approval does not, however small the change is", body)
        self.assertNotRegex(self.text, r"(?i)own initiative|only when (a person|the owner) asks")

    def test_each_reference_file_is_named(self):
        for name in os.listdir(REFS):
            if name.startswith("standard-"):
                self.assertIn(name, self.text, name)
            else:
                self.assertIn("references/" + name, self.text, name)

    def test_cli_calls_exist(self):
        calls = re.findall(re.escape(CLI_PATH) + r" ([a-z-]+)((?: [^`]*)?)`", self.text)
        self.assertGreater(len(calls), 10)
        used = set()
        for command, rest in calls:
            self.assertIn(command, COMMANDS, command)
            used.add(command)
            words = rest.split()
            if command == "stage-done":
                self.assertIn(words[0], STAGES, rest)
            if command == "record-result":
                self.assertIn(words[0], ["check", "criterion"], rest)
        self.assertEqual(used, set(COMMANDS))
        for stage in STAGES:
            self.assertIn("stage-done " + stage, self.text, stage)

    def test_cli_accepts_each_command_in_help(self):
        out = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "crisol"), "--help"],
                             stdout=subprocess.PIPE, universal_newlines=True).stdout
        for command in COMMANDS:
            self.assertIn("crisol " + command, out)

    def test_the_two_findings_of_test_one(self):
        self.assertIn("Write no test file and no code until the approval is on record", self.text)
        self.assertIn("fails on its assertion", self.text)


class TestTemplates(unittest.TestCase):
    def test_page_template(self):
        text = read(os.path.join(REFS, "spec-page-template.html"))
        parts = re.findall(r'<h2 id="p\d"><span class="n">(\d)</span>([^<]+)</h2>', text)
        self.assertEqual(parts, [("1", "What you get"), ("2", "What we agreed"), ("3", "Acceptance criteria"),
                                 ("4", "Not in this change"), ("5", "The run")])
        fields = re.findall(r"<dt>([^<]+)</dt>", text)
        self.assertEqual(fields, ["Run", "Depth", "Files", "Branch", "Ready check", "Environment", "Tests", "Model",
                                  "Working files", "Estimate", "Method"])
        colour = re.findall(r"<style>\s*:root \{([^}]*)\}", text)[-1]
        self.assertEqual(len(re.findall(r"--[a-z-]+:", colour)), 9)
        self.assertIn("prefers-color-scheme: dark", text)
        self.assertNotRegex(text, r"font-style:\s*italic|<i>|<em>")

    def test_summary_template(self):
        text = read(os.path.join(REFS, "summary-template.md"))
        render = text[text.index("## Rendering on GitLab and GitHub"):text.index("## Pictures and diagrams")]
        self.assertEqual(re.findall(r"^(\d)\. ", render, re.M), [str(n) for n in range(1, 8)])
        for part in ["What changes", "Why", "Verification", "Risk and rollback", "Decisions and findings", "Lessons and debts"]:
            self.assertIn("| %s |" % part, text)
        self.assertIn("<!-- crisol:count ", text)

    def test_reviewer_questions(self):
        text = read(os.path.join(REFS, "reviewer-questions.md"))
        self.assertEqual(len(re.findall(r"^\| (Security|Performance) \d \|", text, re.M)), 9)


class TestAgentsAndChecksums(unittest.TestCase):
    def run_tool(self, name):
        return subprocess.run([sys.executable, os.path.join(REPO, "tools", name), "--check"],
                              stdout=subprocess.PIPE, universal_newlines=True)

    def test_generated_agents_are_current(self):
        done = self.run_tool("build-agents.py")
        self.assertEqual(done.returncode, 0, done.stdout)

    def test_agents_have_no_edit_tool_and_the_right_model_field(self):
        for product in ["claude-code", "grok", "antigravity", "kiro"]:
            folder = os.path.join(REPO, "agents", product)
            names = sorted(os.listdir(folder))
            ext = ".json" if product == "kiro" else ".md"
            self.assertEqual(names, ["crisol-analyzer" + ext, "crisol-reviewer" + ext])
            for name in names:
                text = read(os.path.join(folder, name))
                if product == "kiro":
                    agent = json.loads(text)
                    self.assertEqual(agent["tools"], ["read", "shell"])
                    self.assertNotIn("model", agent)
                    continue
                head = text.split("---\n")[1]
                tools = re.search(r"^tools: (.*)$", head, re.M).group(1)
                self.assertNotRegex(tools, r"(?i)edit|write|search_replace")
                self.assertRegex(tools, r"Bash|run_command|shell")
                if product in ("claude-code", "antigravity"):
                    self.assertIn("model: inherit", head)
                else:
                    self.assertNotIn("model:", head)

    def test_checksums_are_current(self):
        done = self.run_tool("build-checksums.py")
        self.assertEqual(done.returncode, 0, done.stdout)


if __name__ == "__main__":
    unittest.main()
