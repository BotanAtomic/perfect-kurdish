# Corpora behind `tools/corpus.py`

The texts live in the git-ignored folder `corpora-local/` (8.5 GB index `sorani.db`, rebuilt by `tools/build_index.py`). hemû is commercial: only sources whose licence allows commercial use are indexed.

| Source (tag) | Register | Rows | Licence | Origin |
|---|---|---|---|---|
| cordi-films | spoken, by production city (Silêmanî, Hewlêr, Sine, Mehabad, Kalar, Serdeşt) | 38,257 passages | CC BY-SA 4.0 | CORDI, Ahmadi et al. 2024, github.com/sinaahmadi/CORDI |
| zainab-podcasts | spoken, loose spelling | 11,921 | CC BY 4.0 | Zainab Sorani Speech Corpus, doi 10.17632/75vzr9vpg4.1 |
| storybooks | simple written, with French | 339 | CC BY 3.0/4.0 | storybookscanada.ca (CC BY stories only) |
| kurdnet | lexicon | 4,655 | CC BY-SA 4.0 | KurdNet |
| unimorph | inflection tables | 806 | CC BY-SA 3.0 | UniMorph ckb |
| common-voice | written, read aloud | 15,644 | CC0 | Mozilla Common Voice |
| web-* | written (web, Wikipedia, Wiktionary, VOA) | 8.3 M pieces | ODC-BY / CC BY-SA / CC0 per row | kurdish-tech/KurdishCorpus-clean (Soranî part) |
| books-ukh | written, books in 15 domains (history, linguistics, literature, science…) | 2,061,007 passages | CC BY 4.0 (version 1; version 2 is CC BY-NC-ND) | Kurdish Sorani Text Corpus, UKH / Kurdish Academy (Rashid et al.), data.mendeley.com/datasets/wgp928kh4z/1; added with `tools/add_corpus.py ukh`, Badini lines left out |
| asosoft | written (news, books, magazines), normalised | 1,185,263 passages | non-commercial; used with the authors' agreement (owner, 2026-12-11), citation required | AsoSoft Text Corpus v1.0, Veisi, MohammadAmini, Hosseini 2020, github.com/AsoSoft/AsoSoft-Text-Corpus; `tools/add_corpus.py asosoft` |
| news-pewan | written news 2003–2012 (Peyamner), old spelling modernised | 450,082 passages | no licence stated; owner's decision 2026-12-12, citation required | Pewan, KLPP (Esmaili et al. 2013), github.com/klpp/pewan; `tools/add_corpus.py pewan` |

Left out on purpose: non-commercial material (KTC textbooks, LGMEF grammar sheet, CC BY-NC stories, KurdishBLARK), subtitles with unclear rights (OpenSubtitles, KurdishSubscene), Awta (no licence).

Test set kept out of the index: the 300 CORDI parallel lines (English, standard, Silêmanî, Hewlêr, Mehabad, Sine) and the 71 film passages that contain one of them. Source catalogue: `sources/catalogue-2026-12-09/` (the full archive is unpacked in `corpora-local/catalogue-2026-12-09/`).

## Reference sets for benches (downloaded 2026-12-10, `corpora-local/downloads-2026-12-10/`, not indexed)

| Set | What | Size | Licence | Source |
|---|---|---|---|---|
| FLORES-200 ckb_Arab dev + devtest | professional translations of English news and encyclopedia sentences | 997 + 1,012 | CC BY-SA 4.0 | dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz (same sentences as the gated FLORES+) |
| Tatoeba ckb–eng | volunteer translations of everyday sentences | 12,129 pairs | CC BY 2.0 FR | downloads.tatoeba.org/exports/per_language |

Many Tatoeba sentences are also Common Voice prompts, so they are in the index: benches keep only sentences absent from it. Never index these sets.

## Translation memory sources (2026-12-10, in `corpora-local/downloads-2026-12-10/`, indexed only in `corpora-local/parallel.db` by `tools/parallel.py --build`)

| Source tag | Origin | Licence | Pairs kept |
|---|---|---|---|
| tico | OPUS tico-19 (health/COVID, professional) | CC0 | 3,042 |
| wikimedia | OPUS wikimedia v20260327 (Wikipedia Content Translation) | CC BY-SA | 23,442 |
| ui | OPUS translatewiki v2026-07-01 + Ubuntu v14.10 | CC BY / GPL-style, see each LICENSE | 9,498 |
| news | OPUS InterdialectCorpus v1 + Hugging Face navinaananthan/Kurdish-Sorani-Parallel-Corpus (no licence stated; local use only) | see notes | 340,592 |
| medicine | Hugging Face DataKrd/medicine-brochures-en-sorani (latest revision per leaflet) | CC BY 4.0 | 348 |
| opus100 | Hugging Face nazimali/kurdish-english-opus-100, Arabic-script pairs only | OPUS-100 terms | 76,666 |

Filtered: Arabic-script Soranî side, Latin English side, length ratio 0.5–2.5, deduplicated, old spelling modernised for display.
| conv | Hugging Face Karzan/en-ku-12k (short conversation sentences, human) | Apache 2.0 | added with `--add conv` |
| subtitles | OPUS OpenSubtitles v2024 en-ku, Soranî lines only (fan subtitles) | OpenSubtitles terms | added with `--add subtitles` |
| ted | OPUS TED2020 v1 en-ku (volunteer translations of TED talks) | CC BY-NC-ND; owner 2026-12-10: treat as usable for now, he will ask TED for an agreement | added with `--add ted` |

Not taken: aranemini/kuvost (gated, needs the owner's Hugging Face access request), Karzan/wmt_t2t_ckb (gated), shiima/* (back-translated, synthetic), bianet (Kurmanji).
