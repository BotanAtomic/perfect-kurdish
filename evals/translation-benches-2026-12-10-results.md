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

## Lot C: 1,197 fresh sentences (2026-12-10)

Built with `make_lot.py lot-c 20261212 --tatoeba 400 --flores 400 --tico 300 --cordi 100`, avoiding every sentence used in earlier benches; every lot item, all of FLORES devtest and all of TICO-19 hidden from the memory. One pass each, chunks of 100, scored with `score_lot.py` on items both runs answered.
One TICO item (quoting xenophobic slurs) was dropped because the safety filter stops its translation; 2 CORDI rows were already used, so 98 film lines.

| Domain | Items | Opus alone | Agent (468k-pair memory) |
|---|---|---|---|
| Everyday (Tatoeba) | 400 | 62.0 (57 exact) | **66.7 (79 exact)** |
| News (FLORES devtest) | 400 | 46.7 | **47.1** |
| Health (TICO-19) | 299 | 40.9 | 41.0 |
| Film lines (CORDI) | 98 | **31.3** | 30.7 |

Reading: a clear gain on everyday sentences (the memory holds many close native pairs), a small one on news, none on health (few health pairs in the memory) and none on film lines (300 film pairs in all; the references use one region's spoken forms such as «ئەبێ»). On film lines the agent sometimes swaps an everyday loanword people say (سەیارە، ئیش، تەجروبە) for a purist word even when the task lifts the house rules.

### Lot C, agent v2 (meaning search + subtitles, TED, conversation sets; two modes)

672k-pair memory (OpenSubtitles Soranî lines, TED2020, Karzan/en-ku-12k added), keyword + Gemini-embedding fusion in `parallel.py`, agent with written/dialogue modes. Scores ignore digit style.

| Domain | Items | Opus alone | Agent v1 | Agent v2 |
|---|---|---|---|---|
| Everyday | 400 | 62.0 (57 exact) | **66.7 (79)** | 66.0 (71) |
| News | 400 | 47.1 | 47.5 | **47.8** |
| Health | 299 | 42.1 | 42.1 | **42.7** |
| Film lines | 98 | 31.3 | 30.7 | **32.1** |

v2 is best on three domains and now ahead of Opus alone on film lines; it lost a little on everyday sentences, where keyword Tatoeba hits were already the closest and the extra meaning/subtitle hits may crowd them out. One pass each.

### Fable 5.2 alone (2026-12-11, chunks tatoeba-01, cordi-01, flores-01 of lot C)

Scored on the same items as the other runs (`score_lot.py lot-c opus agent agent2 fable`).

| Chunk | Opus alone | Fable alone | Agent v1 | Agent v2 |
|---|---|---|---|---|
| Everyday (100) | 64.3 (15 exact) | 64.0 (17) | 68.2 (15) | **68.5** (16) |
| Film lines (98) | 31.3 | 31.8 | 30.7 | **32.1** |
| News (100) | 47.0 | 46.3 | **48.6** | 47.9 |

Fable alone is level with Opus alone (within ±0.7); the base, not the base model, makes the difference. Keep the agent on Opus.
