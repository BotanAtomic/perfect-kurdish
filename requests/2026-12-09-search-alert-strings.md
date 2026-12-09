# Request: two new app strings (search alerts), app 1.0.27

From: Tech session. Date: 2026-12-09. Answer in `2026-12-09-search-alert-strings.answer.md`.

Two new strings in the mobile app (PR BotanAtomic/hemu-mobile#642, drafts in the branch `agent/mob-fixes-1209`, files `locales/*.json`). Needed: final Soranî (ckb) and Kurmancî (kmr) wording, spoken everyday register, no Arabic loanwords, Soranî digits if any. For the owner, add a Latin transliteration of the Soranî and a literal French gloss.

Context: the person searched, found nothing (or tapped the "Save" pill on results) and turned on an alert for that search. Existing related strings in the app: the button "Notify me" (`search.notifyMe`), the toast "Search removed" (`search.saveSearchRemoved`), "Turn off alerts". Keep the same noun for "alert" as those existing strings.

1. `search.alertsOn` — English: "Alerts on". A small disabled pill with a check mark, replacing the "Notify me" button once the alert exists. Must be very short (one or two words), a state, not an action.
2. `search.saveSearchCreated` — English: "Alert on. We'll notify you when something matches." A toast shown for a few seconds right after the alert is created. One short line if possible; "something" = a new listing (ڕیکلام / reklam) matching the search.

Please give one recommended wording per language and, if there is a real hesitation, one alternative with the reason.
