# hemû Kurdish base

Goal (owner, 2026-12-09): a repository that lets an LLM write excellent **spoken Soranî**
for hemû without an outside reviewer. Kurmancî comes second.
Run by the Kurdish session (`hemu-22`); other sessions ask it for any Kurdish text.

## Install on another machine

```
git clone git@github.com:BotanAtomic/perfect-kurdish.git ~/dev/perfect-kurdish
cd ~/dev/perfect-kurdish && ./setup.sh --agent
```

Git holds the code, rules and small data. The large data (about 4.5 GB to download, 10 GB
unzipped) is attached to the `data-2026-12-11` GitHub release: `corpora-local` and the Soranî
studio index that `tools/semantic.py` reads. `setup.sh` downloads it, checks it, unzips it and runs
a smoke test; `--agent` links `agents/sorani.md` into `~/.claude/agents/`. Meaning search also
needs a Gemini key (`GEMINI_API_KEY`); set `HEMU_SORANI_STUDIO` when the studio index is not at
its default path.

The public data leaves out the sources that may not be redistributed (OpenSubtitles, TED2020,
the news pairs, OPUS-100) and hemû's own strings and notes: see `DATA-LICENCES.md`. It is built
from the local data by `tools/make_public_data.py`; publish a new `data-<date>` release and update
`RELEASE` in `setup.sh` after the corpora or indexes change.

## Studio film pass

`python3 -I tools/film_pass.py < batch.json` writes or corrects the spoken lines of one film:
retrieval without a model, one Opus call with no tools, lint, and one repair call only when lint
flags a line. Input and output are documented at the top of the file. It exits with code 3 and
`{"status": "base_missing"}` when the data is not installed, so the studio keeps its draft.
Measured on three 14–18-line ad films (2026-12-11): 37–55 s and about $0.30 per film.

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
