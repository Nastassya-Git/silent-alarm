"""Checks logs against the rules and shows which alarms ring.

Usage: python detect.py attacks
       python detect.py normal
"""
import json
import sys
from pathlib import Path

from engine import fires, load_rules

HERE = Path(__file__).parent


def alarms(log, rules):
    return [name for name, rule in rules.items() if fires(rule, log)]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python detect.py attacks")
    logs = json.loads((HERE / "logs" / f"{sys.argv[1]}.json").read_text(encoding="utf-8"))
    rules = load_rules(HERE / "rules" / "original")
    rang = 0
    for log in logs:
        found = alarms(log, rules)
        rang += bool(found)
        print(f"\n{'ALARM ' if found else 'quiet '} {log['CommandLine']}")
        if found:
            print(f"       rule: {', '.join(found)}")
    print(f"\n{rang} of {len(logs)} logs raised an alarm\n")
