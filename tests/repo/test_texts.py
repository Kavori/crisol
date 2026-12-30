"""Tests of the texts of the skills. Run: python3 -m unittest discover -s tests/repo"""

import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILLS = os.path.join(REPO, "skills")
CRISOL = os.path.join(SKILLS, "crisol")
REFS = os.path.join(CRISOL, "references")
WRITING = os.path.join(SKILLS, "crisol-writing")
STANDARDS = ["comments", "titles", "sql-tables", "http-api", "layering"]


def read(path):
    """Return the text of a file."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def front_matter(text):
    """Return the front matter of a skill file as a dict of its top-level keys."""
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    fields = {}
    for line in match.group(1).split("\n"):
        key = re.match(r"([A-Za-z0-9_-]+):\s*(.*)$", line)
        if key:
            fields[key.group(1)] = key.group(2).strip().strip('"')
    return fields


def skill_files():
    """Return the paths of every file of the two skills, relative to their skill folder."""
    found = []
    for skill in (CRISOL, WRITING):
        for folder, _, files in os.walk(skill):
            for name in files:
                if name.startswith(".") or name.endswith(".pyc"):
                    continue
                path = os.path.join(folder, name)
                found.append((skill, os.path.relpath(path, skill)))
    return found


class TestReferenceFiles(unittest.TestCase):
    def test_every_standard_and_the_checklist_exist(self):
        for topic in STANDARDS:
            self.assertTrue(os.path.isfile(os.path.join(REFS, "standard-%s.md" % topic)), topic)
        self.assertTrue(os.path.isfile(os.path.join(REFS, "repository-checklist.md")))

    def test_no_reference_file_names_another_file_of_the_skill(self):
        names = set()
        for skill, rel in skill_files():
            names.add(rel)
            stem, ext = os.path.splitext(os.path.basename(rel))
            if ext:
                names.add(os.path.basename(rel))
                if "-" in stem:
                    names.add(stem)
        for name in sorted(os.listdir(REFS)):
            text = read(os.path.join(REFS, name))
            own = {name, os.path.splitext(name)[0], "references/" + name}
            for other in sorted(names - own):
                pattern = r"(?<![\w.-])%s(?![\w-])" % re.escape(other)
                self.assertIsNone(re.search(pattern, text), "%s names %s" % (name, other))

    def test_no_reference_file_links_outside(self):
        for name in sorted(os.listdir(REFS)):
            text = read(os.path.join(REFS, name))
            self.assertIsNone(re.search(r"\]\((?!#)[^)]+\)", text), name)

    def test_each_standard_has_one_block_with_a_weight_line(self):
        for topic in STANDARDS:
            text = read(os.path.join(REFS, "standard-%s.md" % topic))
            blocks = re.findall(r"```[^\n]*\n(.*?)```", text, re.S)
            self.assertGreaterEqual(len(blocks), 1, topic)
            self.assertIn("\nWeight:", blocks[0], topic)
            self.assertRegex(blocks[0].split("\n")[1], r"^1\. ", topic)

    def test_checklist_has_ten_items(self):
        text = read(os.path.join(REFS, "repository-checklist.md"))
        rows = re.findall(r"^\| (\d+) \|", text, re.M)
        self.assertEqual(rows, [str(n) for n in range(1, 11)])


class TestWritingSkill(unittest.TestCase):
    def test_front_matter(self):
        fields = front_matter(read(os.path.join(WRITING, "SKILL.md")))
        self.assertIsNotNone(fields)
        self.assertEqual(fields.get("name"), "crisol-writing")
        self.assertEqual(fields.get("name"), os.path.basename(WRITING))
        self.assertTrue(fields.get("description"))
        self.assertLess(len(fields["description"]), 1024)
        self.assertNotIn("disable-model-invocation", fields)

    def test_source_names_the_version_and_the_commit(self):
        text = read(os.path.join(WRITING, "SOURCE.md"))
        self.assertIn("0.15.51", text)
        self.assertIn("515153c48278e228906827ef27ff4b20584603b8", text)
        self.assertIn("## Edits", text)

    def test_licence_notice_is_kept(self):
        text = read(os.path.join(WRITING, "LICENSE"))
        self.assertTrue(text.startswith("MIT License"))
        self.assertIn("Copyright (c) 2026 Lauren Tan", text)

    def test_signs_keep_their_numbers(self):
        text = read(os.path.join(WRITING, "SKILL.md"))
        part = text[text.index("## Signs of machine-written text"):]
        numbers = [int(n) for n in re.findall(r"^(\d+)\. ", part, re.M)]
        self.assertEqual(numbers, [3, 5] + list(range(7, 21)) + list(range(22, 34)))


class TestPicture(unittest.TestCase):
    def test_the_picture_styles_each_class_that_it_uses(self):
        text = read(os.path.join(REPO, "docs", "run-lifecycle.svg"))
        style = text[text.index("<style>"):text.index("</style>")]
        used = {name for value in re.findall(r'class="([^"]+)"', text) for name in value.split()}
        self.assertGreater(len(used), 0)
        for name in sorted(used):
            self.assertRegex(style, r"\.%s \{" % re.escape(name))


if __name__ == "__main__":
    unittest.main()
