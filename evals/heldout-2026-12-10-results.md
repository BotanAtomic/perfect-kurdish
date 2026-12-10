# Hidden test 2026-12-10 — results

100 app strings (60 the native reviewer changed, 40 he kept), seed 20261210; items, key and answers stay outside the repo in `~/.hemu-ultra/kurdish-eval/heldout-2026-12-10`.
"Good" = identical to the reviewer, or different but judged better by the blind Astra 6.2 + Sol 6.2 jury (max effort) backed by `corpus_verdict.py`. Agents: Opus 5.5, effort high.

| Run | Detected /60 | Identical /60 | False alarms /40 | Good | Worse | Unclear | Time |
|---|---|---|---|---|---|---|---|
| Opus alone (no base) | 31 | 18 | 3 | 68 | 20 | 12 | — |
| sorani v1 | 29 | 16 | 3 | 62 | 25 | 13 | — |
| sorani v2, pass 1 | 37 | 23 | 7 | 66 | 17 | 17 | — |
| sorani v2, pass 2 | 33 | 21 | 6 | 66 | 16 | 18 | 11.7 min |
| sorani-plus (meaning search) | 42 | 24 | 8 | 70 | 15 | 15 | 10.4 min |
| **sorani ultimate, pass 1** | 35 | 25 | 5 | **72** | 16 | 12 | 8.5 min |
| **sorani ultimate, pass 2** | 36 | 25 | 5 | **70** | 13 | 17 | 9.2 min |

Caveats: the ultimate's calibration rules 22–24 and the changes to 13 and 16 were drawn from this test's disagreements (no test answer is quoted), so its score is optimistic; confirm on a fresh lot. Pass 2 of the ultimate accidentally saw 4 of pass 1's answers (items 2, 3, 12, 65) through a shared scratch file.
