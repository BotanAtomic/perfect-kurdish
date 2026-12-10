# Reviewer patterns: Soranî UI copy for hemû

> Distilled on 2026-12-10 from 195 of the 255 corrections (60 are held out as a hidden test in ~/.hemu-ultra/kurdish-eval). Regenerate from all 255 once the test is retired.


Source: 195 corrections by a native Soranî reviewer (175 kept, 12 adjusted by the owner, 8 refused), plus the owner's rules (`sources/owner-rules-2026-11.md`). Every example below is `before → final` (the text that shipped), cited by key. "Strength" counts the rows that show the pattern.

There are 24 numbered patterns (22–24 are calibration rules added on 2026-12-10). The two closing sections (owner adjustments and refusals) are guardrails, not patterns.

How to read the strength labels: **strong** means 8 or more rows with no counter-example. **Medium** means 3–7 rows. **Weak/mixed** means the data goes both ways, so follow the stated tie-breaker.

---

## A. Meaning and word choice

### 1. Replace any word that a reader could take for another meaning (strong, ~30 rows)
The reviewer's most frequent fix is a word that is correct Kurdish but means something else in context. Ask what a buyer would read first, then pick the unambiguous word, even if it is longer.
- home.emptySingleTitle: «لێرە ئارامە» → «لێرە بێدەنگە» ("Quiet around here"). «ئارام» sounds like a comment on the area's safety.
- home.similarToSaved: «وەک پاشەکەوتەکانت» → «وەک پاشەکەوتکراوەکانت» ("similar to saved"). The first form can mean "your savings".
- favorites.loadBody: «پەیوەندییەکەت بپشکنە» → «پەیوەندیی ئینتەرنێتەکەت بپشکنە» ("Check your connection"). Bare «پەیوەندی» can mean "contact".
- Further examples: تۆمارکردن (recording) → خۆتۆمارکردن (sign up); پێشبینین (forecast) → پێشاندان (preview); بیبە دواتر (later in time) → بیبە دواوە (back in the order); هاوبەش نەکراوە → نیشان نادرێت (a phone number "not shared"); گەڕان (search) → سەیرکردن (browse); تا (until) → لانیزۆر (at most); چەند ڕەنگ (how many colours?) → ڕەنگاوڕەنگ; دەستکرد (handmade) → سینتێتیک; سوێد (Sweden) → چەرمی سوێد; یاری → یاری ڤیدیۆیی; دواییەکان → گەڕانە دواییەکان; نیشان بدرێت ("be shown") → نیشانی بکەیت ("mark it"); نوێ بکرێتەوە ("renew/bump") → دۆخی … بگۆڕدرێت / نەگۆڕدرا; پارێزراوە (protected) → پاشەکەوت کراوە (saved).

### 2. Choose the verb that names the exact action (medium, ~8 rows)
- chat.v2.agreementNote: «وردەکارییەکان لەگەڵ فرۆشیار ڕێک بخە» → «لەسەر وردەکارییەکان لەگەڵ فرۆشیار ڕێک بکەوە» ("Agree the details with the seller"). The first means "arrange"; the second means "reach agreement".
- auth.errors.verifyOffline: «کۆدەکە دووبارە بنووسە» → «دووبارە کۆدەکە تاقی بکەرەوە» ("Try the code again"). The code was fine, so the user retries rather than retypes.
- listing.imageZoomHint: «بە دوو پەنجە بیکەرەوە» → «دوو پەنجە لێک بکەرەوە» ("Pinch to zoom"). The first reads as "open it".
- Also:
  - داواکارییە بکات → بنێرێت ("make a request")
  - ماونەتەوە (left over) → هەڵگیراون (kept)
  - پەیوەندی بکە (make a call) → بە ئینتەرنێتەوە پەیوەست بە (connect)

### 3. Category and option labels name the concrete things buyers look for (medium, 7 rows)
Do not use an abstraction, a service or a vague "goods" phrase.
- taxonomy.options.lighting: «ڕووناکی» → «چرا و گڵۆپ» ("Lighting"; lamps and bulbs, not brightness).
- taxonomy.options.decor: «ڕازاندنەوەی ماڵ» → «کەلوپەلی ڕازاندنەوە» ("Home décor"; items, not a decorating service).
- taxonomy.options.outerwear: «جلوبەرگی دەرەوە» → «چاکەت و پاڵتۆ» ("Outerwear"; the first reads as "going-out clothes").
- Also:
  - کەلوپەلی ماڵ → مۆبیلیا (furniture)
  - کۆکراوەکان → کەلوپەلی کۆکردنەوە (collectibles)
  - جلوبەرگی سەرەوە و کراس → بلووز و کراس
  - شال → ملپێچ و شاڵ (cover both scarves and shawls)

### 4. Arabic loanwords out; everyday non-Arabic loans may stay (strong, ~25 rows; nuanced)
Replace Arabic words and the Arabic «ـات» plural with Kurdish words. European or English loans that sellers really use are kept, and sometimes introduced, when the Kurdish option is vague. An English loan is replaced only when a common Kurdish word exists.
- Arabic replaced: وەسف → ڕوونکردنەوە / باسی بکە; قبوڵ → پەسەند; مادە → کەرەستە (6 rows); شوقە → ئەپارتمان; حەمام → گەرماو; سەلامەت → پارێزراو; قوماش → پارچە (fabric, in a material list); سندووق dropped; حەیاپۆش → داپۆشراو; غاز → گاز.
- The «ـات» plural dropped: ئەلیکترۆنیات → ئامێری ئەلیکترۆنی / ئەلیکترۆنی; ئاکسسوارات → ئاکسسوار; مۆبیلیات → کەلوپەلی ناوماڵ.
- English replaced: ئۆفلاینیت → ئینتەرنێتت نییە (home.offlineAction, listing.offline); ئۆفیس → نووسینگە; کامیۆن → بارهەڵگر; Latin «PC» dropped from an RTL label.
- Loans kept or introduced: مۆبیلیا, سینتێتیک, بلووز, ئاکسسوار, Apple ID; کۆپی (the owner refused to replace it); لایت, یەدەگ, گێڕ (glossary).
- عیار → عەیار: an established trade term with no Kurdish alternative, so only the spelling is fixed.
- Shorter native forms are welcome: بەلایەنی کەمەوە → لانیکەم. The reviewer also called مەودا non-native: مەودای نرخەکە → سنووری نرخ.

### 5. One concept, one word, one spelling, across the whole app (strong, ~20 rows)
Use the decided term over any fresh synonym. When two keys share an English source, give them the same Soranî.
- Retry is always «دووبارە هەوڵ بدەرەوە»; never «هەوڵ بدە» or joined «هەوڵبدەرەوە» (auth.providerCancelledTitle, errors.rejectedBody, home.feedErrorBody, auth.tryAgainIn). A bare "Retry" button is «هەوڵ بدەرەوە» (errors.retryShort; «دووبارە» alone means only "again").
- auth.gate.save.body: «ڕیکلامانە هەڵبگریت» → «ڕیکلامانە پاشەکەوت بکەیت» ("keep listings you love"; save = «پاشەکەوت»).
- settings.reportReviewed: «ڕاپۆرتەکە پشکنرایەوە» → «ڕاپۆرت پێداچوونەوەی بۆ کرا» (review = «پێداچوونەوە»). settings.reauthBody uses «پشتڕاستکردنەوە» for "confirm" throughout that flow.
- Other consistency fixes:
  - common.moreOptions «بژاردە»
  - account.signIn «چوونەژوورەوە»
  - chat.v2.counter «پێشنیاری بەرامبەر»
  - search.loadErrorTitle matches home.feedErrorTitle

## B. Grammar

### 6. Complete circumpositions; never leave a bare preposition (strong, ~16 rows)
- "in X" = «لە … دا»: search.resultCountInCategory «لە {{category}}» → «لە {{category}}دا» ("results in {{category}}"); chat.v2.messageActions.saved «لە وێنەکاندا پاشەکەوت کرا» ("Saved to Photos"; bare «لە» reads as "from"). Also photoPicker.cameraPermissionDenied, search.noResults.categoryTitle, chat.v2.pickerSearch «لە ڕیکلامەکانیدا».
- "with/to" = «بە … ەوە»: settings.helpContactSupport «پەیوەندی بە پشتگیری» → «پەیوەندیکردن بە پشتگیرییەوە» ("Contact support"); taxonomy.options.new_with_tags «نوێ بە تاگ» → «نوێ بە تاگەوە» ("New with tags").
- "since/from" = «لە … ەوە» / «لە … بەدواوە»: profile.memberSince «لە ساڵی {{year}}» → «لە ساڵی {{year}}ەوە» ("Member since"); priceUnits.from «دەستپێک لە {{price}}» → «لە {{price}} بەدواوە» ("From {{price}}").
- «بەدوای … دا»: search.searchFor → «بەدوای «{{query}}»دا بگەڕێ». Review = «پێداچوونەوە بە … دا» / «بە … دا دەچینەوە».
- After «لە», use the full verbal noun: «بەردەوام بە لە دەستکاری» → «… لە دەستکاریکردن».

### 7. «لای» for "on someone's side / with someone" (medium, 4 rows, no counter-example)
- home.serverErrorBody: «کێشەکە لە ئێمەیە، نەک لە تۆ» → «کێشەکە لای ئێمەیە، نەک لای تۆ» ("This is on us, not you").
- messageActions.deleteBody: «بۆ تۆ و {{name}} دەسڕێتەوە» → «لای تۆ و {{name}} دەسڕێتەوە» ("disappears for you and {{name}}"; «بۆ» reads as "for your benefit").
- messageActions.deleting: «بۆ هەمووان» → «لای هەمووان» ("for everyone").

### 8. Replace English calques with Soranî idiom (strong, ~12 rows)
- "all N" = «هەر N», not «هەموو N»: home.emptyMultipleTitle → «هەر {{displayCount}} ناوچەکە بێدەنگن»; search.allSavedSearches likewise.
- photoPicker.maxPhotos: «ئەوە زۆرترینە» → «گەیشتیتە سنوور» ("That's the max").
- chat.v2.prefill: «ئەمە هێشتا بەردەستە؟» → «ئەمە هێشتا ماوە؟» ("Is this still available?").
- "whether" = «… یان نا», not «کە» (sell.publicationPending).
- "save this and it will be here when…": «تا کاتێک شتێک دەرکەوت لێرە بێت» → «و هەر کاتێک شتێک دەرکەوت، لێرە دەیبینیت» (3 sibling keys).
- "Too many changes." is a fragment; make it a full sentence: «گۆڕانکاریی زۆر.» → «گۆڕانکاریی زۆرت کردووە.»
- No comma before «و» (sell.titleHint), but put «و» before the last list item (search.electronicsDescription).

### 9. Natural word order: verb last; condition and time first (medium, 6 rows)
- sell.descriptionHint: «تێیپەڕێنە ئەگەر وێنەکان هەموو شتێک دەڵێن» → «ئەگەر وێنەکان هەموو شتێک دەڵێن، تێیپەڕێنە» ("skip if the photos say it all").
- auth.tryAgainIn: «دووبارە هەوڵ بدە دوای {{time}}» → «دوای {{time}} دووبارە هەوڵ بدەرەوە» ("Try again in {{time}}").
- search.sortRecent: «سەرەتا نوێترین» → «نوێترینەکان سەرەتا» ("Newest first").
- Also:
  - «ڕێگە بە hemû بدە …» (settings.pushNotificationsSub)
  - «… پەیوەست بە» with the verb last (errors.offlineBody)
  - home.categoryEmpty puts «لە {{category}}» first so it does not read "near you in category"

### 10. Talk to the user: active voice and second person over a stiff impersonal passive (medium, 6 rows)
- auth.errors.rateLimited: «هەوڵی زۆر درا» → «زۆر هەوڵت دا» ("Too many attempts").
- settings.notSignedIn: «چوونەژوورەوە نەکراوە» → «نەچوویتە ژوورەوە» ("Not signed in").
- Confirmation questions are asked in the second person: profile.blockConfirmTitle «{{name}} بلۆک بکرێت؟» → «{{name}} بلۆک دەکەیت؟»; settings.deleteConfirmTitle «بسڕیتەوە؟» → «دەسڕیتەوە؟» (present indicative); account.markAvailableConfirmTitle → «وەک بەردەست نیشانی بکەیت؟».
- Do not mix an impersonal «نەتوانرا» with "you": «نەتوانرا بچیتە ژوورەوە» → «چوونەژوورەوە سەرنەکەوت».

### 11. Failure messages: a plain negative past when it is short; «نەتوانرا … بکرێت» otherwise (mixed: 6 toward plain, 2 toward نەتوانرا, 3 left as نەتوانرا)
Tie-breaker: meaning, not verb length.
- Use the plain negative past when it plainly reads as a failure. That is the case for opening, taking or removing a concrete thing (page, photo, app, block), or a precise "change" verb: «نەکرایەوە» for opened, «نەگیرا», «لانەبرا», «نەگۆڕدرا».
- With «نوێ کردنەوە», the plain «نوێ نەکرایەوە» reads as "wasn't renewed", a state rather than a failure. Either switch to a precise verb (followFailed → «نەگۆڕدرا»; statusFailed → «دۆخی … بگۆڕدرێت») or keep «نەتوانرا» (offerFailed).
- Keep «نەتوانرا» when the plain form sounds odd («نەهێنرا»).
- Toward plain:
  - settings.linkUnavailable: «نەتوانرا ئەم پەڕەیە بکرێتەوە» → «ئەم پەڕەیە نەکرایەوە» ("Couldn't open this page")
  - photoPicker.captureFailed: → «وێنەکە نەگیرا»
  - toasts.unblockFailed: «لابردنی بلۆک سەرکەوتوو نەبوو» → «بلۆکەکە لانەبرا»
  - Also emailAppUnavailable, photoPicker.openFailed, profile.followFailed
- Toward «نەتوانرا»:
  - chat.v2.offerFailed: «پێشنیارەکە نوێ نەکرایەوە» → «نەتوانرا پێشنیارەکە نوێ بکرێتەوە» (the plain form says only "wasn't updated")
  - listing.callFailed: «ژمارەکە نەهێنرا» → «نەتوانرا ژمارەکە وەربگیرێت»
- Left with «نەتوانرا» (only other fixes): favorites.loadTitle, account.statusFailed, errors.loadMoreFailed.
- For loading, use the passive of «بار کردن», not intransitive «بار بوون»: «ئەنجامەکان بار نەبوون» → «بار نەکران».

### 12. Progress and loading text is a passive present sentence (medium, 3 rows)
- home.slowConnection: «هێشتا بار دەبێت…» → «هێشتا بار دەکرێت…» ("Still loading…").
- settings.loadingNotifications: «بارکردنی ڕێکخستنەکانی ئاگادارکردنەوە» → «ڕێکخستنەکانی ئاگادارکردنەوە بار دەکرێن» (not a noun phrase).

### 13. Buttons: imperative or verbal noun — follow the sibling strings (weak/mixed, ~11 rows)
The data goes both ways, even inside one menu. The reasons always cite "match the neighbours". **Default (2026-12-10 calibration): a button that does something when tapped is an imperative** (like «وێنە زیاد بکە», «بەردەوام بە» above); keep a verbal noun only when its reviewed siblings in the same menu are verbal nouns, and for titles and help topics. Never leave a bare noun stem or a «‑بوون» state noun as a button.
- Toward imperative:
  - upgrade.action: «نوێکردنەوەی hemû» → «hemû نوێ بکەرەوە» ("Update hemû")
  - common.continue: «بەردەوامبوون» → «بەردەوام بە» ("Continue")
  - profile.addPhoto: «زیادکردنی وێنە» → «وێنە زیاد بکە» (matches «وێنە بگۆڕە»)
  - Also messageActions.settings «ڕێکخستنەکان بکەرەوە», profile.unblock «بلۆک لاببە»
- Toward verbal noun:
  - common.save: «پاشەکەوت» → «پاشەکەوتکردن» ("Save")
  - common.removeFromSaved: «لە پاشەکەوتکراوەکان لاببە» → «لابردن لە پاشەکەوتکراوەکان»
  - Also messageActions.reviewLatest, messageActions.discardChange «لابردنی گۆڕانکارییەکە», account.signIn «چوونەژوورەوە» (decided)
- Titles and help topics: «دەستکاریکردنی پرۆفایل», «بڵاوکردنەوەی ڕیکلام», «پەیوەندیکردن بە پشتگیرییەوە».

### 14. Labels and chips carry no copula; messages are full sentences (medium, 4 rows)
- inbox.unreadLabel: «نەخوێندراوە» → «نەخوێندراو» ("Unread" chip).
- listing.memberSince: the owner kept «ئەندام لە ساڵی {{year}}ەوە», not the proposed «ئەندامە». A label does not need «‑ە».
- The exception is options inside a question, which stay parallel: «نوێیە یان بەکارهاتووە؟».
- Messages keep the English final period (errors.loadMoreFailed).

### 15. Pronouns: clitics over free pronouns; drop a redundant «تۆ»; singular for one person (medium, ~9 rows)
- settings.blockedUsers.intro: «ئەو کەسانە بەڕێوە ببە کە تۆ بلۆکت کردوون» → «ئەو کەسانەی بلۆکت کردوون بەڕێوە ببە» ("Manage the people you've blocked").
- ios.NSLocationWhenInUseUsageDescription: «نزیکترین شار بۆ تۆ» → «نزیکترین شارت» ("your nearest city").
- home.categoryEmpty: «نزیکی تۆ» → «لە نزیکتەوە».
- One other person takes the singular clitic, not «ـیان/ئەوان»: chat.v2.atAsk «پەیامیان بۆ بنێرە» → «پەیامی بۆ بنێرە»; chat.v2.pickerSearch «ڕیکلامەکانی ئەوان» → «ڕیکلامەکانیدا».
- Add a missing clitic when the English has "to you": «ئاگادارکردنەوە بنێرێت» → «ئاگادارکردنەوەت بۆ بنێرێت».
- "the X app" = «ئەپی X» (chat.v2.locationOpenFailed «ئەپی نەخشە», «ئەپی ئیمەیڵەکەت»).
- Counter-case: keep a contrastive «تۆ» («نەک لای تۆ», «لای تۆ و {{name}}»).

### 16. Definiteness follows the English article; buttons and titles drop the indefinite (medium, ~7 rows)
- auth.errors.noConnection: «کۆد نەنێردرا» → «کۆدەکە نەنێردرا» ("The code couldn't be sent"); also auth.errors.verifyFailed.
- A singular specific item takes «ـەکە»: «لابردنی گۆڕانکارییەکە», «بلۆکەکە لانەبرا».
- Drop «ـێک/ـەیەک» where it adds nothing: sell.takePhoto «وێنەیەک بگرە» → «وێنە بگرە»; settings.helpPostListing «بڵاوکردنەوەی ڕیکلامێک» → «بڵاوکردنەوەی ڕیکلام».
- A thing both people can see on the screen is specific: the listing, the offer, the code just sent («ڕیکلامەکە», «پێشنیارەکە», «کۆدەکە»). Add «ـەکە» when the English says "the" or "this" about it (2026-12-10 calibration).
- Counter-case: settings.reportReviewed dropped «ـەکە» («ڕاپۆرت پێداچوونەوەی بۆ کرا»).
- An app name takes the singular: «لە نەخشەکاندا» → «لە نەخشەدا» ("in Maps").

### 17. Keep pairs and lists parallel (medium, 4 rows)
- sell.questions.propertyListingType: «بۆ کرێیە یان فرۆشتن؟» → «بۆ کرێیە یان بۆ فرۆشتن؟» ("Renting or selling?").
- profile.setupSubtitle: «کڕیار و فرۆشیاران» → «کڕیاران و فرۆشیاران» ("buyers and sellers").
- sell.questions.vehicleStatus: «… یان بەکارهاتوو؟» → «… یان بەکارهاتووە؟».

## C. Length

### 18. Shorten by cutting what adds nothing, never what carries meaning (strong, ~12 rows)
- settings.guestNote: the internal design reasoning ("rather than failing when tapped") is cut, giving «… پێویستیان بە هەژمارە، بۆیە لێرە نیشان نادرێن.»
- Don't repeat a root:
  - home.endBody: «شوێنی زیاتر زیاد بکە» → «شوێنی تر زیاد بکە»
  - profile.usernameReserved: «ناتوانرێت بەکاربهێنرێت» → «ڕێگەپێدراو نییە»
  - settings.pushPermissionRequiredSub: «ڕێگەیان پێ بدە»
- Use the verb form instead of noun + «کردن»: profile.reportReceipt «پێداچوونەوە بەم پرۆفایلەدا دەکەین» → «بەم پرۆفایلەدا دەچینەوە».
- The limit: clarity beats length. The reviewer adds words to remove an ambiguity (pattern 1) or to restore a lost meaning (pattern 19).

### 19. Restore what the English says and the old text dropped (medium, ~7 rows)
- account.guestTitle: «لە نزیک خۆت\nبکڕە و بفرۆشە» → «بکڕە و بفرۆشە\nلەگەڵ خەڵکی نزیک خۆت» ("Buy and sell / with people nearby").
- account.guestNotify: → «ئاگادار بکرێیتەوە کاتێک شتی نوێ دادەنێن» (restores "they").
- auth.gate.sell.title: «بۆ بڵاوکردنەوە» → «بۆ بڵاوکردنەوەی ڕیکلام» (gives the object).

## D. Spelling and format

### 20. Spelling (strong, ~20 rows)
- Split a compound verb in any finite form: «باربکرێن» → «بار بکرێن»; «فڕێبدە» → «فڕێ بدە»; «هەوڵبدەرەوە» → «هەوڵ بدەرەوە»; «ڕێگە پێبدە» → «ڕێگەی پێ بدە»; «بڵاوکرابێتەوە» → «بڵاو کرابێتەوە».
- Keep verbal nouns, participles and adjectives joined: پاشەکەوتکردن, دەستکاریکردن, پاشەکەوتکراوەکان, ڕێگەپێدراو, پاشگەزبوونەوە, خۆتۆمارکردن.
- «بەپێی» is one word: «بە پێی» → «بەپێی», and "filter by" is «بەپێی», not a bare «بە».
- After a noun ending in «ی», the ezafe is written «یی»: «دەستکاری ڕیکلام» → «دەستکاریی ڕیکلام». The owner adds no ezafe before «وەک»: «کۆدی پەیوەندی وەک …».
- Standard forms: بنزین → بەنزین; عیار → عەیار; چاوێلکە → چاویلکە; شال → شاڵ; نیشان (badge) → نیشانە; «تاقی بکەوە» → «تاقی بکەرەوە».

### 21. Mechanics: RTL, digits, brand, placeholders (strong, ~10 rows)
- «+» after a number is written out as «و زیاتر», because a bare «+» jumps sides in RTL: «١٢٨ گیگابایت+» → «١٢٨ گیگابایت و زیاتر»; «٧٥ ئینچ+» → «٧٥ ئینچ و زیاتر». The leading «+» of a calling code stays: «+٩٦٤».
- Use Soranî digits in Soranî text, including in examples: «+964» → «+٩٦٤» (auth.countrySearchHint).
- The brand is always lowercase «hemû», even when the English writes "Hemû": notifications.channelName, settings.deleteAppleBody, profile.usernameHint.
- Suffixes attach directly to a placeholder or a closing «»: «{{category}}دا», «{{year}}ەوە», ««{{query}}»دا». Placeholders, «», brand names (Google, Apple ID, Amplitude) and the real \n stay exactly.
- A compact unit has no space: «/ مانگ» → «/مانگ».
- Quote a UI label used inside a sentence: «بە نیشانەی «فرۆشراو»».

---

## E. Calibration rules (2026-12-10)

Added after comparing the agent's reviews with the native reviewer and a blind jury. They mark where the agent strayed most.

### 22. Prefer the common, precise word over a vague or bookish one
When two words fit, take the one people say for this exact thing and that names it precisely: a short exact verb or adjective over a roundabout phrase, the everyday name of an object over a generic or technical one. Check with `corpus.py --spoken` when unsure which is everyday.

### 23. Leave a correct long sentence alone
In a sentence of more than about eight words, change only the phrase that is wrong. Do not reorder its words, swap a correct verb for a synonym, or rephrase it in your own style: each such change was judged worse than the original more often than better. If nothing is wrong, keep it as is.

### 24. The brand is always «hemû» in Latin letters
Also in spoken lines and ad copy. «هەموو» means "all" and reads as "the All app"; never write the brand in Kurdish letters.

## Guardrails from the owner's 12 adjustments (what over-applying looks like)
- **Decided term beats a fresh Kurdish synonym.** chat.v2.acceptAmount: the reviewer proposed «ڕازیبوون بە»; the final is «پەسەند کردنی {{amount}}».
- **One spelling per word.** «ئێکسسوار» → «ئاکسسوار»; «ئاپارتمان» → «ئەپارتمان».
- **Same English, same Soranî.**
  - search.categoryLabels.electronics = «ئامێری ئەلیکترۆنی و ماڵەوە», like categories.electronics
  - listing.offline = home.offlineAction «ئینتەرنێتت نییە.»
  - listing.memberSince = profile.memberSince
- **Never drop a word that carries meaning while smoothing.** toasts.publishMaybeDone: «پێشتر» ("already") was put back. search.noResults.filtersBody: «هەر کاتێک» ("when"), not «هەر شتێک» ("whatever").
- **Check a new phrase really means the target.** «پاشگەز بکەیتەوە» means "dissuade", not "undo"; the final is «ئەم کارە پاشگەزبوونەوەی نییە.»
- **Avoid accidental doubling.** «پەیوەست بە بە ئینتەرنێتەوە» → «بە ئینتەرنێتەوە پەیوەست بە».
- **Keep real line breaks.** Never write a visible marker such as ⏎.
- **No ezafe before «وەک».** Also check imperatives: «تاقی بکەرەوە», not «تاقی بکەوە».
- **No copula on a label:** «ئەندام», not «ئەندامە».

## What the owner refused (8 rows) and why
| Key | Reviewer wanted | Kept | Reason |
|---|---|---|---|
| search.categoryDescriptions.vehicles | «پارچەی ئۆتۆمبێل» for «پارچەی یەدەگ» | «… ڤان و پارچەی یەدەگ» | Owner glossary; it would also repeat «ئۆتۆمبێل» |
| taxonomy.options.parts | «… و ئاکسسوار» | «پارچەی یەدەگ و کەلوپەل» | Owner glossary, do not change |
| taxonomy.options.part_engine | «گێربۆکس» | «مەکینە و گێڕ» | Glossary; the proposal also lacked «ڕ» |
| taxonomy.options.part_body | «چرا» | «بۆدی و لایت» | Glossary keeps the loan «لایت» |
| sell.questions.fashionSize | «سایزەکەی چەندە؟» | «قەبارەی چەندە؟» | Every size field uses «قەبارە»; one loan would clash on the same screen |
| chat.v2.offerStates.open | «چاوەڕوان» | «کراوە» | Clashes with the separate "waiting" state; «کراوە» is used for open offers elsewhere |
| chat.v2.messageActions.copy | «لەبەرگرتنەوە» | «کۆپی» | Used in five other keys, and not an Arabic loan |
| search.savedPage.withNew | rewrite to dodge the plural | «{{displayCount}} گەڕان ئەنجامی نوێیان هەیە» | The base key mirrors `_other`, and `_one` already handles 1; don't fix plurals in the base key alone |

Lessons:
1. The glossary and established app terms override the "most Kurdish" or "most precise" word, including non-Arabic loans like «لایت», «کۆپی», «یەدەگ».
2. Check the sibling keys (other states, `_one`/`_other`, same-screen fields) before changing a term.
3. The reviewer's UNSURE flag is not a reason to reject: 7 of 8 refusals were UNSURE, but 38 UNSURE proposals were kept. Reject only when a proposal collides with the glossary, an existing term, or the meaning.
