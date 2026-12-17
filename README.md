# Silent Alarm

![tests](https://github.com/Nastassya-Git/silent-alarm/actions/workflows/tests.yml/badge.svg)

> All logs are sample data. No attack is ever run. The logs are lines of text that describe one.

Security teams use detection rules that raise an alarm when they spot an attack in a computer's logs. This project asks a simple question: **do those alarms still ring if the attacker changes the attack slightly?**

For most of the disguises tested, the answer was no. Then I added a fix that caught every one.

## Results

| Measure | Original rules | After the fix |
|---|---|---|
| Plain attacks caught | 8/8 | 8/8 |
| Disguised attacks caught | **25/32** | **32/32** |
| False alarms on normal logs | 0/16 | 0/16 |

![The fix catches every disguise](images/fix-catches-all.png)

## How it works

- **8 real detection rules** from the public [SigmaHQ](https://github.com/SigmaHQ/sigma) collection, unchanged. See [RULES_CREDIT.md](RULES_CREDIT.md).
- **8 attacks**, one per rule, plus **16 normal logs** that should never alarm.
- **4 disguises** that change how an attack looks without changing what it does.
- A small **engine** that reads the rules, and a **fix** that cleans the command line before matching.

## The disguises

| Disguise | Example | Defeated the original rules? |
|---|---|---|
| Extra spaces | `delete` to `de  lete` | No |
| Swap case | `delete` to `DELETE` | No (Sigma ignores case) |
| Carets | `delete` to `de^lete` | Yes, 2 of 8 |
| Quotes | `/priv` to `"/priv"` | Yes, 5 of 8 |

Windows ignores carets and quotes when it runs a command, but the rules did not, so the attack ran while the alarm stayed quiet.

## The fix

Clean the command line before the rules look at it, by removing carets and quotes. This strips the disguise away, so the rule sees the real command.

```python
def clean(command):
    return command.replace("^", "").replace('"', "").replace("'", "")
```

## Run it

```
pip install -r requirements.txt
python detect.py attacks
python disguise.py
python measure.py
python -m pytest
```

## What I learned

- Adding more rules is not enough, because you would have to predict every possible disguise, and an attacker can always find one you did not think of. It also makes the rules harder to manage.
- Cleaning the command line first is better because it removes the disguise at the source. One fix then protects every rule, instead of fixing each rule one trick at a time.

Full details are in [REPORT.md](REPORT.md).
