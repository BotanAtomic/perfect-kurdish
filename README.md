# hemû Kurdish base

Goal (owner, 2026-12-09): a repository that lets an LLM write excellent **spoken Soranî**
for hemû without an outside reviewer. Kurmancî comes second.
Run by the Kurdish session (`hemu-22`); other sessions ask it for any Kurdish text.

## Install on another machine

```
git clone git@github.com:BotanAtomic/perfect-kurdish.git ~/dev/perfect-kurdish
cd ~/dev/perfect-kurdish && ./setup.sh --agent
```

Requirements: a Mac (meaning search over the translation memory uses Apple's Accelerate; other
systems fall back to keyword search), about 30 GB free disk during setup, and an LLM CLI: Claude
Code (`claude`, Opus) or Codex (`codex`). A Gemini API key (`GEMINI_API_KEY`) is recommended for
meaning search; without it, search is by keyword only. With Claude Code, `--agent` installs the
`sorani` agent; Codex reads `AGENTS.md` in this folder. Quality was measured with Opus only.

Git holds the code, rules and small data. The large data (about 5.8 GB to download, 14 GB
unzipped) is attached to the `data-2026-12-11` GitHub release: `corpora-local` (indexes, the
downloaded sources and the source catalogue) and the Soranî studio index that `tools/semantic.py`
reads. `setup.sh` downloads it, checks it, unzips it and runs a smoke test; `--agent` links
`agents/sorani.md` into `~/.claude/agents/`. Meaning search also needs a Gemini key
(`GEMINI_API_KEY`); set `HEMU_SORANI_STUDIO` when the studio index is not at its default path.
After the corpora or indexes change, publish a new `data-<date>` release and update `RELEASE` in
`setup.sh`.

## Web UI

`./studio.sh` opens the Soranî studio in the browser (http://127.0.0.1:8765): search the corpora
by meaning or keyword, and write app text or spoken lines with their Latin reading and French
meaning. It writes with Claude Code (Opus) by default; `HEMU_WRITER=astra ./studio.sh` uses Codex.
It has its own retrieval and prompts: the `sorani` agent and `tools/film_pass.py` (translation
memory, house rules, lint) are not wired into it yet.

## Sources and credits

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
| AsoSoft Text Corpus v1.0 (Veisi, MohammadAmini, Hosseini, *Toward Kurdish language processing*, Digital Scholarship in the Humanities 35(1), 2020) | news, books, magazines | non-commercial; used with the authors' agreement | https://github.com/AsoSoft/AsoSoft-Text-Corpus · https://doi.org/10.1093/llc/fqy074 |
| Pewan (KLPP: Esmaili, Eliassi, Salavati, Aliabadi, Mohammadi, Yosefi, Hakimi 2013) | Soranî news articles | as published, cite the authors | https://github.com/klpp/pewan |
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

`tools/engine.py` is the single way to write or review Soranî with the whole base: retrieval
without a model (translation memory, reviewed app strings and reviewer corrections in written mode,
real spoken lines by meaning in dialogue mode), one call per 25 items to the chosen LLM
(`--engine claude`, default, Opus; or `--engine codex`), lint, and one repair call when lint flags
something. JSON in and out; the task format is at the top of the file.

Other agents use it through the MCP server `tools/mcp_server.py` (stdio, no network port), with
three tools: `sorani_write`, `sorani_review`, `sorani_search`. `./setup.sh --no-data --mcp`
registers it in Claude Code and prints the lines for Codex.

## Studio film pass

`python3 -I tools/film_pass.py < batch.json` writes or corrects the spoken lines of one film:
retrieval without a model, one call to the chosen engine with no tools (`--engine claude`, default, Opus; or `--engine codex`, gpt-6.1-sol), lint, and one repair call only when lint
flags a line. Input and output are documented at the top of the file. It exits with code 3 and
`{"status": "base_missing"}` when the data is not installed, so the studio keeps its draft.
Measured on three 14–18-line ad films (2026-12-11): Opus 37–55 s and about $0.30 per film, and it caught the one real meaning error (film 2 s10); Codex gpt-6.1-sol 85 s on film 2 and missed it.

## Before writing any Soranî text

1. Read `sources/owner-rules-2026-11.md` (owner decisions) and the glossary in
   `sources/TRANSLATION-NOTES.snapshot.md` (the source is `locales/TRANSLATION-NOTES.md`
   in hemu-mobile).
2. Search `data/app-sorani.jsonl` for the same or a sibling meaning and reuse its wording.
3. Search `data/corrections.jsonl` for the pattern: it holds what a native-level reviewer
   changed and why, and which of its proposals were refused and why.
4. Check real usage of each important word or turn of phrase: `python3 -I tools/find.py "<text>"`
   (app strings, corrections, 15,644 real sentences) and its sense: `python3 -I tools/dict.py <word>`.
- `python3 -I tools/corpus.py "<words>" [--spoken] [--variety Hewlêr] [--count]` — real usage in 8 M pieces of film dialogue, podcasts, web and Wikipedia; each hit tagged with its register (see `corpora/MANIFEST.md`).
5. Read the grammar notes in `grammar/` when a form is in doubt.
6. Run `python3 -I tools/lint.py --text "<text>"`.
7. Give the owner a Latin transliteration and the French meaning when he must choose.

## Files

- `data/app-sorani.jsonl`: every app string (key, English, Soranî, Kurmancî) with its
  status: `reviewed` (verdict and reason), `changed_after_review`, or `unreviewed`.
- `data/corrections.jsonl`: 255 proposed corrections from the 2026-11-29 review, each
  with the reviewer's reason and the decision (kept, adjusted, refused) and its reason.
- `tools/lint.py`: mechanical checks (Arabic letters, digits, decided words).
- `tools/find.py`, `tools/dict.py`: usage search and dictionary lookup (VejinLex).
- `corpora/`: real sentences (see its README for source and licence).
- `grammar/`: rules distilled from reference grammars, in our own words.
- `requests/`: wording requests from other sessions and the answers given.
- `sources/`: owner rules and a glossary snapshot.
- `BRIEF.md`: the project brief.

## Not here yet

Spoken-register rules and examples, server notification texts, store pages, ad copy,
film voice lines, the hemu.krd review, the December price-unit wording, Kurmancî rules,
and a blind test that measures the base against the reviewer.

## Where things are

- This repository: `~/dev/perfect-kurdish` (local git, not pushed). The old path `~/.hemu-ultra/kurdish-base` is a link to it.
- `corpora-local/` (git-ignored, ~11 GB): the corpus index `sorani.db`, the KurdishCorpus Soranî part and the unpacked Soranî catalogue archive. Rebuild the index with `python3 -I tools/build_index.py`.
- `sources/catalogue-2026-12-09/`: the catalogue of Soranî resources (83 entries, licences) that the corpora come from.
- The hidden test sets and their answers live outside, in `~/.hemu-ultra/kurdish-eval/`, so that an agent working from this repository cannot read them.
- `agents/sorani.md`: the agent definition (installed in `~/dev/hemu/.claude/agents/sorani.md`).

## Benchmark

- Build a hidden lot: `python3 -I evals/make_heldout.py ~/.hemu-ultra/kurdish-eval/<lot> <seed> <lot>` (records its keys in `evals/used-keys.json`, so later lots never reuse them). Each run gets its own folder; tell the agent to write only there.
- Score: `python3 -I <lot>/score.py <run>/answers.json` (detected, identical to the reviewer, false alarms). Lead with identical and false alarms; run every variant twice and compare item by item.
- Disagreements: `evals/adjudicate.py` then `evals/corpus_verdict.py`, plus a blind A/B jury of gpt-6.2-astra and gpt-6.2-sol at max effort, run with the ChatGPT app's signed-in Codex (`/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex --no-daemon exec --ephemeral …`; the old Personal profile was archived on 2026-12-10). The jury is unreliable on Arabic loanwords: never let it overrule a house rule.
- Lots: A (`heldout-2026-12-10`) is now a development set; B (`lot-b-2026-12-10`) is the test. Never study B's misses: tune on A, score on B.
