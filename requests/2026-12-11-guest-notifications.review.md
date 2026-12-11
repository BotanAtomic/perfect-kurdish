# Review (2026-12-11): guest Settings, notification strings

Reviewer: a fresh `sorani` agent (written mode) that did not write the strings, working from the base
(dossier, find, corpus, reviewer patterns). No native reader has checked it.
**Verdict: keep #1 and #2; change #3 by dropping «ـیش» (take the answer file's own fallback).**

| # | Key | Verdict | Final Soranî |
|---|---|---|---|
| 1 | settings.signInBenefits | KEEP | بچۆ ژوورەوە بۆ ئەوەی گەڕانەکانت پاشەکەوت بکەیت، ئاگادارکردنەوەیان بۆ وەربگریت و پەیام بۆ فرۆشیاران بنێریت. |
| 2 | settings.guestNote | KEEP | گەڕانە پاشەکەوتکراوەکان پێویستیان بە هەژمارە، بۆیە لێرە نیشان نادرێن. |
| 3 | settings.guestNotificationsNote | CHANGE | ئەم ئاگادارکردنەوانە لەسەر ئەم مۆبایلە پێت دەگەن. بچۆ ژوورەوە بۆ ئەوەی ئاگادارکردنەوەی گەڕانە پاشەکەوتکراوەکان و پەیامەکانت پێ بگات. |

#3 Latin: Em agadarkirdinewane leser em mobayle pêt degen. Biço jûrewe bo ewey agadarkirdinewey gerane paşekewtkirawekan û peyamekant pê bigat.
#3 French: « Ces notifications t'arrivent sur ce téléphone. Connecte-toi pour recevoir les alertes de tes recherches enregistrées et de tes messages. »

## Reasons

1. Correct and natural. «ئاگادارکردنەوەیان بۆ وەربگریت» = "get alerts for them" («ـیان» = "them" after «بۆ», attached to the noun before it, like the reviewed «پەیامی بۆ بنێرە»). «پەیام بۆ فرۆشیاران بنێریت» repeats the reviewed account.guestMessage. List punctuation follows rule 8. Keep (rule 23).
2. The reviewed sentence minus the false item; plural subject still agrees with «پێویستیان» / «نادرێن». Keep.
3. On the last item, «پەیامەکانیشت» reads as "and your messages too": it pulls «پەیامەکان» out of the alert phrase and makes it a second subject ("the messages themselves reach you"), which no longer agrees with singular «پێ بگات». Without «ـیش» the phrase is one unit, «ئاگادارکردنەوەی [گەڕانە پاشەکەوتکراوەکان و پەیامەکان]», headed by singular «ئاگادارکردنەوە», so «پێ بگات» is right, and "also" is already clear from the first sentence. «پەیامەکانت پێ بگات» puts "to you" where the house puts it (reviewed settings.pushOffBody «ئاگادارکردنەوەکانت پێبگات»). Keep «پێ بگات» as two words (rule 20).

## For a native speaker (none blocks shipping)

- #3: does dropping «ـیش» lose a nuance a native reader would expect? (Judgement call.)
- #1 says «ئاگادارکردنەوە … وەربگریت», #3 says «ئاگادارکردنەوە … پێ بگات»: acceptable on one screen?
- #3 first sentence: «لەسەر ئەم مۆبایلە پێت دەگەن» for "come to this phone".
- Out of scope: settings.pushOffBody joins «پێبدە» / «پێبگات» against rule 20; worth its own fix later.
