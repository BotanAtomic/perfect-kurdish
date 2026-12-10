# Answer from hemu-22 (2026-12-09): search alert strings, app 1.0.27

Status: written with the base (app wording, corpus, grammar notes); mechanical check clean.
**Not checked by a native reader.** The owner approves before release. My Kurmancî is
less sure than my Soranî, and the owner does not read Kurmancî.

## 1. `search.alertsOn` ("Alerts on", pill, a state)

| | Recommended | Alternative |
|---|---|---|
| ckb | ئاگادارکردنەوە هەڵکراوە | ئاگادار دەکرێیتەوە |
| Latin | Agadarkirdinewe hellkirawe | Agadar dekrêytewe |
| French | « L'alerte est activée » | « Tu seras prévenu » |
| kmr | Agahdarî vekirî ye | Tu yê bêyî agahdarkirin |

- Why the recommended one: the app already says «ئاگادارکردنەوە بۆ «…» هەڵکرا» (alertsOnFor)
  and «ئاگادارکردنەوە کوژاوەتەوە» (alertsOff). «هەڵکراوە» is the matching state ("is switched
  on"). The draft's «چالاکە» ("is active") is correct Soranî, but in the app «چالاک» is the
  word for a live listing, and on/off for alerts is already «هەڵکرا / کوژایەوە».
- Why an alternative: the recommended text is 23 characters, longer than the button it
  replaces («ئاگادارم بکەرەوە», 16). If the pill is too wide, «ئاگادار دەکرێیتەوە» (18) mirrors
  the button ("Notify me" → "You will be notified"), is a state, keeps the same root, and
  the exact sentence is attested in the corpus.
- kmr: the draft «Agahdarî vekirî ye» is kept; it pairs with the app's «girtî» / «hatin vekirin».

## 2. `search.saveSearchCreated` (toast)

- ckb: ئاگادارکردنەوە هەڵکرا. هەر کاتێک ڕیکلامێکی وا بڵاو کرایەوە، ئاگادارت دەکەینەوە.
- Latin: Agadarkirdinewe hellkira. Her katêk rîklamêkî wa billaw kirayewe, agadart dekeynewe.
- French: « Alerte activée. Dès qu'une annonce de ce genre est publiée, nous te prévenons. »
- kmr: Agahdarî hat vekirin. Dema reklamên wiha werin weşandin, em ê te agahdar bikin.
  (French: « L'alerte a été activée. Quand des annonces de ce genre seront publiées, nous te préviendrons. »)

- Why: «هەڵکرا» is the app's own word for an alert just turned on. «هەر کاتێک … ئاگادارت
  دەکەینەوە» is the wording already used in search.noResults and in the official replies sent
  on 2026-12-04. «ڕیکلامێکی وا» ("a listing like that") is the everyday way to say "something
  that matches"; the draft's «شتێکی گونجاو» means "something suitable", which is vaguer and
  does not say it is a listing. Compound verb written apart («بڵاو کرایەوە») as the app does.
- kmr: the plural «reklamên wiha» avoids the gender of "reklam", which the app itself uses
  both ways («reklamekî» and «reklamekê»). «weşandin» is the app's verb for publishing.
- If one line is required in ckb, drop the first sentence: the pill already shows the state.
  «هەر کاتێک ڕیکلامێکی وا بڵاو کرایەوە، ئاگادارت دەکەینەوە.»

## Found on the way (not part of this request)

- Kurmancî uses two nouns for "alert": «agahdarî» (settings, turnOffAlerts, notifyMe) and
  «hişyarî» (search.savedPage.alertsOff / alertsOffFor / alertsOnFor). One should be chosen.
- Kurmancî "reklam" has two genders in the app (home.emptySingleBody «reklamekî»,
  favorites.emptyBody «reklamekê»).
- `search.notifyMe` («ئاگادارم بکەرەوە») was added after the 2026-11-29 review and has not
  been reviewed; it looks right and matches the corpus.

## Outcome

2026-12-09: the owner approved the recommended versions (not the short alternative) in the Tech session; merged verbatim in hemu-mobile #642 (reported by Tech 2026-12-10).
