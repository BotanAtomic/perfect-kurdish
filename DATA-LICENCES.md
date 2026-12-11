# Data licences

The data archive attached to the GitHub releases of this repository (`data-*` tags), which
`setup.sh` installs, is made of third-party corpora. Each keeps its own licence; ShareAlike
sources stay under their licence when redistributed. Built by `tools/make_public_data.py`.

| Part | Source | Licence |
|---|---|---|
| `sorani.db`: film dialogue | CORDI, Ahmadi et al. 2024, github.com/sinaahmadi/CORDI | CC BY-SA 4.0 |
| `sorani.db`: podcasts | Zainab Sorani Speech Corpus, doi 10.17632/75vzr9vpg4.1 | CC BY 4.0 |
| `sorani.db`: stories | storybookscanada.ca (CC BY stories only) | CC BY 3.0 / 4.0 |
| `sorani.db`: lexicon | KurdNet | CC BY-SA 4.0 |
| `sorani.db`: inflection | UniMorph ckb | CC BY-SA 3.0 |
| `sorani.db`: read sentences | Mozilla Common Voice | CC0 |
| `sorani.db`: web, Wikipedia, Wiktionary, VOA | kurdish-tech/KurdishCorpus-clean (Soranî part) | ODC-BY / CC BY-SA / CC0 per row |
| `parallel.db`: cordi | CORDI parallel lines | CC BY-SA 4.0 |
| `parallel.db`: tatoeba | tatoeba.org | CC BY 2.0 FR |
| `parallel.db`: flores | FLORES-200 | CC BY-SA 4.0 |
| `parallel.db`: tico | OPUS tico-19 | CC0 |
| `parallel.db`: medicine | DataKrd/medicine-brochures-en-sorani | CC BY 4.0 |
| `parallel.db`: wikimedia | OPUS wikimedia | CC BY-SA |
| `parallel.db`: conv | Karzan/en-ku-12k | Apache 2.0 |
| `parallel.db`: ui | OPUS translatewiki, Ubuntu | CC BY / GPL-style, per project |
| `parallel-vec.f32` | embeddings of the English side above (Gemini) | derived |
| `Hemu-Sorani/data/studio.sqlite` | the same corpora, plus Wikipedia (CC BY-SA 3.0), grammar notes (CC BY 4.0), valency (CC0) | as listed in each row's `license` column |

Not redistributed (local only): OpenSubtitles, TED2020 (CC BY-NC-ND), the InterdialectCorpus and
Kurdish-Sorani-Parallel-Corpus news pairs (no licence stated), OPUS-100, and hemû's own strings
and notes. `corpora/MANIFEST.md` describes every source.
