# Review (2026-12-11): price check sheet in the Sell flow (`sell.priceCheck.*`)

Reviewer: a fresh `sorani` agent (written mode), which did not write the strings, working from the base
(dossier, find, corpus, reviewer patterns). No native reader has checked it.
**Verdict: ship all six as written; change only `sell.priceFix`.**

| # | Key | Verdict | Final Soranî | Latin | French |
|---|---|---|---|---|---|
| 1 | sell.priceCheck.title | KEEP | نرخەکە دروستە؟ | Nirxeke dirust-e? | Le prix est-il correct ? |
| 2 | sell.priceCheck.high | KEEP | {{price}} بۆ ئەم جۆرە ڕیکلامە لە ئاسایی زۆر زیاترە. | {{price}} bo em core rîklame le asayî zor zyatre. | {{price}}, c'est beaucoup plus que d'habitude pour ce type d'annonce. |
| 3 | sell.priceCheck.low | KEEP | {{price}} بۆ ئەم جۆرە ڕیکلامە لە ئاسایی زۆر کەمترە. | {{price}} bo em core rîklame le asayî zor kemtre. | {{price}}, c'est beaucoup moins que d'habitude pour ce type d'annonce. |
| 4 | sell.priceCheck.useSuggestion | KEEP | بیگۆڕە بۆ {{suggestion}} | Bîgorre bo {{suggestion}} | Change-le en {{suggestion}} |
| 5 | sell.priceCheck.edit | KEEP | نرخەکە بگۆڕە | Nirxeke bigorre | Change le prix |
| 6 | sell.priceCheck.keep | KEEP | {{price}} بهێڵەرەوە | {{price}} bihêllerewe | Garde {{price}} |
| 7 | sell.priceFix | CHANGE | ڕاستی بکەرەوە | Rrastî bikerewe | Corrige(-le) |

## Reasons

1. Short and natural; «دروست» for "right/valid" matches reviewed strings (auth.errors.validationFailed, search.rejectedBody). The sheet catches typing slips, so "correct" is the right sense. The owner also asked about «ئایا نرخەکە دادپەروەرانەیە؟»: grammatical but wrong here («دادپەروەرانە» is moral/legal "just", sounds like an accusation; «ئایا» is article register). Keep «نرخەکە دروستە؟».
2–3. Correct and parallel; leave as is (reviewer rule 23). «جۆر» = "type, sorte", the same word the Sell flow already uses in reviewed «چ جۆرە شتێکە؟». «زیاتر» is fine: 17 reviewed strings use it, including filters.rangeInverted; the reviewer never replaced «زیاتر» as Arabic.
4. Owner's choice; imperative for an action button (rule 13).
5. Imperative + «ـەکە» for the thing on screen (rules 13, 16).
6. Same form as the reviewed Sell-flow button sell.leaveKeepDraft «ڕەشنووسەکە بهێڵەرەوە». (Settings/listing use «بهێڵەوە»; unifying the app is a separate decision.)
7. «بکەوە» is the clipped spoken form; the reviewer set the standard «تاقی بکەرەوە» over «تاقی بکەوە» (rule 20). «بکەوە» can also be misread as from «کەوتن» ("fall"). Was unreviewed. TRANSLATION-NOTES still shows the old form: update it there too.

## Placeholder at the start of a right-to-left line (#2, #3, #6)

Safe on one condition: Soranî digits and «٬» are direction-neutral, so the line takes the right-to-left direction from the first Kurdish letter and from the app's RTL layout. Reviewed strings already start with a placeholder (home.followedEmptyTitle, profile.blockConfirmTitle). **Condition for the dev:** the price formatter must never put Latin digits, «$» or a Latin unit before the number in ckb. Not checked here.

## For a native speaker (none blocks shipping)

- #2/#3: «لە ئاسایی» alone vs «لە نرخی ئاسایی».
- #4/#5: both use «گۆڕین» on the same sheet; check a seller tells the two buttons apart at a glance.
- #6 with a real value, «٩٠٬٠٠٠ دۆلار بهێڵەرەوە»: reads as "keep this price", not "keep this money".
