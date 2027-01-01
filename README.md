# Perfect Kurdish

A searchable Central Kurdish (Soranî) language library and local workshop for writing and reviewing text. It grew out of [Hemû](https://hemu.krd). Use **written mode** for interfaces and short messages, and **dialogue mode** for speech. The vocabulary and style choices in this project reflect Hemû's editorial practice.

## Get started

```sh
git clone https://github.com/BotanAtomic/perfect-kurdish.git ~/dev/perfect-kurdish
cd ~/dev/perfect-kurdish
./setup.sh
python3 -I tools/parallel.py "Hello" --keywords --max 3
./studio.sh
```

Use a recent Python 3 (3.11 or newer recommended) with SQLite FTS5, Bash, curl, unzip, and shasum or sha256sum. The installer downloads about 7.2 GB. Allow 35 GB free during installation. It verifies both [the base](https://github.com/BotanAtomic/perfect-kurdish/releases/tag/data-2026-12-11) and [the supplement](https://github.com/BotanAtomic/perfect-kurdish/releases/tag/data-2026-12-24) against SHA-256 checksums in this repository. Leave it running while it indexes the books. Rerun the same command after an interrupted download.

For an unmodified December 11 installation, update the checkout and rerun `./setup.sh`. Keep the original sibling `Hemu-Sorani` directory in place or set `HEMU_SORANI_STUDIO` to its absolute path. A fresh install keeps it inside `corpora-local/`. If you already built your own indexes, use a separate clone to preserve their row numbers and your local additions.

## What you can use

| Task | What you need |
|---|---|
| Look up phrases, check spellings, browse reviewed examples and search by keyword | A completed install. These work offline. |
| Search by meaning | Your own `GEMINI_API_KEY` and a BLAS library with `cblas_sgemv` (Accelerate on macOS, OpenBLAS on Linux). Queries are sent to Gemini. |
| Generate, rank or review text with a model | An authenticated Claude Code or Codex CLI. The selected provider receives your prompt and retrieved examples. Provider usage may incur charges. |
| Use the Claude agent | Run `./setup.sh --no-data --agent` after installing. The agent assumes the clone path above unless you tell it otherwise. |
| Connect an MCP client | Run `./setup.sh --no-data --mcp` to register with Claude Code when available and print Codex configuration. |

`./studio.sh` opens [the local workshop](http://127.0.0.1:8765). Enter an English or French meaning per line. You can inspect retrieval, prompts, model output and checks. Runs are saved locally under `~/.hemu-ultra/kurdish-runs` or `SORANI_RUNS`. Feedback you add goes to the ignored file `data/owner-notes.jsonl`. Keep these files private. No account credentials are supplied.

## What's in the public install

| Collection | Coverage |
|---|---|
| Soranî corpus | 10,480,053 indexed passages, including 2,061,007 from UKH / Kurdish Academy books |
| Translation memory | 672,137 pairs with vectors for 661,480 distinct English entries |
| Dialogue | 136,692 indexed CORDI cues and 938 bilingual examples with neighbouring turns |
| Soranî meaning search | 244,885 selected passage vectors |
| Written examples | 1,094 reviewed app entries, 255 correction records, house rules and grammar notes |

The indexes overlap. A cue or pair can also occur in the corpus. See the [source manifest](corpora/MANIFEST.md) and the notice installed in `corpora-local/NOTICE-2026-12-24.txt`.

[Optional imports](corpora/EXTRA.md) fetch AsoSoft, Pewan and Awta from the authors when you have permission to use them. The public install excludes private recordings and transcripts, external app extracts, personal run histories and held-out evaluation materials. To add your own written examples, run `python3 -I tools/written_examples.py build --replace my.tsv`. Supply UTF-8 columns `en` and `ckb`, optionally `fr` and `usage`. This rebuilds from the reviewed entries and the files you supply. Include all the imports you wish to keep.

## Sources and credits

No general code license is provided in this repository. Source-specific terms apply to the individual datasets and their adaptations.

The data is built from the corpora below. All credit goes to their authors; each keeps its own
licence and terms (ShareAlike sources stay under their licence). Please cite the originals.
Details per source: `corpora/MANIFEST.md`; per passage in the studio index: the `url` and
`license` columns of `Hemu-Sorani/data/studio.sqlite` and `Hemu-Sorani/SOURCES.txt`.

| Source | Used for | Licence / terms | Original |
|---|---|---|---|
| CORDI (Ahmadi, Jaff, Alam, Anastasopoulos 2024) | film dialogue, parallel dialect lines | CC BY-SA 4.0 | https://github.com/sinaahmadi/CORDI · https://aclanthology.org/2024.lrec-main.877/ |
| Zainab Sorani Kurdish Speech Corpus (Ageed, Ahmed) | podcasts and TV speech | CC BY 4.0 | https://doi.org/10.17632/75vzr9vpg4.1 |
| KurdishCorpus-clean (kurdish-tech), Soranî part | web, Wikipedia, Wiktionary, VOA | ODC-BY / CC BY-SA / CC0 per row | https://huggingface.co/datasets/kurdish-tech/KurdishCorpus-clean |
| Kurdish Sorani Text Corpus, UKH / Kurdish Academy (Rashid, Kakl, Abdulla, Fattah, Fahmi, Mahmood, Hussein, Ahmad), version 1 | books in 15 domains | CC BY 4.0 | https://data.mendeley.com/datasets/wgp928kh4z/1 |
| AsoSoft Text Corpus v1.0 (Veisi, MohammadAmini, Hosseini, *Toward Kurdish language processing*, Digital Scholarship in the Humanities 35(1), 2020) | news, books, magazines | optional import, non-commercial terms | https://github.com/AsoSoft/AsoSoft-Text-Corpus · https://doi.org/10.1093/llc/fqy074 |
| Pewan (KLPP: Esmaili, Eliassi, Salavati, Aliabadi, Mohammadi, Yosefi, Hakimi 2013) | Soranî news articles | optional import, obtain permission | https://github.com/klpp/pewan |
| Awta English–Kurdish parallel corpus (Amini, Mohammadamini, Hosseini, Mansouri, Jaff 2021), public 100,000-sentence sample | translation memory (89k pairs) | optional import, obtain permission | https://github.com/mihemmed/Kurdish-Machine-Translation-Project-KMTP- |
| Mozilla Common Voice (ckb) | read sentences | CC0 | https://commonvoice.mozilla.org/ckb/datasets |
| Storybooks Canada (CC BY stories) | simple stories | CC BY 3.0 / 4.0 | https://www.storybookscanada.ca/ |
| KurdNet (Aliabadi, Ahmadi, Salavati, Esmaili 2014) | lexicon | CC BY-SA 4.0 | https://github.com/sinaahmadi/kurdnet |
| UniMorph ckb (Ahmadi, Mahmudi) | inflection | CC BY-SA 3.0 | https://github.com/unimorph/ckb |
| Darbest (Abdullah, Nabi) | annotated grammar sentences | CC BY 4.0 | https://data.mendeley.com/datasets/msy32gzj9j/1 |
| BivalTyp, Kurdish Sorani (Amadeh 2023) | valency patterns | CC0 1.0 | https://www.bivaltyp.info/languages/descriptions/Kurdish_Sorani.html |
| FLORES-200 | parallel (news, encyclopedia) | CC BY-SA 4.0 | https://github.com/facebookresearch/flores |
| Tatoeba | parallel (everyday sentences) | CC BY 2.0 FR | https://tatoeba.org/ |
| TICO-19 (OPUS) | parallel (health) | CC0 | https://opus.nlpl.eu/legacy/tico-19.php |
| Wikimedia (OPUS) | parallel (Wikipedia translations) | CC BY-SA | https://opus.nlpl.eu/legacy/wikimedia.php |
| translatewiki.net and Ubuntu (OPUS) | parallel (software interfaces) | per project | https://opus.nlpl.eu/legacy/translatewiki.php · https://opus.nlpl.eu/legacy/Ubuntu.php |
| InterdialectCorpus (OPUS) | parallel (news) | per source | https://opus.nlpl.eu/legacy/InterdialectCorpus.php |
| Kurdish-Sorani-Parallel-Corpus (navinaananthan) | parallel (news) | as published | https://huggingface.co/datasets/navinaananthan/Kurdish-Sorani-Parallel-Corpus |
| OPUS-100, Kurdish–English (nazimali) | parallel | OPUS-100 terms | https://huggingface.co/datasets/nazimali/kurdish-english-opus-100 |
| medicine-brochures-en-sorani (DataKrd) | parallel (medicine leaflets) | CC BY 4.0 | https://huggingface.co/datasets/DataKrd/medicine-brochures-en-sorani |
| en-ku-12k (Karzan) | parallel (short conversation) | Apache 2.0 | https://huggingface.co/datasets/Karzan/en-ku-12k |
| OpenSubtitles v2024 (OPUS) | parallel (film subtitles) | OpenSubtitles terms | https://opus.nlpl.eu/legacy/OpenSubtitles.php |
| TED2020 (OPUS) | parallel (talks) | TED terms (CC BY-NC-ND) | https://opus.nlpl.eu/legacy/TED2020.php |
| Reference grammars (Thackston; McCarus) | rules in `grammar/`, summarised in our own words | — | W. M. Thackston, *Sorani Kurdish: A Reference Grammar*; E. N. McCarus, *A Kurdish Grammar* |

## The engine, for agents and tools

`tools/engine.py` writes or reviews Soranî with the whole base. Select the writer with
`--engine claude` (default, Opus) or `--engine codex`. Written mode retrieves reviewed app
strings, corrections and parallel examples. Dialogue mode uses original spoken turns and
bilingual examples from CORDI, conversational pairs, Tatoeba and subtitles. It excludes
software strings, news, Wikipedia and unrecognized sources. Set the optional `variety`
on a film, task or line to prefer examples from a particular region.
With meaning search, the same writer first ranks up to 16 bilingual examples and 20 cues
per request, in groups of up to 12 requests. It selects up to four positions per list and
can leave a list empty. The writer sees at most one close example, without neighbouring
turns, plus any relevant owner notes. Search and trace keep the ranked lists, neighbouring
turns and source labels for inspection. Example text always comes from the base. This adds a
model call per group. Use `--no-rerank` or the JSON task field `"rerank": false` for direct search.
Without selection, the writer receives an exact example or none. The trace still shows
nearby results. A failed selection reports `degraded: true`.
Writing uses one call per 25 items, plus a repair if lint flags a problem and an optional
reading. New French dialogue also gets a separate check against its source, without the
retrieved examples. This adds one call per batch. It skips voice pairs, reviews and existing
drafts. Set `"proofread": false` to disable only the reread. By default `--no-rerank` skips
both added calls. See the task format at the top of the file.

Other agents use it through the MCP server `tools/mcp_server.py` (stdio, no network port), with
three tools: `sorani_write`, `sorani_review`, `sorani_search`. `./setup.sh --no-data --mcp`
registers it in Claude Code and prints the lines for Codex.

## Spoken search

The public installation includes the speech index. Try these commands from the repository root.

```sh
python3 -I tools/parallel.py "How much is it?" --spoken --keywords
python3 -I tools/semantic.py "How much is it?" --spoken --no-rerank
```

The first command searches offline. The second matches individual turns by meaning
when an embedding key is available. Offline it looks for exact matches in checked
bilingual turns. A question and a statement are distinct. If a match is missing,
the search can return no examples. A spoken query never falls back to the mixed Studio index.

### Optional local recordings

For a private collection, keep your data under the ignored `corpora-local/` directory.
The public download does not contain a private collection. With a reviewed `spoken.db`,
run `python3 -I tools/spoken_index.py` to build `speech-dialogue.db` alongside the existing
speech vectors. This reuses cached vectors locally. Only use `--embed-missing` if you
can send the uncached lines to Gemini and accept the associated charges. Rebuild after
changing the source database or the base speech index. An interrupted build can resume.

The optional SQLite input needs these tables or views.

- `sources(work, title, genre)` has one row per recording.
- `reference_cues(uid, work, pos, ckb, variety, source, register, ref, start_ms, end_ms, method, uncertain, speech_id)`
  has one row per turn. Use a unique text ID, integer position within the recording,
  original millisecond offsets and an optional matching `speech.db` cue ID. Keep gaps in
  the positions when removing a line. Use `private-speech`, `spoken-ear`, `ear` and
  `uncertain=0` for a checked local recording. The allowed source and register names
  are in `tools/spoken_index.py`. Include all the sources you want in this selection.
- For keyword lookup, include the same FTS5 table `t` as in `tools/build_index.py`
  with one row per utterance. Keep automatic drafts out of the database.

The selection stores one vector reference per normalized line. Repeated turns keep
their original IDs so the preceding and following lines stay in the right place
in the recording. Missing timestamps, large gaps and isolated podcast fragments suppress
neighbouring turns. Reviewed scripts are labelled separately from recordings.

## Studio film pass

`python3 -I tools/film_pass.py < batch.json` writes or corrects the spoken lines of one film:
it uses the same dialogue search, selection, writing and correction steps.
Use `--no-rerank` to skip selection. Input and output are documented at the top of the file. It exits with code 3 and
`{"status": "base_missing"}` when the data is not installed, so the studio keeps its draft.

## Before writing any Soranî text

1. Read `sources/owner-rules-2026-11.md` (owner decisions) and the glossary in
   `sources/TRANSLATION-NOTES.snapshot.md` (the source is `locales/TRANSLATION-NOTES.md`
   in hemu-mobile).
2. Search `data/app-sorani.jsonl` for the same or a sibling meaning and reuse its wording.
3. Search `data/corrections.jsonl` for the pattern: it holds what a native-level reviewer
   changed and why, and which of its proposals were refused and why.
4. Check real usage of each important word or turn of phrase: `python3 -I tools/find.py "<text>"`
   (app strings, corrections, 15,644 real sentences) and its sense: `python3 -I tools/dict.py <word>`.
   - `python3 -I tools/semantic.py "<idea>" --spoken` — alternate ranked bilingual examples and real spoken lines. The selector uses `--engine`, then `SORANI_ENGINE`, then Codex. Use `--no-rerank` for direct speech search. In spoken mode `--no-app` also skips selection.
   - `python3 -I tools/speech_vec.py "<idea, any language>"` — film and series dialogue matched one cue at a time by meaning, shown with the cue before and after (build: `--select`, then `--build`).
   - `python3 -I tools/corpus.py "<words>" [--spoken] [--variety Hewlêr] [--count]` — real usage in 10.48 million passages of film dialogue, podcasts, web and Wikipedia; each hit tagged with its register (see `corpora/MANIFEST.md`).
5. Read the grammar notes in `grammar/` when a form is in doubt.
6. Run `python3 -I tools/lint.py --text "<text>"`.
7. Give the owner a Latin transliteration and the French meaning when he must choose.

## Files

- `data/dialogue-feedback.jsonl` and `data/dialogue-preferences.jsonl` contain teaching examples and listening feedback. See [dialogue rules](grammar/dialogue-rules.md).

- `data/app-sorani.jsonl`: every app string (key, English, Soranî, Kurmancî) with its
  status: `reviewed` (verdict and reason), `changed_after_review`, or `unreviewed`.
- `data/corrections.jsonl`: 255 proposed corrections from the 2026-11-29 review, each
  with the reviewer's reason and the decision (kept, adjusted, refused) and its reason.
- `tools/lint.py`: mechanical checks (Arabic letters, digits, decided words).
- `tools/find.py`, `tools/dict.py`: usage search and dictionary lookup (VejinLex).
- `corpora/`: sample sentences, [source details](corpora/MANIFEST.md) and download checksums.
- `grammar/`: rules distilled from reference grammars, in our own words.
- `requests/`: wording requests from other sessions and the answers given.
- `sources/`: owner rules and a glossary snapshot.
- `BRIEF.md`: the project brief.
