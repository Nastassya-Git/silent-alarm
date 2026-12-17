# Detection Report: Silent Alarm

**Date:** 17 December 2026
**Tested by:** Nastassya-Git

## 1. Summary
Eight working detection rules were tested against disguised versions of the attacks they catch. 7 of 32 disguised attacks slipped past silently. After cleaning the command line before matching, all 32 were caught, with no new false alarms.

## 2. Scope
Eight unchanged Sigma rules, 8 sample attacks, 16 normal logs, and 4 disguises, all run on my own computer. No attack was executed. Every log is sample text.

## 3. Finding
| | |
|---|---|
| **Name** | Detection rules defeated by simple command-line obfuscation |
| **Severity** | High: the attack still runs, and no alarm is raised |
| **Affected** | 6 of 8 rules, defeated by quotes or carets |

## 4. Method
1. Confirm every rule catches its plain attack (8/8) and that normal logs stay quiet (0/16).
2. Create 4 disguises of each attack: extra spaces, swapped case, carets, and quotes around a flag.
3. Run all 32 disguised attacks and record which alarms stayed quiet.
4. Add a cleaning step and measure again.

## 5. Results

| Disguise | Caught, original rules | Caught, after fix |
|---|---|---|
| Extra spaces | 8/8 | 8/8 |
| Swap case | 8/8 | 8/8 |
| Carets | 6/8 | 8/8 |
| Quotes | 3/8 | 8/8 |

### What I noticed
- **Quotes were the strongest trick**, defeating 5 of 8 rules. Many rules look for a flag with a space in front, such as ` /priv`. Wrapping the flag in quotes, `"/priv"`, removes that space, so the rule no longer matches.
- **Two disguises did nothing.** Sigma ignores upper and lower case, so swapping case failed. Extra spaces failed because the keywords were still whole. Testing tricks that do not work is as useful as testing ones that do.
- **Carets defeated 2 rules** by breaking a keyword in half, such as `de^lete`.

## 6. Impact
In a real company, an attacker who knows the detection rules can often reword an attack to avoid them. The attack still succeeds, but the security team sees nothing, so they cannot respond.

## 7. Fix
A cleaning step removes carets and quotes from the command line before the rules check it, because Windows ignores those characters anyway. This is called normalization. It fixes every disguise at once, instead of editing each rule by hand, and it added no false alarms.

## 8. Limitations
- The fix only removes the disguises I know about, such as quotes and carets. An attacker could invent a new disguise that this cleaning step does not remove, and that attack would slip past again.

## 9. Next step
I would add rules that watch for unusual behaviour, not just exact text. For example, raise an alarm whenever a tool like whoami or vssadmin is used in an unusual way at all, so an attack is caught even with a disguise I have never seen before.
