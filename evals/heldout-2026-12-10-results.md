# Hidden test 2026-12-10 (lot A) — results

100 app strings (60 the native reviewer changed, 40 he kept), seed 20261210; items, key, answers and the verdict cache stay outside the repo in `~/.hemu-ultra/kurdish-eval/heldout-2026-12-10`.
"Good" = identical to the reviewer, or different but judged better by the blind Astra 6.2 + Sol 6.2 jury (max effort) backed by `corpus_verdict.py`. Agent: `agents/sorani.md`, Opus 5.5, effort high.

| Run | Detected /60 | Identical /60 | False alarms /40 | Good | Worse | Unclear | Time |
|---|---|---|---|---|---|---|---|
| Opus alone, no base (reference) | 31 | 18 | 3 | 68 | 20 | 12 | — |
| sorani, pass 1 | 35 | 25 | 5 | 72 | 16 | 12 | 8.5 min |
| sorani, pass 2 | 36 | 25 | 5 | 70 | 13 | 17 | 9.2 min |

Earlier agent versions scored 62–70 good with 15–25 worse (git history before 2026-12-10 evening). Lot A is now a development set: rules 22–24 and the changes to 13 and 16 were drawn from its disagreements, so judge improvements on a fresh lot.
