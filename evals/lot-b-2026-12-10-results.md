# Lot B (2026-12-10, seed 20261211) — results

100 app strings never used by an earlier test (60 the reviewer changed, 40 he kept). They belong to the corrections the reviewer rules were distilled from; cited examples were scrubbed, so the lot is cleaner than lot A but not fully unseen. 8 of its 60 answers exist verbatim elsewhere in the base (lot A: 3). Agent: `agents/sorani.md`, Opus 5.5, effort high.

| Run | Detected /60 | Identical /60 | False alarms /40 | Time |
|---|---|---|---|---|
| plain, pass 1 | 53 | 39 | 6 | 7.4 min |
| plain, pass 2 | 51 | 38 | 8 | 7.6 min |
| with string keys, pass 1 | 52 | 40 | 6 | 5.9 min |
| with string keys, pass 2 | 52 | 42 | 6 | 7.3 min |

Item by item: right in both passes 69 (plain) vs 72 (keys); 2 items right with keys in both passes and wrong without in both, 0 the other way. 22 items are wrong in all four passes. Keys help a little and never hurt: give the string key in every request.

## Opus alone and a rejected trial

| Run | Detected /60 | Identical /60 | False alarms /40 | Time |
|---|---|---|---|---|
| Opus alone, no base, pass 1 | 32 | 10 | 4 | 2.7 min |
| Opus alone, no base, pass 2 | 22 | 7 | 4 | 1.9 min |
| trial "second look" + sharper rules 11/13/16, pass 1 | 52 | 39 | 7 | 10.1 min |
| trial "second look" + sharper rules 11/13/16, pass 2 | 50 | 38 | 8 | 8.6 min |

The trial gained on lot A (identical 27–29 vs 25, same false alarms) but not on lot B: right in both passes 69 vs 72 for the current agent (2 gained, 5 lost) and more false alarms. Rejected by the rule fixed in advance; the rules were reverted.
