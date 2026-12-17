"""Runs every attack, normal and disguised log through the rules, and makes a table.

It answers one question: when an attack is disguised, does its alarm still ring?

Usage: python measure.py
"""
import json
from collections import defaultdict
from pathlib import Path

from engine import fires, load_rules

HERE = Path(__file__).parent


def load(name):
    return json.loads((HERE / "logs" / f"{name}.json").read_text(encoding="utf-8"))


def caught(log, rules):
    """Did the attack's own alarm ring?"""
    return fires(rules[log["expected_rule"]], log)


def main():
    rules = load_rules(HERE / "rules" / "original")
    attacks, disguised = load("attacks"), load("disguised")

    # How many disguised attacks slipped past, grouped by disguise type.
    by_disguise = defaultdict(lambda: {"caught": 0, "missed": 0})
    by_rule = defaultdict(lambda: {"caught": 0, "missed": 0})
    for log in disguised:
        hit = caught(log, rules)
        by_disguise[log["disguise"]]["caught" if hit else "missed"] += 1
        by_rule[log["expected_rule"]]["caught" if hit else "missed"] += 1

    lines = ["# Results (original rules)", ""]
    lines.append("## Plain attacks")
    plain_caught = sum(caught(a, rules) for a in attacks)
    lines.append(f"{plain_caught} of {len(attacks)} plain attacks caught.\n")

    lines.append("## Which disguise defeats the alarms")
    lines.append("| Disguise | Attacks caught | Attacks missed |")
    lines.append("|---|---|---|")
    for name, score in by_disguise.items():
        lines.append(f"| {name} | {score['caught']} | {score['missed']} |")

    lines.append("\n## Which rules are weak")
    lines.append("| Rule | Disguised caught | Disguised missed |")
    lines.append("|---|---|---|")
    for name in sorted(by_rule):
        score = by_rule[name]
        lines.append(f"| {name} | {score['caught']} | {score['missed']} |")

    table = "\n".join(lines) + "\n"
    (HERE / "results.md").write_text(table, encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
