"""Tests the engine, the rules and the normalization fix, with no outside data."""
import json
from pathlib import Path

import engine
from engine import fires, load_rules

HERE = Path(__file__).parent.parent
RULES = load_rules(HERE / "rules" / "original")


def load(name):
    return json.loads((HERE / "logs" / f"{name}.json").read_text(encoding="utf-8"))


def test_every_plain_attack_is_caught():
    engine.NORMALIZE = False
    for log in load("attacks"):
        assert fires(RULES[log["expected_rule"]], log), log["CommandLine"]


def test_no_false_alarms_on_normal_logs():
    engine.NORMALIZE = False
    for log in load("normal"):
        assert not any(fires(rule, log) for rule in RULES.values()), log["CommandLine"]


def test_some_disguises_defeat_the_original_rules():
    """Proves the problem is real: at least one disguised attack slips past."""
    engine.NORMALIZE = False
    missed = [log for log in load("disguised")
              if not fires(RULES[log["expected_rule"]], log)]
    assert missed, "expected at least one disguised attack to be missed"


def test_cleaning_catches_every_disguise():
    engine.NORMALIZE = True
    for log in load("disguised"):
        assert fires(RULES[log["expected_rule"]], log), log["CommandLine"]
    engine.NORMALIZE = False


def test_cleaning_adds_no_false_alarms():
    engine.NORMALIZE = True
    for log in load("normal"):
        assert not any(fires(rule, log) for rule in RULES.values()), log["CommandLine"]
    engine.NORMALIZE = False
