"""A small alarm system that reads Sigma rules.

It supports the parts of Sigma that the rules in this project use, and stops with
an error if a rule needs anything else.
"""
import re
from fnmatch import fnmatch
from pathlib import Path

import yaml

from normalize import clean


def load_rules(folder):
    """Return {short name: rule} for every rule file in a folder."""
    return {path.stem: yaml.safe_load(path.read_text(encoding="utf-8"))
            for path in sorted(Path(folder).glob("*.yml"))}


NORMALIZE = False  # when True, clean the CommandLine before matching


def check_field(key, wanted, log):
    """Example: key 'CommandLine|contains' checks if the command contains a word."""
    field, *options = key.split("|")
    unknown = set(options) - {"contains", "startswith", "endswith", "all"}
    if unknown:
        raise ValueError(f"This engine does not support: {unknown}")
    text = str(log.get(field, "")).lower()  # Sigma ignores upper and lower case
    if NORMALIZE and field == "CommandLine":
        text = clean(text)
    results = []
    for value in wanted if isinstance(wanted, list) else [wanted]:
        value = str(value).lower()
        if "*" in value or "?" in value:
            raise ValueError("This engine does not support wildcards")
        if "contains" in options:
            results.append(value in text)
        elif "startswith" in options:
            results.append(text.startswith(value))
        elif "endswith" in options:
            results.append(text.endswith(value))
        else:
            results.append(text == value)
    return all(results) if "all" in options else any(results)


def check_block(block, log):
    """A list means 'any of these'. A group of fields means 'all of these'."""
    if isinstance(block, list):
        return any(check_block(item, log) for item in block)
    return all(check_field(key, wanted, log) for key, wanted in block.items())


def fires(rule, log):
    """Return True if this rule raises an alarm for this log."""
    detection = dict(rule["detection"])
    condition = detection.pop("condition")
    results = {name: check_block(block, log) for name, block in detection.items()}

    words = re.findall(r"\(|\)|[\w*]+", condition)
    position = 0

    def take():
        nonlocal position
        position += 1
        return words[position - 1]

    def peek():
        return words[position] if position < len(words) else ""

    def read_or():
        answer = read_and()
        while peek() == "or":
            take()
            answer = read_and() or answer
        return answer

    def read_and():
        answer = read_one()
        while peek() == "and":
            take()
            answer = read_one() and answer
        return answer

    def read_one():
        word = take()
        if word == "not":
            return not read_one()
        if word == "(":
            answer = read_or()
            take()  # the closing bracket
            return answer
        if word in ("1", "all") and peek() == "of":
            take()
            pattern = take()
            group = [result for name, result in results.items() if fnmatch(name, pattern)]
            return any(group) if word == "1" else all(group)
        return results[word]

    answer = read_or()
    if position != len(words):
        raise ValueError(f"Could not read the condition: {condition}")
    return answer
