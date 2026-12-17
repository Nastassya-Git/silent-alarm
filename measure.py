"""Scores the rules against disguised attacks, with and without cleaning the command line.

It also re-checks the normal logs, so a fix that stops attacks but cries wolf is caught.

Usage: python measure.py
"""
import json
from collections import defaultdict
from pathlib import Path

import engine
from engine import fires, load_rules

HERE = Path(__file__).parent


def load(name):
    return json.loads((HERE / "logs" / f"{name}.json").read_text(encoding="utf-8"))


def score(logs, rules, is_attack):
    """For attacks: how many caught. For normal: how many false alarms."""
    if is_attack:
        return sum(fires(rules[log["expected_rule"]], log) for log in logs)
    return sum(any(fires(rule, log) for rule in rules.values()) for log in logs)


def run(normalize):
    engine.NORMALIZE = normalize
    rules = load_rules(HERE / "rules" / "original")
    attacks, disguised, normal = load("attacks"), load("disguised"), load("normal")
    by_disguise = defaultdict(lambda: {"caught": 0, "missed": 0})
    for log in disguised:
        hit = fires(rules[log["expected_rule"]], log)
        by_disguise[log["disguise"]]["caught" if hit else "missed"] += 1
    return {
        "plain": score(attacks, rules, True),
        "plain_total": len(attacks),
        "disguised_caught": sum(d["caught"] for d in by_disguise.values()),
        "disguised_total": len(disguised),
        "false_alarms": score(normal, rules, False),
        "normal_total": len(normal),
        "by_disguise": dict(by_disguise),
    }


def main():
    before, after = run(False), run(True)
    lines = ["# Results", ""]
    lines.append("| Measure | Original rules | After cleaning the command line |")
    lines.append("|---|---|---|")
    lines.append(f"| Plain attacks caught | {before['plain']}/{before['plain_total']} "
                 f"| {after['plain']}/{after['plain_total']} |")
    lines.append(f"| Disguised attacks caught | {before['disguised_caught']}/{before['disguised_total']} "
                 f"| {after['disguised_caught']}/{after['disguised_total']} |")
    lines.append(f"| False alarms on normal logs | {before['false_alarms']}/{before['normal_total']} "
                 f"| {after['false_alarms']}/{after['normal_total']} |")
    lines.append("\n## Disguised attacks caught, by disguise")
    lines.append("| Disguise | Before | After |")
    lines.append("|---|---|---|")
    for name in before["by_disguise"]:
        b = before["by_disguise"][name]
        a = after["by_disguise"][name]
        total = b["caught"] + b["missed"]
        lines.append(f"| {name} | {b['caught']}/{total} | {a['caught']}/{total} |")
    table = "\n".join(lines) + "\n"
    (HERE / "results.md").write_text(table, encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
