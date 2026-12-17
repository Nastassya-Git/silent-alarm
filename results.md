# Results

| Measure | Original rules | After cleaning the command line |
|---|---|---|
| Plain attacks caught | 8/8 | 8/8 |
| Disguised attacks caught | 25/32 | 32/32 |
| False alarms on normal logs | 0/16 | 0/16 |

## Disguised attacks caught, by disguise
| Disguise | Before | After |
|---|---|---|
| quotes | 3/8 | 8/8 |
| spaces | 8/8 | 8/8 |
| swapcase | 8/8 | 8/8 |
| carets | 6/8 | 8/8 |
