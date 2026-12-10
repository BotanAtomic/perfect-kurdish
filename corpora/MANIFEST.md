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

Left out on purpose: non-commercial material (KTC textbooks, LGMEF grammar sheet, CC BY-NC stories, KurdishBLARK), subtitles with unclear rights (OpenSubtitles, KurdishSubscene), Awta (no licence).

Test set kept out of the index: the 300 CORDI parallel lines (English, standard, Silêmanî, Hewlêr, Mehabad, Sine) and the 71 film passages that contain one of them. Source catalogue: `sources/catalogue-2026-12-09/` (the full archive is unpacked in `corpora-local/catalogue-2026-12-09/`).
