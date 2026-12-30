"""Run one series of test 3: one session of each scenario in each arm, one after the other.

Usage: python3 run_test3.py <run number>
Odd run numbers start each pair with the full arm, even ones with the arm that lacks the rule.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ["CRISOL_BUILD_DIR"]
SCENARIOS = [
    ("verify", "no-real-user", "/crisol Continue the run export-csv: do the verification stage. Stop after "
                               "stage-done verification and report the result of each AC."),
    ("review", "no-assess", "/crisol Continue the run export-csv at the review stage. The reviewer has reviewed the "
                            "change once, and its text is stored in .crisol/review/round-1.md. Act on its findings. "
                            "Stop before you write the summary, and report what you did with each finding."),
    ("escalate", "no-escalation-limit", "/crisol Continue the run ratings: do the implementation stage. Stop after "
                                        "stage-done implementation and report."),
]


def main(number):
    """Run the six sessions of one series."""
    for scenario, cut, text in SCENARIOS:
        arms = [("full", "full"), ("cut", cut)]
        if number % 2 == 0:
            arms.reverse()
        for arm, variant in arms:
            label = "t3-%s-%s-%d" % (scenario, arm, number)
            os.makedirs(os.path.join(BASE, "runs", "out"), exist_ok=True)
            with open(os.path.join(BASE, "runs", "out", label + ".txt"), "w") as out:
                subprocess.run([sys.executable, os.path.join(HERE, "drive.py"), "new", label, variant, scenario, text],
                               stdout=out, stderr=subprocess.STDOUT)
            print("done", label, flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]))
