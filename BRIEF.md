# Kurdish reference base: brief for the dedicated session

Owner decision, 2026-12-08: Kurdish wording becomes its own project, run by a
dedicated Claude session. Every other hemû session asks that session whenever a task
involves Kurdish text (app, notifications, website, store pages, ads, film voices).
The owner's Kurdish reviewer is the AI he calls "mazdak".

## Goal

One reference of validated Kurdish (Soranî first, Kurmancî second) that any session
can query: validated phrases, validated terms, the corrections made so far and their
reasons, and the mistakes to avoid. Today this knowledge is spread over several places
and the reasons for the corrections are not kept next to the text.

## What already exists (read these first)

- Validated glossary (about 25 terms, source and date per row) and the rule that new
  catalogue strings reuse it: `locales/TRANSLATION-NOTES.md` in `BotanAtomic/hemu-mobile`,
  at `origin/main`.
- The app's Soranî strings, all 1,128 reviewed at the end of November 2026:
  `locales/sorani/common.json` and `locales/sorani/ios-permissions.json` in the same
  repository. Kurmancî is in `locales/kurmanci/`.
- The review history, outside any repository:
  - `~/.hemu-ultra/sorani-mazdak/` (first pass, superseded) and
    `~/.hemu-ultra/sorani-mazdak/v2/` (56 blocks sent, replies, `changes.json`,
    `decisions.json`, `final.json`: 255 proposed changes, 233 kept, 14 adjusted,
    8 refused, each with a reason).
  - `~/.hemu-ultra/site-kurdish-review/` (hemu.krd review, Soranî and Kurmancî).
- Memory notes of the hemû project (`~/.claude/projects/-Users-botan-ahmad-dev-hemu/memory/`):
  `sorani-mazdek-review.md`, `sorani-mazdak-review.md`, `hemu-sorani-no-arabic-loanwords.md`,
  `sorani-voice-check.md`, `hemu-price-units.md` (price-unit wording corrected in
  December 2026, not yet in the glossary).

## Known gaps

- The glossary holds terms only: no sentence patterns, no reasons, no list of mistakes.
- Text outside the app is not gathered anywhere: server notification texts
  (`hemu-supabase`), store pages, ad copy, film voice lines (`marketing-studio`).
- Recent corrections (price units, 1.0.26) are in the app but not in the glossary.

## Owner's standing rules for Kurdish copy

- Kurdish words, not Arabic loanwords. A listing is «ڕیکلام» in Soranî and "reklam"
  in Kurmancî, everywhere. Soranî text uses Soranî digits.
- Never mention AI in the app or its store pages.
- The owner does not read Kurmancî, and reads Soranî script with difficulty: when he
  must choose a wording, give the Latin transliteration and a French meaning.
- In French chat with him, write "annonce", not the Kurdish word.
- Soranî notification and app texts go to him for review before release.
- A reviewer's suggestion is checked before it is applied: earlier reviews proposed
  changes that broke the glossary or left sibling strings inconsistent. A smaller
  reviewer model made real mistakes; weigh its answers accordingly.

## To decide with the owner at the start

- Where the base lives (its own repository, or a folder in an existing one) and its
  format. Other sessions need to read it without asking, and ask only for new wording.
- Whether the validated glossary in `hemu-mobile` stays the source for app strings or
  is generated from the base.
- The name of this session, so the other sessions can address it.

## Other sessions on the project (2026-12-08)

`hemu-09` (releases, product data), `hemu-8c` (Meta and TikTok ads, sole editor of
campaigns), `hemu-63` (product analytics), `hemu-8d` (marketing studio). The owner asked
every session to contact the others directly when a decision or a blocker concerns them.
