# Answer (2026-12-11): guest Settings, notification strings

Mode: **written** (on-screen app strings), kept plain and everyday. The request asked for a
"spoken everyday register"; for app strings the house rule is written mode (Kurdish words,
standard spelling, plain second person), which is also everyday Soranî, not literary.

Status: written with the base (reviewed app strings, reviewer patterns, corpus); lint clean.
**Not checked by a native reader.** The owner approves before release.

Words reused from the app: sign in in a sentence = «بچۆ ژوورەوە» (the button stays
«چوونەژوورەوە»); notification/alert = «ئاگادارکردنەوە»; saved searches = «گەڕانە پاشەکەوتکراوەکان»;
account = «هەژمار»; message = «پەیام»; phone = «مۆبایل» (as in settings.pushOffBody).

## 1. `settings.signInBenefits` (card text under the sign-in prompt)

English: "Sign in to save your searches, get alerts for them and chat with sellers."

- ckb: بچۆ ژوورەوە بۆ ئەوەی گەڕانەکانت پاشەکەوت بکەیت، ئاگادارکردنەوەیان بۆ وەربگریت و پەیام بۆ فرۆشیاران بنێریت.
- Latin: Biço jûrewe bo ewey geranekant paşekewt bikeyt, agadarkirdineweyan bo werbigrît û peyam bo froşyaran binêrît.
- French (littéral) : « Entre (connecte-toi) pour que tu enregistres tes recherches, que tu reçoives leurs alertes et que tu envoies des messages aux vendeurs. »

Why: same frame as the reviewed sign-in texts («بچۆ ژوورەوە بۆ ئەوەی …», auth.gate.follow.body).
"Chat with sellers" is said with the app's own verb, «پەیام … بنێریت» (inbox.emptyBody «پەیام
بۆ فرۆشیار بنێرە», auth.gate.message.title «بۆ ناردنی پەیام»); in the app «گفتوگۆ» is only the
noun "conversation", and string 3 on the same screen also says «پەیامەکان». «ئاگادارکردنەوەیان بۆ
وەربگریت» keeps "for them" (the alerts belong to the saved searches). No alternative: no real
hesitation left.

## 2. `settings.guestNote` (footnote at the bottom of Settings)

English: "Saved searches need an account, so they are not in this list."

- ckb: گەڕانە پاشەکەوتکراوەکان پێویستیان بە هەژمارە، بۆیە لێرە نیشان نادرێن.
- Latin: Gerane paşekewtkirawekan pêwîstyan be hejmare, boye lêre nîşan nadrên.
- French (littéral) : « Les recherches enregistrées ont besoin d'un compte, c'est pourquoi elles ne sont pas affichées ici. »

Why: this is the reviewed sentence with only «ئاگادارکردنەوە و» ("notifications and") removed,
which was the false part. The rest was already corrected by the native reviewer, so it stays.

## 3. `settings.guestNotificationsNote` (new; footnote under the guest's notification switches)

English: "These notifications come to this phone. Sign in to also get alerts for your saved searches and your messages."

- ckb: ئەم ئاگادارکردنەوانە لەسەر ئەم مۆبایلە پێت دەگەن. بچۆ ژوورەوە بۆ ئەوەی ئاگادارکردنەوەی گەڕانە پاشەکەوتکراوەکان و پەیامەکانیشت پێ بگات.
- Latin: Em agadarkirdinewane leser em mobayle pêt degen. Biço jûrewe bo ewey agadarkirdinewey gerane paşekewtkirawekan û peyamekanîşt pê bigat.
- French (littéral) : « Ces notifications t'arrivent sur ce téléphone. Entre (connecte-toi) pour que les alertes des recherches enregistrées et de tes messages t'arrivent aussi. »

Why: «لەسەر ئەم مۆبایلە … پێت دەگەن» follows the reviewed settings.pushOffBody («لەسەر ئەم
مۆبایلە … ئاگادارکردنەوەکانت پێبگات»). «ئاگادارکردنەوەی گەڕانە پاشەکەوتکراوەکان» is exactly the
reviewed label of the members' switch (settings.savedSearchMatches). "Also" is the suffix «ـیش».
I did not add "only" to "this phone": the English does not say it.

**For a native reader to check:** in «… و پەیامەکانیشت پێ بگات», «ـیش» ("also") and «ـت» ("to
you") both sit on the last item. I read «ـیش» as covering the whole phrase ("these alerts too,
in addition to the ones above"), but it could be read as "and your messages too". If it reads
that way, drop "also": «… و پەیامەکانت پێ بگات.» (the footnote sits under the switches, so
"in addition" is already clear).
  - Latin: Biço jûrewe bo ewey agadarkirdinewey gerane paşekewtkirawekan û peyamekant pê bigat.
  - French (littéral) : « Entre (connecte-toi) pour que les alertes des recherches enregistrées et de tes messages t'arrivent. »

This check does not block: the recommended line ships unless a native reader objects.

## Found on the way (not part of this request)

- settings.pushOffBody joins compound verbs: «ڕێگەیان پێبدە», «پێبگات». The reviewer's spelling
  rule (pattern 20) splits them («ڕێگەیان پێ بدە», «پێ بگات»), as settings.pushPermissionRequiredSub
  already does. String 3 above uses the split form; pushOffBody is left as it is for now.

## 4. settings.sellingTips (added)

English: "Selling tips". This is the label of a switch on the guest Notifications page for an occasional push, about once a week, that encourages you to sell something you no longer use.

Mode: **written** (an on-screen label). Lint is clean. **Not checked by a native reader.**

- ckb: ئامۆژگاریی فرۆشتن
- Latin: Amojgarîy froştin
- French (littéral) : « conseils de vente » (mot à mot : « conseils du vendre »)

Why: it has the same shape as the neighbouring labels: a noun phrase, no copula, no verb, singular. The ezafe is spelled «ـیی», as in the reviewed «چالاکیی ڕیکلامەکانم». «ئامۆژگاری» is a Kurdish word, not Arabic, and it is the usual word for practical tips in Soranî writing («چەند ئامۆژگارییەک بۆ …», «ئامۆژگاری بۆ خاوەن پرۆژەکان»), not only for moral advice. «فرۆشتن» is the app's reviewed word for selling (tabs.sell, «بۆ فرۆشتن»). No alternative is given because there is no real hesitation.

Words ruled out:
- «پێشنیاری فرۆشتن» ("selling suggestions"): in the app «پێشنیار» means a price offer («پێشنیاری بەرامبەر»), so it would read as "sale offer" (rules 1 and 5).
- «نەسیحەت»: an Arabic loanword.
- «ڕێنمایی»: it means instructions or guidelines, which is too formal for a gentle weekly nudge.
- «فێڵ» (a translator's rendering of "tips"): it means "trick" or "deceit".

Note: the push itself is a nudge to sell rather than a tip, so "tips" describes it only loosely, in English as in Soranî. If the owner wants the label to name the content more exactly, that is an English copy decision first. It does not block shipping.
