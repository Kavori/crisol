"""Compare the writing skill with its source, pstack 0.15.51, after the edits that SOURCE.md lists.

Usage: python3 tests/repo/compare_sources.py <pstack folder>

The pstack folder is the folder pstack/ in a clone of https://github.com/cursor/plugins,
at the commit that skills/crisol-writing/SOURCE.md names. The script prints one line per
file and exits 1 when a file differs from its source.
"""

import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WRITING = os.path.join(REPO, "skills", "crisol-writing")


def read(path):
    """Return the text of a file."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def check(name, ok, detail=""):
    """Print one result line and return whether it passed."""
    print("%s %s%s" % ("same   " if ok else "DIFFERS", name, ": " + detail if detail else ""))
    return ok


def build_writing(pstack):
    """Apply the edits that SOURCE.md lists to the two source skills."""
    tw = read(os.path.join(pstack, "skills", "technical-writing", "SKILL.md")).split("---\n", 2)[2].lstrip("\n")
    un = read(os.path.join(pstack, "skills", "unslop", "SKILL.md")).split("---\n", 2)[2].lstrip("\n")
    tw = tw.replace("# Technical writing\n\n", "# Crisol writing\n\n{INTRO}\n\n## Technical writing\n\n", 1)
    tw = re.sub(r"^## (?!Technical writing)", "### ", tw, flags=re.M)
    tw = tw.replace("the **unslop** skill to every doc", "the signs of machine-written text below to every text")
    tw = tw.replace("That skill owns", "That list owns").replace("swarm logs", "logs")
    tw = tw.replace("Indent code snippets with tabs. ", "")
    un = un.replace("# Unslop\n", "## Signs of machine-written text\n", 1).replace("other skills cite", "other texts cite")
    return tw.rstrip("\n") + "\n\n" + un.rstrip("\n") + "\n"


def compare_writing(pstack):
    """Compare the writing skill with the sources after the listed edits."""
    copy = read(os.path.join(WRITING, "SKILL.md")).split("---\n", 2)[2].lstrip("\n")
    intro = copy[len("# Crisol writing\n\n"):copy.index("\n\n## Technical writing\n")]
    expected = build_writing(pstack).replace("{INTRO}", intro)
    results = [check("crisol-writing/SKILL.md, body after the listed edits", expected == copy)]
    licence = read(os.path.join(pstack, "LICENSE")) == read(os.path.join(WRITING, "LICENSE"))
    results.append(check("crisol-writing/LICENSE", licence))
    return results


def main(argv):
    """Run the comparison."""
    if len(argv) != 1:
        print(__doc__)
        return 2
    results = compare_writing(argv[0])
    print("%d of %d texts match their source" % (sum(results), len(results)))
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
