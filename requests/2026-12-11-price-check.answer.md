# Answer (2026-12-11): price check sheet in the Sell flow (`sell.priceCheck.*`)

Status: written in **written mode** (app strings) from the base: the app's ckb locale, the
reviewer patterns, the corpus. Lint is clean. **No native reader has checked it.** The owner
approves before release.

Context: after Continue on the price step, a small sheet that never blocks. «{{price}}» and
«{{suggestion}}» arrive already formatted with their unit, e.g. «٩٠٬٠٠٠ دۆلار».

## 1. `sell.priceCheck.title` ("Is the price right?", sheet title)

| | Recommended |
|---|---|
| ckb | نرخەکە دروستە؟ |
| Latin | Nirxeke durste? |
| French | « Le prix est juste ? » (litt. « le prix est correct ? ») |

- «نرخەکە»: the price is on screen, so it takes «ـەکە» (rule 16). «دروست / دروست نییە» is
  how the app already says "right / not right" (auth.errors.validationFailed,
  search.rejectedBody). I did not use «ڕاستە؟» because it can read as "is the price true/honest?".

## 2. `sell.priceCheck.high` (body, price too high)

| | Recommended |
|---|---|
| ckb | {{price}} بۆ ئەم جۆرە ڕیکلامە لە ئاسایی زۆر زیاترە. |
| Latin | {{price}} bo em core rîklame le asayî zor zyatre. |
| French | « {{price}}, pour ce genre d'annonce, c'est beaucoup plus que d'habitude. » |

## 3. `sell.priceCheck.low` (body, price too low)

| | Recommended |
|---|---|
| ckb | {{price}} بۆ ئەم جۆرە ڕیکلامە لە ئاسایی زۆر کەمترە. |
| Latin | {{price}} bo em core rîklame le asayî zor kemtre. |
| French | « {{price}}, pour ce genre d'annonce, c'est beaucoup moins que d'habitude. » |

- Example on screen: «٩٬٠٠٠٬٠٠٠ دۆلار بۆ ئەم جۆرە ڕیکلامە لە ئاسایی زۆر زیاترە.»
- «لە ئاسایی زیاتر / کەمتر» ("more / less than usual") is the everyday comparison and is
  attested in the corpus. «ئاسایی» is a Kurdish word, not an Arabic loan. «زۆر» sits right
  before the comparative, which gives "much more".
- I avoided the more literal «لە نرخی ئاسایی ئەم جۆرە ڕیکلامانە» ("than the usual price
  of these listings"). «نرخی ڕیکلام» can read as what it costs to *place* a listing, the
  ambiguity that reviewer rule 1 warns about. With «بۆ ئەم جۆرە ڕیکلامە», the amount
  belongs to the item being sold.
- The two texts differ in one word only (parallel, rule 17). The verb comes last.

## 4. `sell.priceCheck.useSuggestion` ("Change to {{suggestion}}", primary button)

| | Recommended | Alternative |
|---|---|---|
| ckb | بیگۆڕە بۆ {{suggestion}} | بیکە بە {{suggestion}} |
| Latin | Bîgorre bo {{suggestion}} | Bîke be {{suggestion}} |
| French | « Change-le en {{suggestion}} » | « Mets-le à {{suggestion}} » (litt. « fais-le {{suggestion}} ») |

- Recommended: it is an imperative button (rule 13). It uses the same verb «گۆڕین» as the
  sibling button #5 «نرخەکە بگۆڕە», and both translate "Change" on the same sheet (rule 5).
- Real hesitation: «بیکە بە ٩٠٬٠٠٠ دۆلار» is shorter and very everyday. It is how people
  say "make it 90,000" when they talk about a price. If the owner wants the most spoken
  feel, take it. Then #5 could stay «نرخەکە بگۆڕە»: it is a different action (back to the field).

## 5. `sell.priceCheck.edit` ("Change the price", back to the price field)

| | Recommended |
|---|---|
| ckb | نرخەکە بگۆڕە |
| Latin | Nirxeke bigorre |
| French | « Change le prix » |

- Imperative with «ـەکە» (rules 13 and 16). It matches the app's «وێنە بگۆڕە» (profile.changePhoto).

## 6. `sell.priceCheck.keep` ("Keep {{price}}", secondary button)

| | Recommended |
|---|---|
| ckb | {{price}} بهێڵەرەوە |
| Latin | {{price}} bihêllerewe |
| French | « Garde {{price}} » |

- Same verb and form as the reviewed button in the same Sell flow, «ڕەشنووسەکە بهێڵەرەوە»
  (sell.leaveKeepDraft, "Keep draft"). Other screens use the short form «بهێڵەوە»
  (listing.keepIt, settings.keepMyAccount). Inside the Sell flow, «بهێڵەرەوە» is the
  consistent choice.
- Example: «٩٬٠٠٠٬٠٠٠ دۆلار بهێڵەرەوە».

## For a native speaker to check

- #2/#3: whether «بۆ ئەم جۆرە ڕیکلامە» reads naturally as "for this kind of item" to a
  seller. A more everyday fallback is «بۆ ئەم جۆرە شتە» ("for this kind of thing"). It
  drops «ڕیکلام», but its meaning cannot be misread.
- #4: «بیگۆڕە بۆ» or «بیکە بە» (see above).

## Found on the way (not part of this request, not changed)

- `sell.priceFix` («ڕاستی بکەوە», "Fix") is on this same price step. It uses the clipped
  imperative that the reviewer corrected elsewhere («تاقی بکەوە» → «تاقی بکەرەوە»). The
  standard form is **«ڕاستی بکەرەوە»**. It came in with the price units (#639) as the
  owner's draft and has not been reviewed, like `sell.priceDidYouMean` and
  `sell.priceDinarStep`.
