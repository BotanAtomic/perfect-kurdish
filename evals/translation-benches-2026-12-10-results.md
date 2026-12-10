# Translation benches against human references (2026-12-10)

Three held-out benches of 100 sentences each, scored with chrF++ (`score_translation.py`) against the human translation:
CORDI (film lines, standard spoken reference), FLORES-200 devtest (news and encyclopedia), Tatoeba (everyday sentences absent from sorani.db).
Tuning was done on separate dev benches (`dev-cordi`, `dev-flores` = FLORES dev, `dev-tatoeba`) with no shared items.

| Bench | Opus alone | Agent, no memory | Agent + 14k-pair memory | Agent + 468k-pair memory |
|---|---|---|---|---|
| CORDI | 36.0 / 35.8 | 34.5 / 34.5 | 35.8 / 34.8 | 36.6 / 36.0 |
| FLORES | 44.6 | 44.3 | 45.5 / 44.9 | 46.0 / 45.5 |
| Tatoeba | 66.4 (21 exact) | 65.5 (20 exact) | 70.0 (29) / 67.7 (28) | 69.8 (27) / 69.2 (26) |

Dev benches (Opus alone → agent + memory): CORDI 34.9 → 35.3, FLORES 45.7 → 46.6 (memory could still show same-article neighbours there), Tatoeba 63.2 → 66.0 (12 → 17 exact).

## Notes

- First CORDI agent passes (40.1 / 40.6) were contaminated: semantic.py returned the films' own lines in another transcription. The bench now hides any passage sharing half its words with a reference line, in semantic.py and corpus.py.
- The memory hides each bench's own items; for FLORES the whole devtest split is hidden, because its sentences come in articles.
- Blind LLM jury (Astra and Sol ranking human, Opus alone and agent without memory): the human reference came last on average on all three benches (mean rank 2.5–2.7 CORDI, 3.0 FLORES, 1.5–1.6 Tatoeba). LLM judges prefer LLM-style Soranî, so they are not used to judge naturalness; only to compare two model variants. Among the model versions they preferred the agent on FLORES (65–68 firsts vs 38–45) and Tatoeba (84–86 vs 70–71); split on CORDI.
- Run folders: `~/.hemu-ultra/kurdish-eval/{cordi,flores,tatoeba}-2026-12-10/` and `dev-*`.
