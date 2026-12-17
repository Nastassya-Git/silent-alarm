"""Makes slightly changed versions of each attack, to test whether alarms still fire.

Each change keeps the command working but alters how it looks. This is what a real
attacker does to slip past simple detection rules.

Usage: python disguise.py
"""
import json
from pathlib import Path

HERE = Path(__file__).parent


def add_quotes(command):
    """Wrap the first word (the flag) in quotes: /create -> "/create"."""
    parts = command.split(" ", 2)
    for i, part in enumerate(parts):
        if part.startswith("/") or part.startswith("-"):
            parts[i] = f'"{part}"'
            break
    return " ".join(parts)


def extra_spaces(command):
    """Put two spaces between words instead of one."""
    return command.replace(" ", "  ")


def change_case(command):
    """Swap the case of the command, so DELETE instead of delete."""
    # Keep the file path readable by only changing the part after the first space.
    program, _, rest = command.partition(" ")
    return program + " " + rest.swapcase() if rest else command


def caret_breaks(command):
    """Insert ^ characters, which Windows ignores: del^ete -> delete."""
    # Put a caret inside the first long word after the program name.
    program, _, rest = command.partition(" ")
    words = rest.split(" ")
    for i, word in enumerate(words):
        if len(word) >= 5 and word.isalpha():
            words[i] = word[:2] + "^" + word[2:]
            break
    return program + " " + " ".join(words) if rest else command


DISGUISES = {
    "quotes": add_quotes,
    "spaces": extra_spaces,
    "swapcase": change_case,
    "carets": caret_breaks,
}


def main():
    attacks = json.loads((HERE / "logs" / "attacks.json").read_text(encoding="utf-8"))
    disguised = []
    for attack in attacks:
        for name, change in DISGUISES.items():
            new_log = dict(attack)
            new_log["CommandLine"] = change(attack["CommandLine"])
            new_log["disguise"] = name
            disguised.append(new_log)
    out = HERE / "logs" / "disguised.json"
    out.write_text(json.dumps(disguised, indent=2), encoding="utf-8")
    print(f"Wrote {len(disguised)} disguised attacks to {out.name}")
    for attack in attacks[:1]:
        print(f"\nExample, from: {attack['CommandLine']}")
        for name, change in DISGUISES.items():
            print(f"  {name:10} {change(attack['CommandLine'])}")


if __name__ == "__main__":
    main()
