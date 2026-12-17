"""Cleans a command line before the rules look at it.

Attackers hide keywords with quotes and carets:
    "/priv"   ->  /priv
    de^lete   ->  delete

Windows ignores these characters when it runs the command, so a good detection
system should ignore them too. This removes them before matching.
"""


def clean(command: str) -> str:
    return command.replace("^", "").replace('"', "").replace("'", "")
