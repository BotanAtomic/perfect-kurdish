<!-- snapshot of locales/TRANSLATION-NOTES.md, hemu-mobile origin/main 1ff44fc7; the file in hemu-mobile is the source -->
# Translation notes — native review list

JSON cannot carry comments, so this file tracks the review state of every non-English
string in `locales/<key>/common.json` and `locales/<key>/ios-permissions.json`.
Per docs/06-i18n.md §6.2, **kurmanci and sorani
sign-off is blocking for launch**; turkish/arabic/farsi are reviewed by the contracted
translators. Remove entries here as reviewers sign off on-device.

Voice reminder for reviewers: warm, plain, sentence case, short sentences
(DS readme "Content fundamentals"). "hemû" is never translated or transliterated.

## Kurdish glossary — validated terms

The words Soranî and Kurmancî copy uses for recurring marketplace terms. Owner rule:
Kurdish words, not Arabic loanwords; Soranî text uses Soranî digits («١٢٣»). "Owner"
rows are decided; "Benchmarked" rows follow what Kurdish marketplaces and media
use (Kurd Shopping, Harzaan, Rudaw, Kurdistan24, Toyota Iraq Soranî; see "Vehicle
parts" below) and still get the native review that section asks for.

| Term                    | Soranî                   | Kurmancî                     | Source or decision                                       | Date       |
| ----------------------- | ------------------------ | ---------------------------- | -------------------------------------------------------- | ---------- |
| listing                 | ڕیکلام                   | reklam                       | Owner; never the Arabic loanword the first drafts had    | 2026-11-16 |
| vehicles (category)     | ئۆتۆمبێل و ماتۆڕ         | wesayît                      | App wording (`categories.vehicles`)                      | 2026-11-28 |
| part                    | پارچە (never «کەرەستە»)  | parçe                        | Benchmarked (Kurd Shopping, Harzaan, Rudaw)              | 2026-11-28 |
| parts & accessories     | پارچەی یەدەگ و ئاکسسوار  | parçe û aksesûarên wesayîtan | Benchmarked; owner decision on the `parts` vehicle type  | 2026-11-28 |
| part type               | جۆری پارچە               | cureya parçeyê               | Benchmarked                                              | 2026-11-28 |
| engine                  | مەکینە                   | motor                        | Benchmarked (Kurd Shopping, Toyota Iraq Soranî)          | 2026-11-28 |
| gearbox                 | گێڕ                      | vîtes                        | App wording                                              | 2026-11-28 |
| body (vehicle)          | بۆدی                     | laş                          | Benchmarked (Harzaan, Kurd Shopping)                     | 2026-11-28 |
| lights                  | چرا                      | çira                         | Benchmarked                                              | 2026-11-28 |
| brakes                  | برێک                     | frên                         | Benchmarked                                              | 2026-11-28 |
| tyres & rims            | تایە و ویل               | lastîk û jant                | Benchmarked                                              | 2026-11-28 |
| accessories             | ئاکسسوار                 | aksesûar                     | Benchmarked                                              | 2026-11-28 |
| screen                  | شاشە                     | ekran                        | App wording                                              | 2026-11-28 |
| other (option)          | هی تر                    | yên din                      | App wording (`taxonomy.options.part_other`)              | 2026-11-28 |
| message (chat)          | پەیام (not «نامە»)       | —                            | App wording; «نامەی کورت» is SMS                         | 2026-11-29 |
| retry                   | دووبارە هەوڵ بدەرەوە     | —                            | App wording                                              | 2026-11-29 |
| sign in (button, label) | چوونەژوورەوە             | —                            | mazdek AI Ultra review; sentences keep «بچۆ ژوورەوە»     | 2026-11-29 |
| description             | ڕوونکردنەوە (not «وەسف») | —                            | mazdek AI Ultra review                                   | 2026-11-29 |
| accept (an offer)       | پەسەند کردن (not «قبوڵ») | —                            | mazdek AI Ultra review                                   | 2026-11-29 |
| material                | کەرەستە (not «مادە»)     | —                            | mazdek AI Ultra review; a vehicle part stays «پارچە»     | 2026-11-29 |
| options                 | بژاردە (not «هەڵبژاردە») | —                            | mazdek AI Ultra review; «هەڵبژاردن» means election       | 2026-11-29 |
| moderation review       | پێداچوونەوە              | —                            | mazdek AI Ultra review                                   | 2026-11-29 |
| karat                   | عەیار                    | —                            | mazdek AI Ultra review                                   | 2026-11-29 |
| apartment               | ئەپارتمان (not «شوقە»)   | —                            | mazdek AI Ultra review                                   | 2026-11-29 |
| plurals                 | no Arabic «ـات» plural   | —                            | mazdek AI Ultra review («ئاکسسوار», «ئامێری ئەلیکترۆنی») | 2026-11-29 |

Rule for catalogue strings: a new category, field or option label — whether a
server `labels` entry written in a backend migration or an app key in
`locales/<key>/common.json` — reuses the terms above. A term that is not here yet
is added to this table with its source before it is used. The app's own key wins
over the server's text (the app shows the server's `labels` only where it has no
key), so changing an existing wording means changing both the app key and the
server's `labels` in the same release.

## LEGAL-1 Settings copy — LB-12 sign-off pending in all six locales

Every key below is an implementer draft in **English, Sorani, Kurmanji,
Arabic, Farsi and Turkish**. All six values remain pending native review and
LB-12 sign-off; structural locale coverage does not approve this legal copy.

| Key                           | English source / review context                                                                                                                                                                                                                                                                                      |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `settings.helpCenter`         | "Help center" — retained label; the Settings row opens `https://hemu.krd/support` externally. The deletion no-method state uses the same label to open the in-app `/settings/help` page. Review both contexts.                                                                                                       |
| `settings.termsOfUse`         | "Terms of use" — retained label; opens `https://hemu.krd/terms` externally. Replaces navigation to the removed placeholder page.                                                                                                                                                                                     |
| `settings.privacyPolicy`      | "Privacy policy" — retained label; opens `https://hemu.krd/privacy` externally. Review in the four-row external-link context.                                                                                                                                                                                        |
| `settings.dataDeletion`       | "Data deletion" — opens `https://hemu.krd/data-deletion`; distinct from the account-deletion action.                                                                                                                                                                                                                 |
| `settings.linkUnavailable`    | "Couldn’t open this page. Try again." Browser-open failure.                                                                                                                                                                                                                                                          |
| `settings.deleteConfirmBody`  | Revised confirmation: account disabled/listings hidden immediately; erasure jobs begin after 30 days for remaining profile details, listing/chat content and media; report records without notes and some safety/audit records remain; anonymous offer terms are retained up to one year; deletion cannot be undone. |
| `settings.accountDeletedBody` | Revised success copy repeats the same timing and retained-record boundaries after sign-out, without claiming every database row or all data has already been deleted.                                                                                                                                                |

Turkish LEGAL-1 legal-link, browser-failure and deletion copy uses the
surrounding UI’s informal **sen** register; the revised values remain pending
LB-12 review in all six locales.

Removed the obsolete placeholder-page keys `settings.termsPolicies`,
`settings.termsOfUseBody`, `settings.privacyPolicyBody`,
`settings.communityGuidelines` and `settings.communityGuidelinesBody` in all six
locales. The retained `settings.termsOfUse` and `settings.privacyPolicy` labels
now belong to the external legal rows alongside Help center and Data deletion;
review those labels in that external-link context under LB-12.

The in-app Help page remains reachable from account deletion when no identity
confirmation method is available. Review `settings.helpCenter` in that recovery
CTA as well as the external Settings row. Its retained help-topic labels open an
email with the topic as the subject; `settings.helpFootnote` and
`settings.emailAppUnavailable` explain the copyable `hello@hemu.krd` fallback
when no email app can open.

The deletion wording follows the backend's migrations (hemu-supabase
`supabase/migrations/00000000000000_baseline.sql`: immediate disable/hide and
the `deleted_at + 30 days` tombstone in the account-deletion functions, and
the retention lifecycle's bounded erasure jobs, content
redaction, retained report rows, scrubbed audit/safety records, and anonymous
offer history expiring one year from resolution/creation). Scheduled work and
provider/media repair can finish later than the 30-day threshold; this copy
does not promise completion exactly on day 30 or removal of all records.

## APPLE-1 deletion fallback — LB-12 native review pending

- `settings.deleteAppleBody` — English source: "You used Sign in with Apple for this account. To stop Hemû using your Apple ID, follow Apple’s steps." Shown after deleting an account with an Apple identity; it does not say Hemû revoked the Apple token.
- `settings.deleteAppleLink` — English source: "Follow Apple’s steps". Opens Apple’s manual instructions at `https://support.apple.com/102571`; Back to welcome remains the primary action.

Both new keys in Sorani, Kurmanci, Arabic, Farsi and Turkish are implementer
drafts pending **LB-12 native review**. Keep Apple and Hemû recognizable, confirm
the Apple ID terminology and mixed-script reading order in RTL, and retain the
existing informal Turkish "sen" and Farsi "تو" register. Sorani and Kurmanci
sign-off remains blocking for launch.

## iOS permission prompts — drafts, pending LB-12 native review (I18N-1)

The English `ios-permissions.json` copies the existing app-config permission
strings exactly. All 25 non-English values below are implementation drafts,
pending **LB-12 native review**. They follow the existing UI's listing, photo,
profile, location and save vocabulary; Turkish keeps the informal "sen" register.
Sorani and Kurmanci sign-off remains blocking for launch.

The six files contain exactly the five usage-description keys. `app.config.ts`
wraps each file under `ios` in Expo's locales map so these strings affect iOS
only. Native locale codes are `en` (english), `ckb` (sorani), `ku` (kurmanci),
`ar` (arabic), `fa` (farsi) and `tr` (turkish).

Each cell registers the key in that locale's `ios-permissions.json`; every cell
is pending native review:

| Key                                   | sorani        | kurmanci      | arabic        | farsi         | turkish       |
| ------------------------------------- | ------------- | ------------- | ------------- | ------------- | ------------- |
| `NSLocationWhenInUseUsageDescription` | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 |
| `NSPhotoLibraryUsageDescription`      | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 |
| `NSCameraUsageDescription`            | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 |
| `NSPhotoLibraryAddUsageDescription`   | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 |
| `NSUserTrackingUsageDescription`      | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 | Pending LB-12 |

`NSUserTrackingUsageDescription` (owner decision, 2026-11-28) is the line under
Apple's App Tracking Transparency prompt, shown once on the first launch. English
source: "This helps us show hemû ads in other apps and websites to the right
people." It names no incentive and no other purpose. Sorani «ڕیکلام», Kurmanji
"reklam" and Arabic «إعلان» are also the app's word for a listing, so "show
hemû's ads to the right people" alone would read as showing the person's own
listings to buyers, a benefit the prompt does not give. The line therefore
says the ads are hemû's own, shown in other apps and websites, in every locale.
Sorani uses only Kurdish words («یارمەتی», «ئەپ», «ماڵپەڕ», «گونجاو»,
«پیشان»); Kurmanji uses "reklam", "alîkarî", "sepan", "malper" and "kesên
rast"; Arabic «التطبيقات والمواقع الأخرى»; Farsi «تبلیغات» (not «آگهی», which the
app uses for listings) and Turkish «reklam» in the informal register.

Review the location explanation (nearby listings and nearest city), selecting
photos for listings/profile, taking photos for listings/profile, and saving only
the chat photos the person chooses. Inspect Arabic and Sorani prompts on iOS,
including line wrapping and the Latin "hemû" brand inside RTL text.

These are native iOS system prompts. iOS chooses their language from the app's
system language setting and preferred languages, independently of Hemû's in-app
language picker. Changing only the in-app language does not change these prompts.

## Auth security check sheet — native review

- `auth.securityCheck` — English source: "Security check". Title of the in-app CAPTCHA sheet shown when verification needs interaction. Sorani, Kurmanci, Arabic, Farsi and Turkish values are pending native review; Sorani and Kurmanci sign-off remains blocking for launch.

## Chat photo confirmation tray — six-locale translator gate (Trello #96)

- `chat.v2.photoTrayTitle_*`, `sendPhotos_*`, `photoTrayCap`, `removeAllPhotos` and `addPhotos` describe selected, unsent chat photos. The tray holds up to ten photos and Send is explicit; there is no caption field. English is the source. Sorani visible count/send/cap wording follows `CHAT-PHOTOS.md` §8 from the 2026-10-27 Claude Design pull; the remove-all accessibility label and KMR/AR/TR/FA values are implementation drafts. All non-English values remain pending native review in `docs/product/chat-v2-copy-review.json`.
- The numeric `count` selects a CLDR plural form, while `displayCount` and `displayMax` use `formatAppNumber`, including Eastern Arabic digits in Sorani. Every locale includes all six plural categories to retain structural coverage and Arabic two/few/many selection. `chat.v2.addPhotos` restores the design’s Add photos label because the design snapshot’s `photoPicker.addPhotos` is absent from this checkout. Existing `sell.removePhoto`, camera labels and `common.done` are unchanged.

## Profile status failure — six-locale translator gate

- `account.statusFailed` ([PR #351](https://github.com/BotanAtomic/hemu-mobile/pull/351)) — English source: "Couldn’t update this listing. Try again." Context: **update listing status**, including mark sold and mark available, not renew a listing. Review this meaning on-device in english, sorani, kurmanci, arabic, farsi and turkish before signing off.
- Sorani currently uses "نەتوانرا ئەم ڕیکلامە نوێ بکرێتەوە"; Kurmanci uses "Ev reklam nehat nûkirin". Both read as renewal. Native reviewers must confirm generic status-change wording; in Sorani, use the listing noun ڕیکلام consistently with nearby strings. These drafts remain pending translator review.

## Inbox draft prefix — six-locale translator gate

- `inbox.draftPrefix` (QA 0.1.20 #13): the prefix of an inbox row whose conversation has an unsent draft, followed directly by the draft text (like `inbox.youPrefix`, it keeps its trailing space). English: "Draft: ". Drafts: sorani «ڕەشنووس: », kurmanci "Reşnivîs: ", arabic "مسودة: ", farsi "پیش‌نویس: ", turkish "Taslak: ". All five are the implementer's drafts, pending native review; sorani is blocking for launch with the rest of the sorani list.

## Generic loading label — six-locale translator gate

- `common.loading` (design-fixes PR A): the accessibility label of a skeleton that has no screen-specific label (location lookups, the sign-in options skeleton). English: "Loading…". Drafts: sorani «بار دەکرێت…» (the owner's draft), kurmanci "Tê barkirin…", arabic "جارٍ التحميل…", farsi "در حال بارگذاری…", turkish "Yükleniyor…". All five are pending native review; sorani is blocking for launch with the rest of the sorani list.

## Offer cancel copy — six-locale translator gate (design-fixes PR E, slice E-1)

HANDOFF §7 removes Decline and adds the sender's Cancel offer. Three new `chat.v2` keys, all pending native review; sorani is blocking for launch with the rest of the sorani list. `Flow · Messages` (the duo prototype) is English only and its Sorani locale file has no offer strings, so the sorani lines are the implementer's drafts, built from the app's own offer vocabulary (پێشنیار "offer", هەڵوەشێنراوە "cancelled" from `offerStates.cancelled`, the masdar form of `acceptAmount`).

| key                                                                                                 | english                       | sorani                              | kurmanci                       | arabic                  | turkish                        | farsi                           |
| --------------------------------------------------------------------------------------------------- | ----------------------------- | ----------------------------------- | ------------------------------ | ----------------------- | ------------------------------ | ------------------------------- |
| `chat.v2.cancelOffer` (the 40 pill)                                                                 | Cancel offer                  | هەڵوەشاندنەوەی پێشنیار              | Pêşniyarê betal bike           | إلغاء العرض             | Teklifi iptal et               | لغو پیشنهاد                     |
| `chat.v2.youCancelled` (the sender's status line)                                                   | You cancelled this offer      | تۆ ئەم پێشنیارەت هەڵوەشاندەوە       | Te ev pêşniyar betal kir       | لقد ألغيت هذا العرض     | Bu teklifi iptal ettin         | شما این پیشنهاد را لغو کردید    |
| `chat.v2.peerCancelled` (the other person's status line, `{{name}}` is the bidi-isolated peer name) | {{name}} cancelled this offer | {{name}} ئەم پێشنیارەی هەڵوەشاندەوە | {{name}} ev pêşniyar betal kir | ألغى {{name}} هذا العرض | {{name}} bu teklifi iptal etti | {{name}} این پیشنهاد را لغو کرد |

Retired with Decline: `chat.v2.offerStates.declined` (all six locales, and its copy-review ledger entries). `chat.v2.offerStates.countered` is retired too: a card a counter replaced is closed with no status line (GATE0 Q8b). Reviewers: confirm the sorani "هەڵوەشاندنەوە" (noun) reads right as a button label next to «قبوڵکردن» and «پێشنیاری تر», and that the peer line keeps the name readable when `{{name}}` is Latin inside RTL text.

## Sorani strings taken from the re-pulled design (design-fixes PR A, Gate 0 §5a) — native review

- `listing.reportSent` «سوپاس. پێداچوونەوە بەم ڕیکلامەدا دەکەین.» and `chat.v2.reportThanks` «سوپاس. پێداچوونەوەی پێدا دەکەین.»: the design's wording (Listing and Messages flows).
- `listing.loadErrorTitle` «ئەم ڕیکلامە بار نەبوو» ("Couldn't load this listing"): the app had the generic «بارنەکرا». The design has no ckb for this title; the sentence follows its «ئەنجامەکان بار نەبوون» ("Couldn't load results"). Draft, needs a native read.
- The "Try again" family (`settings.saveFailed`, `location.cityResolutionFailed`, `favorites.loadBody`, `favorites.updateFailed`, `home.noConnectionBody`) now ends «دووبارە هەوڵ بدەوە», as `errors.retry` and `errors.loadBody` already do.
- `search.savedPage.removed` now follows the design's toast (Flow · Search `removedT`), with no name: «گەڕانەکە سڕایەوە» (the design's own Sorani). See "Design copy fixes (finish PR-1)" below for the other four.

## Posting step position and Skip (design-fixes PR C, C2) — no new wording

- `sell.stepPosition` and `sell.firstStepPosition` are the former `sell.stepEyebrowLabel` / `sell.firstStepEyebrowLabel`, unchanged in every language. They are no longer drawn: the step line over each posting question is gone (HANDOFF §5), and the header now only reads this text out to a screen reader ("Vehicles, step 3 of 14"). Reviewers should check them as spoken text. The visible `sell.stepEyebrow` / `sell.firstStepEyebrow` are deleted.
- Optional posting steps (description, an optional price, phone) now show `common.skip` under the main button (ckb «تێپەڕاندن», which GATE0 §5c confirms). `sell.skipForNow` is deleted; since finish PR-1 the phone step's Skip reads `common.skip` with a number typed too (1a `aSkip`), and `sell.phoneSkip` is deleted.

## Edit-listing photo hint (design-fixes PR C, C3) — native review

- New key `sell.photosNoteEdit`: the line under the photos on the edit screen, 1b's "Tap a photo to make it the cover, move or remove it." The design draws English only. Sorani is ours, built from the words of `sell.photosNote` (کردنی بە سەرەکی, لابردن): «لەسەر وێنەیەک دابگرە بۆ کردنی بە سەرەکی، گواستنەوە یان لابردنی.» The other four are drafts that follow the English meaning; the edit screen has no empty-slot clause because 1b draws one "ADD" tile, not six slots, so the wizard's `sell.photosNote` stays as it was.
- New key `sell.photoKeepOne`: the line under "Photo 1" when the only photo a listing needs is tapped (1b `eSheetBody`): "A listing needs at least one photo. Add another one before removing this." The design draws English only. Sorani is ours, with the app's ڕیکلام and لابردن: «ڕیکلام لانیکەم یەک وێنەی پێویستە. پێش لابردنی ئەمە وێنەیەکی تر زیاد بکە.» The other four are drafts that follow the English meaning.
- The × on each photo reuses `sell.removePhoto` ("Remove photo"), unchanged; "Save changes" is `sell.saveChanges`, unchanged.

## In-app camera (design-fixes PR D, D1) — native review

- New `photoPicker.closeCamera` ("Close camera", the camera's ×, Flow · Posting 1a `aria-label`), `photoPicker.shotCount` ("{{displayCount}} of {{displayMax}}", the "3 of 6" counter) and `photoPicker.maxPhotos` ("That’s the max — {{displayCount}} photos", the notice once the listing holds six). Both counts are `formatAppNumber` output, so Sorani and Arabic show their own digits (T28). The design has these in English only (GATE0 §5d): Sorani is ours — «داخستنی کامێرا», «{{displayCount}} لە {{displayMax}}», «ئەوە زۆرترینە — {{displayCount}} وێنە». The other four are drafts that follow the English meaning (turkish keeps "3 / 6", the usual Turkish counter form).
- New `photoPicker.cameraOpening` ("Opening the camera…", read while the permission is checked) and `photoPicker.capturing` ("Taking the photo…", read on the shutter while a shot is taken). They replace the camera's reuse of `home.slowConnection` ("Still loading…"), which spoke of the feed. Sorani is ours: «کامێرا دەکرێتەوە…», «وێنەکە دەگیرێت…». The other four are drafts.
- The strip's × reuses `sell.removePhoto` ("Remove photo"), Retake and Use photo keep `photoPicker.retake` / `usePhoto`, and Done is `common.done`: no new wording there.

## Focus mode (design-fixes PR D, D2) — native review

- New `sell.focusModelHint` ("Exact model, if you know it", the hint under Model, Flow · Posting 1a `ph`) and `sell.focusOptional` ("Optional — leave it empty to skip.", the hint under every other typed detail, 1a's default). The design has them in English only (GATE0 §5d): Sorani is ours — «مۆدێلی ورد، ئەگەر دەیزانیت», «ئارەزوومەندانە — بەتاڵی بهێڵەرەوە بۆ تێپەڕاندن.». The other four follow the English meaning and reuse each locale's word for "Optional".
- New `sell.focusModels` ("{{name}} models", the list's heading, drawn in caps: "TOYOTA MODELS"). `{{name}}` is the make or brand as the make step shows it (canonical Latin spellings). Sorani «مۆدێلەکانی {{name}}».
- New `sell.focusUse` ("Use {{value}}") and `sell.focusQuoted` ("“{{value}}”"): the row that offers the typed text as the answer, "Use “cor”". The app draws `{{value}}` (the quoted text) in 700 and the rest in 500, so a translation may put the verb on either side of it; the quote marks are the language's own (Sorani, Arabic and Farsi «»). Sorani «{{value}} بەکاربهێنە».
- New `sell.focusExample` ("e.g. {{value}}", the empty field's example, "e.g. Land Cruiser"): the words of `sell.priceExample`, copied for the model field — no new wording.
- The bar's back is `common.back` and Done is `common.done`: no new wording there.

## Search S6 and S7 copy (design-fixes PR A, A7) — native review

- `search.noResults.scopeBody` now says "locations" where it said "cities" (the design's "Try more locations"). Sorani is the design's «شوێنی زیاتر زیاد بکە». The other four are drafts that follow the same change: kurmanci "Cihên zêdetir zêde bike", arabic "جرّب أماكن إضافية", farsi "مکان‌های بیشتری را امتحان کن", turkish "Daha fazla konum dene". Pending native review (sorani and kurmanci block launch).
- New `search.loadErrorTitle` ("Couldn’t load results", Search S7). Sorani is the design's «ئەنجامەکان بار نەبوون». Drafts: kurmanci "Encam bar nebûn", arabic "تعذّر تحميل النتائج", farsi "نتایج بارگذاری نشد", turkish "Sonuçlar yüklenemedi". Pending native review.
- Removed with their last caller: `search.slowTitle`, `search.slowBody` (the "Slow connection" note) and `search.memberCount` (the member rail heading).
- English sort labels are "Newest" / "Newest first" (the design); every other locale already read "newest".

## Server error copy — six-locale translator gate

- `apiErrors.*` (M-A): `photoTooLarge`, `photoRejected`, `uploadNotReady`, `forbidden`, `listingStatusConflict`, `rateLimitedFor` (`{{time}}` is an m:ss or h:mm:ss wait). English is the source; the kurmanci, sorani, arabic, farsi and turkish strings are drafts pending native review. In sorani, `listingStatusConflict` uses the listing noun ڕیکلام.

## Chat peer labels — six-locale translator gate

- `chat.v2.peerUnavailable` (name shown for a deleted or unavailable peer; the API sends `name: null`) and `chat.v2.peerMember` (name shown for an active member without a name or claimed username). English: "Unavailable account" / "Hemû member". The member label keeps the brand in Latin letters in every locale, per the design-system rule that "hemû" is never translated or transliterated (kurmanci "Endamê Hemû", sorani "ئەندامی Hemû", arabic and farsi "عضو Hemû", turkish "Hemû üyesi"); `common.officialAccount` does the same. Both labels appear as a name inside sentences ("You blocked {{name}}", "{{name}}’s listing"), so a native reviewer should read them in those frames. All five non-English values are drafts pending native review; sorani `peerUnavailable` ("هەژماری بەردەستنەبوو") is the one least certain.

## kurmanci (Kurmancî, Latin/Hawar) — TODO native review

Still English (no confident draft; falls back visually, not via i18next):

- `home.featured` — "Featured near you"
- `favorites.emptyBody`
- `inbox.emptyBody`
- `common.comingSoon`

Drafted, needs native review (all of them — owner drafts, Bakur + Duhok readings per §6.2):

- `tabs.home` — "Destpêk" (vs "Serûpel"/"Mal")
- `tabs.favorites` / `favorites.title` — "Bijarte" (vs "Hezkirî")
- `tabs.sell` — "Bifiroşe" (imperative; noun "Firotin" also plausible)
- `tabs.inbox` / `inbox.title` — "Peyam" (tab-length; "Qutiya peyaman" too long?)
- Home redesign batch (`home.peopleYouFollow` "Kesên tu dişopînî", `home.forYouIn` "Ji bo te li", `home.noCities*`, `home.chooseCities`, `home.slowConnection`, `home.feedErrorTitle`, `home.noConnectionBody`, `home.endTitle`/`endBody`) — drafted, needs native review
- `home.seeAll` — "Hemûyan bibîne" (nice hemû pun — keep if idiomatic)
- `favorites.emptyTitle` — "Hê tiştek nehatiye tomarkirin"
- `favorites.browse` — "Li reklaman bigere" ("reklam" loanword acceptable?)
- `inbox.emptyTitle` — "Hê peyam tune"
- `sell.title` — "Reklamekê biweşîne"
- `notifications.title` — "Agahdarî"
- `settings.title` — "Mîheng"
- `chat.title` — "Axaftin" (vs "Sohbet")
- `listing.title` — "Reklam"
- `onboarding.startBrowsing` — "Dest bi gerînê bike"
- `onboarding.haveAccount` — "Têkeve an qeyd bibe" (new “Log in or sign up” action — confirm register)
- `onboarding.headline` — "Her tişt, li nêzîkî te" (brand tagline — owner must approve)
- `search.saveFilters` — "Van fîltreyan tomar bike" ("fîltre" loanword acceptable?)
- `search.turnOffAlerts` — "Agahdariyan bigire" (vs "vemirîne" for "turn off")
- `settings.savedSearchesIntro` — "Zengil agahdariyên her lêgerînê digire an vedike." ("zengil" for the bell — confirm)
- settings redesign batch (currency picker: `convertEverythingTo`, new `noCurrencyPreferenceSub`/`displayCurrencyDescription`; notifications `saveFailed` + B4 denied-state strings (`pushOffTitle`/`pushOffBody`/`turnOnNotifications`/`pushInertNote`); delete flow: new `reauthBody`, `reauthOnlyProvider`, `keepMyAccount`; help topics + terms bodies + `guestNote`/`logOutTitle` rewrites) — drafted, quick confirm pass
- `settings.writeGateNote` — the Notifications caption shown while one preference write is in flight ("every toggle stays disabled until the server confirms"); drafted, needs native review (the word for a toggle switch especially)
- `settings.saving` — what VoiceOver reads for the Notifications write-in-flight ring ("Saving…"); the words of the already-reviewed `sell.saving`, copied into the settings namespace — no new wording
- posting wizard batch (step titles/notes, category and title hints, gate hint lines, photo notes, price note, currency label, discard dialog) — drafted, needs native review
- Electronics taxonomy v4 (`platform`/`ram`/`screenSize`, broadened subtype names, appliance/accessory copy, screen-size units, and updated search/posting descriptions) — drafted, needs native review; brand names intentionally remain canonical Latin spellings
- `location.choose` — retitled from "Choose location" to "Everywhere": it labels the empty state of the search location filter, which is a description of the results, not an invitation. Needs a native read on whether the phrasing works as a filter value.
- `settings.noSavedSearchesTitle/Body`, `settings.savedSearchEverything` ("Her tişt"), `settings.savedSearchAnyPrice` ("Her biha"), `settings.savedSearchPriceCap` ("heta {{price}}"), `settings.savedSearchAlerts` — new saved-searches redesign strings, quick confirm pass
- review-fixes batch (`auth.phoneIncomplete`, `auth.errors.googlePlayUnavailable`, `inbox.unreadCount` tab-bar accessibility count, camera interstitial `photoPicker.cameraPermissionRetry`, edit-listing discard dialog `sell.discardEdits*`, `sell.phoneLoadFailed`, shared offline state `errors.offlineTitle`/`offlineBody`) — drafted, needs native review

## sorani (سۆرانی, Arabic script) — TODO native review

Still English:

- `home.featured`
- Decided by the owner, 2026-11-16: in Kurmanci a listing is "reklam" everywhere (app, notifications, website), for the same reason as Sorani below.
- Decided by the owner, 2026-11-16: a listing is «ڕیکلام» everywhere in Sorani (app, notifications, website). Do not use the Arabic loanword that the drafts had, and prefer Kurdish words over Arabic loanwords in new Sorani copy.
- `inbox.emptyBody`
- `common.comingSoon`

Drafted, needs native review (Başûr conventions — Silêmanî/Hewlêr, per §6.2):

- `tabs.home` — "سەرەکی" (vs "سەرەتا")
- `sell.title` — "ڕیکلامێک بڵاو بکەرەوە" (loanword ڕیکلام and spelling — confirm)
- `listing.title` — "ڕیکلام" (same question)
- Home redesign batch (`home.peopleYouFollow`, `home.forYouIn`, `home.noCities*`, `home.chooseCities`, `home.slowConnection`, `home.feedErrorTitle`, `home.noConnectionBody`, `home.endTitle`/`endBody`) — taken from the design's Soranî strings; quick confirm pass
- `favorites.emptyTitle` — "هێشتا هیچ پاشەکەوت نەکراوە"
- `onboarding.startBrowsing` — "دەست بکە بە گەڕان"
- `onboarding.haveAccount` — "چوونەژوورەوە یان تۆمارکردن"
- `onboarding.headline` — "هەموو شتێک، لە نزیکەوە" (brand tagline — owner must approve)
- `search.saveFilters` — "ئەم فلتەرانە پاشەکەوت بکە" (loanword فلتەر — confirm)
- `search.turnOffAlerts` — "ئاگادارکردنەوەکان بکوژێنەوە" ("turn off" verb choice — confirm)
- `settings.savedSearchesIntro` — "زەنگەکە…" plus the other new saved-searches strings (`savedSearchEverything` "هەموو شتێک", `savedSearchAnyPrice` "هەر نرخێک", `savedSearchPriceCap` "هەتا {{price}}", `savedSearchAlerts`, empty-state pair) — quick confirm pass
- settings redesign batch (currency picker, notifications `saveFailed` + B4 denied-state strings (`pushOffTitle`/`pushOffBody`/`turnOnNotifications`/`pushInertNote`), delete-flow `reauthBody`/`reauthOnlyProvider`/`keepMyAccount`, help topics, terms bodies, `guestNote`, `logOutTitle`) — drafted, quick confirm pass
- `settings.writeGateNote` — the Notifications caption shown while one preference write is in flight ("every toggle stays disabled until the server confirms"); drafted, needs native review (the word for a toggle switch especially)
- `settings.saving` — what VoiceOver reads for the Notifications write-in-flight ring ("Saving…"); the words of the already-reviewed `sell.saving`, copied into the settings namespace — no new wording
- posting wizard batch (step titles/notes, category and title hints, gate hint lines, photo notes, price note, currency label, discard dialog) — drafted, needs native review
- Electronics taxonomy v4 (`platform`/`ram`/`screenSize`, broadened subtype names, appliance/accessory copy, screen-size units, and updated search/posting descriptions) — drafted, needs Başûr native review; brand names intentionally remain canonical Latin spellings
- `location.choose` — retitled from "Choose location" to "Everywhere": it labels the empty state of the search location filter, which is a description of the results, not an invitation. Needs a native read on whether the phrasing works as a filter value.
- everything else drafted above (tabs, titles) — quick confirm pass
- review-fixes batch (`auth.phoneIncomplete`, `auth.errors.googlePlayUnavailable`, `inbox.unreadCount` tab-bar accessibility count, camera interstitial `photoPicker.cameraPermissionRetry`, edit-listing discard dialog `sell.discardEdits*`, `sell.phoneLoadFailed`, shared offline state `errors.offlineTitle`/`offlineBody`) — drafted, needs Başûr native review

## arabic (العربية) — contracted-translator review

Complete draft (MSA, Iraqi-neutral). Flag for the reviewer:

- Home redesign batch (`home.peopleYouFollow` "أشخاص تتابعهم", `home.forYouIn` "لك في", `home.noCities*`, `home.chooseCities`, `home.slowConnection`, `home.feedErrorTitle`, `home.noConnectionBody`, `home.endTitle`/`endBody`) — new
- `home.featured` — "مميزة بالقرب منك"
- `sell.title` — "انشر إعلانًا" (hamza/tanwīn style consistency)
- `search.saveFilters` — "احفظ هذه الفلاتر" / `search.turnOffAlerts` — "أوقف التنبيهات" (new)
- saved-searches redesign strings (`settings.savedSearchesIntro`, empty-state pair, `savedSearchEverything` "كل شيء", `savedSearchAnyPrice` "أي سعر", `savedSearchPriceCap` "حتى {{price}}", `savedSearchAlerts`) — new
- settings redesign batch (currency picker, notifications `saveFailed` + B4 denied-state strings (`pushOffTitle`/`pushOffBody`/`turnOnNotifications`/`pushInertNote`), delete-flow `reauthBody`/`reauthOnlyProvider`/`keepMyAccount`, help topics, terms bodies, `guestNote`, `logOutTitle`) — new
- `settings.writeGateNote` — the Notifications caption shown while one preference write is in flight ("every toggle stays disabled until the server confirms") — new
- `settings.saving` — what VoiceOver reads for the Notifications write-in-flight ring ("Saving…"); the words of the already-reviewed `sell.saving`, copied into the settings namespace — no new wording
- posting wizard batch (step titles/notes, category and title hints, gate hint lines, photo notes, price note, currency label, discard dialog) — new
- Electronics taxonomy v4 fields, subtypes, platform/screen-size values, and search/posting descriptions — new draft; brand names intentionally remain canonical Latin spellings
- `location.choose` — retitled from "Choose location" to "Everywhere": it labels the empty state of the search location filter, which is a description of the results, not an invitation. Needs a native read on whether the phrasing works as a filter value.
- overall register: masculine singular imperative used throughout — confirm
- plural forms: every counted string (`favorites.savedCount`, `search.resultCount*`, `filters.showResults`, `profile.followList.listingCount`, `listing.seeAllListingsCount`, `auth.countryMatches`, `sell.detailsAdded`, `settings.savedSearchMoreFilters`, `inbox.unreadCount`) now ships all six CLDR forms. Conventions to confirm: `_zero` uses `لا …` without the numeral, `_two` is the bare dual (`نتيجتان`, `مدينتان`), `_few` the plural noun, `_many` the singular with tanwīn (`إعلانًا`), `_other` (100+) the plain singular
- review-fixes batch (`auth.phoneIncomplete`, `auth.errors.googlePlayUnavailable`, `inbox.unreadCount` tab-bar accessibility count, camera interstitial `photoPicker.cameraPermissionRetry`, edit-listing discard dialog `sell.discardEdits*`, `sell.phoneLoadFailed`, shared offline state `errors.offlineTitle`/`offlineBody`) — new

## farsi (فارسی) — contracted-translator review

Complete draft. Flag for the reviewer:

- informal "تو" register used throughout (`home.noCitiesBody`, `onboarding.headline`,
  empty-state bodies) — confirm vs formal "شما"
- `home.featured` — "ویژه در نزدیکی تو"
- `onboarding.startBrowsing` — "شروع به مرور" (Divar-style "دیدن آگهی‌ها" may read better)
- `tabs.favorites` — "علاقه‌مندی‌ها" (vs Divar's "نشان‌شده‌ها" for saved items)
- `search.saveFilters` — "ذخیره این فیلترها" / `search.turnOffAlerts` — "خاموش کردن هشدارها" (new)
- saved-searches redesign strings (`settings.savedSearchesIntro`, empty-state pair, `savedSearchEverything` "همه‌چیز", `savedSearchAnyPrice` "هر قیمتی", `savedSearchPriceCap` "تا {{price}}", `savedSearchAlerts`) — new
- settings redesign batch (currency picker, notifications `saveFailed` + B4 denied-state strings (`pushOffTitle`/`pushOffBody`/`turnOnNotifications`/`pushInertNote`), delete-flow `reauthBody`/`reauthOnlyProvider`/`keepMyAccount`, help topics, terms bodies, `guestNote`, `logOutTitle`) — new
- `settings.writeGateNote` — the Notifications caption shown while one preference write is in flight ("every toggle stays disabled until the server confirms") — new
- `settings.saving` — what VoiceOver reads for the Notifications write-in-flight ring ("Saving…"); the words of the already-reviewed `sell.saving`, copied into the settings namespace — no new wording
- posting wizard batch (step titles/notes, category and title hints, gate hint lines, photo notes, price note, currency label, discard dialog) — new
- Electronics taxonomy v4 fields, subtypes, platform/screen-size values, and search/posting descriptions — new draft; brand names intentionally remain canonical Latin spellings
- `location.choose` — retitled from "Choose location" to "Everywhere": it labels the empty state of the search location filter, which is a description of the results, not an invitation. Needs a native read on whether the phrasing works as a filter value.

- review-fixes batch (`auth.phoneIncomplete`, `auth.errors.googlePlayUnavailable`, `inbox.unreadCount` tab-bar accessibility count, camera interstitial `photoPicker.cameraPermissionRetry`, edit-listing discard dialog `sell.discardEdits*`, `sell.phoneLoadFailed`, shared offline state `errors.offlineTitle`/`offlineBody`) — new

## turkish (Türkçe) — contracted-translator review

Complete draft. Flag for the reviewer:

- informal "sen" register throughout (matches sahibinden/letgo tone) — confirm
- `home.featured` — "Yakınında öne çıkanlar"
- `onboarding.headline` — "Her şey, yanı başında" (brand tagline — owner must approve)
- `search.saveFilters` — "Bu filtreleri kaydet" / `search.turnOffAlerts` — "Bildirimleri kapat" (new)
- saved-searches redesign strings (`settings.savedSearchesIntro` "Zil, her aramanın…", empty-state pair, `savedSearchEverything` "Her şey", `savedSearchAnyPrice` "Her fiyat", `savedSearchPriceCap` "en fazla {{price}}", `savedSearchAlerts`) — new
- settings redesign batch (currency picker, notifications `saveFailed` + B4 denied-state strings (`pushOffTitle`/`pushOffBody`/`turnOnNotifications`/`pushInertNote`), delete-flow `reauthBody`/`reauthOnlyProvider`/`keepMyAccount`, help topics, terms bodies, `guestNote`, `logOutTitle`) — new
- `settings.writeGateNote` — the Notifications caption shown while one preference write is in flight ("every toggle stays disabled until the server confirms") — new
- `settings.saving` — what VoiceOver reads for the Notifications write-in-flight ring ("Saving…"); the words of the already-reviewed `sell.saving`, copied into the settings namespace — no new wording
- posting wizard batch (step titles/notes, category and title hints, gate hint lines, photo notes, price note, currency label, discard dialog) — new
- Electronics taxonomy v4 fields, subtypes, platform/screen-size values, and search/posting descriptions — new draft; brand names intentionally remain canonical Latin spellings
- `location.choose` — retitled from "Choose location" to "Everywhere": it labels the empty state of the search location filter, which is a description of the results, not an invitation. Needs a native read on whether the phrasing works as a filter value.
- review-fixes batch (`auth.phoneIncomplete`, `auth.errors.googlePlayUnavailable`, `inbox.unreadCount` tab-bar accessibility count, camera interstitial `photoPicker.cameraPermissionRetry`, edit-listing discard dialog `sell.discardEdits*`, `sell.phoneLoadFailed`, shared offline state `errors.offlineTitle`/`offlineBody`) — new

## Posting progress — draft native review

- `sell.photosReady` in kurmanci, sorani, turkish, arabic and farsi: completed photos out of the total, including reused confirmed photos. Preserve both `{{completed}}` and `{{total}}`; counts remain Latin digits with bidi isolation.

## Home and Search follow-ups — draft native review

- `categories.short.electronics` / `fashion` (and kurmanci `property`) shortened so the Home pills stay near the English width: tr "Elektronik" / "Moda", ar "إلكترونيات" / "أزياء", fa "الکترونیک" / "مد", kmr "Elektronîk" / "Moda" / "Xanî". Sorani keeps the README §3 rule (the existing `categories.*` words).
- `filters.makesSelected` — the Make page's "{{displayCount}} selected" at the header's end, in all six languages (ar and the plural forms are a single string for now).
- `home.clearCategoryHint` — the accessibility hint on the Home category pill that is on ("Tap again to show everything"), in all six languages.

## Design copy fixes (finish PR-1) — native review

- The posting wizard's main button reads `common.continue` on every step (Flow · Posting 1a `aNextLabel` "Continue"; ckb «بەردەوامبوون»). `sell.next` is deleted in all six languages; `common.continue` is already reviewed copy.
- `search.savedPage.removed` names no search: "Search removed". Sorani is the design's «گەڕانەکە سڕایەوە». Drafts: kurmanci "Lêgerîn hat rakirin", turkish "Arama kaldırıldı", arabic "تمت إزالة البحث", farsi "جست‌وجو حذف شد".
- `home.endBody` (Sorani only) now says «شوێنی زیاتر» ("more locations"), the design's string. The kurmanci, turkish, arabic and farsi lines still say "cities" ("bajarên din", "şehir", "مدنًا", "شهرهای"); the English source says "locations", so reviewers should align them.

## Edit listing rows (finish PR-1, Flow · Posting 1b) — native review

The edit screen became 1b's row cards. New keys, English from the design (English only); every other language is the implementer's draft, built from the app's own words (سەردێڕ, نرخ, شوێن, پۆل, ڕیکلام):

| key                                                                              | english                                                                                           | sorani                                                                                    | kurmanci                                                                                                                   | arabic                                                                     | turkish                                                                                             | farsi                                                                                          |
| -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `sell.editSections.priceTitle` (caps head)                                       | Price and title                                                                                   | نرخ و سەردێڕ                                                                              | Biha û sernav                                                                                                              | السعر والعنوان                                                             | Fiyat ve başlık                                                                                     | قیمت و عنوان                                                                                   |
| `sell.editSections.details` (caps head)                                          | Details                                                                                           | وردەکارییەکان                                                                             | Hûrgilî                                                                                                                    | التفاصيل                                                                   | Ayrıntılar                                                                                          | جزئیات                                                                                         |
| `sell.editSections.contact` (caps head)                                          | Location and contact                                                                              | شوێن و پەیوەندی                                                                           | Cih û têkilî                                                                                                               | الموقع والتواصل                                                            | Konum ve iletişim                                                                                   | موقعیت و تماس                                                                                  |
| `sell.phoneNotShared` (the phone row without a number)                           | Not shared                                                                                        | هاوبەش نەکراوە                                                                            | Nehatiye parvekirin                                                                                                        | غير مُشارك                                                                 | Paylaşılmıyor                                                                                       | به اشتراک گذاشته نشده                                                                          |
| `sell.categoryLockedNote` (under the Details card)                               | Category can’t change once a listing is live. To sell it in another category, post a new listing. | پۆلی ڕیکلامێک دوای بڵاوکردنەوە ناگۆڕدرێت. بۆ فرۆشتنی لە پۆلێکی تردا، ڕیکلامێکی نوێ دابنێ. | Kategoriya reklamekê piştî weşandinê nayê guhertin. Ji bo ku tu wê di kategoriyeke din de bifiroşî, reklameke nû biweşîne. | لا يمكن تغيير قسم الإعلان بعد نشره. لبيعه في قسم آخر، انشر إعلانًا جديدًا. | Yayındaki bir ilanın kategorisi değiştirilemez. Başka bir kategoride satmak için yeni bir ilan ver. | دسته‌بندی آگهی پس از انتشار تغییر نمی‌کند. برای فروش در دسته‌بندی دیگر، آگهی تازه‌ای منتشر کن. |
| `sell.fieldChanged` (spoken after a changed row's value; the dot is visual only) | Changed                                                                                           | گۆڕدراوە                                                                                  | Hate guhertin                                                                                                              | تم التغيير                                                                 | Değiştirildi                                                                                        | تغییر کرد                                                                                      |

Retired with the old one-page form (all six languages): `sell.descriptionPlaceholder`, `sell.photosOptional`, `sell.titlePlaceholder`, `sell.titleHints.*`, `sell.categoryLocked`, `sell.addOptionalDetails`, `sell.hideOptionalDetails`, `sell.detailsAdded*`, `sell.chooseLocation`, `sell.optionalLabel`, `sell.priceNote`, `sell.priceExample`. The Category row reuses `filters.category`.

## Analytics Settings — pending native review

- `analytics.title` and `analytics.description` label the locally persisted Settings switch for guests and members in all six locales. English is the source; Sorani, Kurmanji (`kurmanci`), Arabic, Farsi and Turkish remain pending native review before launch.
- Analytics is on by default with a Settings opt-out and no prompt (owner decision, 2026-11-11); the former prompt's copy has been removed.
- `analytics.description` rewritten in all six locales (owner decision, 2026-11-28): the same switch now also turns off Meta app events and the advertising ID sent with them. English source: "Share app usage with Amplitude, and app installs, opens and sign-ups with Meta to measure and improve our ads, with your ad ID when allowed." Sign-ups are named because the app also sends Meta its standard registration event; "when allowed" covers Apple's tracking prompt on iOS and the advertising-ID settings on Android. The old "No ad tracking" sentence is gone because it is no longer true. Sorani uses «ڕیکلام» for ads, «دامەزراندن» for install, «تۆمارکردن» for sign-up, «پێوان» for measure, «باشترکردن» for improve and «ناسنامەی ڕیکلامی ئامێرەکەت» for the ad ID (no Arabic loanwords); Kurmanji uses "reklam", "sazkirin", "tomarbûn" (not the Arabic loanword "qeyd"), "pîvan", "baştir kirin" and "nasnameya reklamê ya amûra te" (not the loanword "cîhaz"); Turkish uses "kayıt" and "reklam kimliği", Arabic "التسجيل" and «معرّف الإعلانات», Farsi "ثبت‌نام" and «شناسه تبلیغاتی»; Turkish and Farsi use the informal register. "Amplitude" and "Meta" stay in Latin script. All five translations are drafts pending native review (Sorani and Kurmanji blocking for launch).
- `analytics.description` extended in all six locales (owner decision, 2026-11-28: Automatic Advanced Matching stays ON in Meta Events Manager). English source: "Share app usage with Amplitude, and app installs, opens and sign-ups with Meta to measure and improve our ads, with contact details you type (hashed) and, when allowed, your ad ID." The Facebook SDK reads email and phone fields (and name fields when Meta serves that rule), hashes the values on the device and sends the hashes with Meta app events, so the line now says so; "when allowed" applies to the ad ID only, because on iOS the hashes are sent whatever the tracking answer. "(hashed)" is kept short on purpose; the privacy policy explains it. Sorani uses «زانیاریی پەیوەندیت کە دەینووسیت» for contact details you type and «بە کۆدکراوی» for hashed (no Arabic loanword; «کۆد» is the common technical word), and keeps «ڕیکلام» for ads; Kurmanji uses "agahiyên têkiliyê yên ku tu dinivîsî" and "bi kodkirî", and keeps "reklam"; Turkish "yazdığın iletişim bilgileri" and "hash'lenmiş", Arabic «بيانات التواصل التي تكتبها» and «بصيغة مُجزّأة», Farsi «اطلاعات تماسی که می‌نویسی» and «به‌صورت هش‌شده». Drafts pending native review (Sorani and Kurmanji blocking for launch).
- `analytics.description` restructured in all six locales (TikTok app events, 2026-11-30). English source: "Share app usage with Amplitude and TikTok, and app installs, opens and sign-ups with Meta, to measure and improve our ads. Meta also gets contact details you type (hashed). Meta and TikTok get your ad ID when allowed." TikTok receives Hemû's standard app events by name only (searches, listing views, saved listings, contacts, sign-in and sign-up; no content or contact details), so it sits beside Amplitude under "app usage"; hashed contact details and the install/open/sign-up wording stay with Meta, and the ad ID line names both. Sorani «ئامێرەکەت»-style wording is kept from the previous line; the new sentences use «وەردەگرێت / وەردەگرن» (receives) and «یش» (also), Kurmanji "distîne / distînin" and "jî", Turkish "alır", Arabic «وتحصل … على», Farsi «می‌گیرد / می‌گیرند». "TikTok" stays in Latin script. Drafts pending native review (Sorani and Kurmanji blocking for launch).
- `analytics.description` made generic in all six locales (owner decision, 2026-11-30, after an audit of how other apps word this switch: they name the purpose, and the privacy policy names the partners). English source: "Share your app activity and sign-up details with analytics partners to improve hemû." Amplitude, Meta and TikTok are named in the privacy policy. Sorani and Kurmanji come from mazdek AI Ultra (fresh chat each): Sorani «چالاکیی ئەپ» (app activity), «زانیاریی ناونووسین» (sign-up details, not the Arabic «تەسجیل»), «هاوکارانی شیکاری» (analytics partners, not «شەریک» or «تەحلیل»), «باشترکردن» (improve); Kurmanji "çalakî", "agahiyên tomarbûnê" (not "qeyd"), "hevkarên analîzê", "baştir bibe". Turkish, Arabic and Farsi are drafts pending native review; "hemû" stays in Latin script.

## Listing contact sheet — six-locale translator gate

Owner decision, 2026-11-25: the listing's phone action opens a contact sheet (the number, then Call, SMS, WhatsApp, Copy number, Cancel); an official Hemû listing's one button reads "Contact". Call reuses `listing.callSeller`, Cancel `common.cancel`, the loading header `common.loading`. `listing.copyNumberFailed` repeats the reviewed `chat.v2.messageActions.copyFailed` in every language. The rest are drafts pending native review (Sorani blocking for launch with the rest of the Sorani list):

| key                         | english                        | sorani                             | kurmanci                | arabic                   | turkish                 | farsi                           |
| --------------------------- | ------------------------------ | ---------------------------------- | ----------------------- | ------------------------ | ----------------------- | ------------------------------- |
| `listing.contact`           | Contact                        | پەیوەندی بکە                       | Têkilî daynin           | تواصل                    | İletişime geç           | ارتباط                          |
| `listing.contactSms`        | Send SMS                       | نامەی کورت بنێرە                   | SMS bişîne              | إرسال رسالة نصية         | SMS gönder              | پیامک بفرست                     |
| `listing.contactWhatsApp`   | WhatsApp                       | واتساپ                             | WhatsApp                | واتساب                   | WhatsApp                | واتساپ                          |
| `listing.copyNumber`        | Copy number                    | ژمارەکە کۆپی بکە                   | Jimarê kopî bike        | نسخ الرقم                | Numarayı kopyala        | کپی شماره                       |
| `listing.numberCopied`      | Number copied                  | ژمارەکە کۆپی کرا                   | Jimar hat kopîkirin     | تم نسخ الرقم             | Numara kopyalandı       | شماره کپی شد                    |
| `listing.contactOpenFailed` | Your phone couldn’t open that. | تەلەفۆنەکەت نەیتوانی ئەمە بکاتەوە. | Telefona te ev venekir. | تعذّر فتح ذلك على هاتفك. | Telefonun bunu açamadı. | گوشی‌ات نتوانست این را باز کند. |

Farsi `listing.contact` is «ارتباط», so the button differs from the sheet's Call row, which keeps `listing.callSeller` «تماس» (owner decision, 2026-11-25).

## Vehicle parts — six-locale translator gate

Owner decision, 2026-11-28: car parts are a vehicle type, "Parts & accessories" (`parts`), with its own required "Part type" question (`partType`). The keys name the pill in the filter sheet, the sell choice, the part-type filter section and the part type on a listing. English is the source; the five other languages are implementer drafts pending native review (Sorani and Kurmanji blocking for launch). Sorani follows what Kurdish marketplaces and media use (Kurd Shopping, Harzaan, Rudaw, Kurdistan24, Toyota Iraq Sorani): «پارچە» for part (never «کەرەستە»), «مەکینە», «بۆدی», «چرا», «برێک», «تایە و ویل», «ئاکسسوار», plus the app's own «گێڕ», «شاشە» and «هی تر». «هەڵپەساردن» (suspension) needs a native read most. Kurmanji follows the app's "wesayît", "vîtes", "ekran" and "aksesûar" with «Parçe», «Cureya parçeyê», «Frên», «süspansiyon», «Lastîk û jant»; the whole Kurmanji set still needs native review. Turkish and Farsi keep the informal register. App builds 1.0.9 and 1.0.10 show the server's English labels for these.

| key                                 | english                     | sorani                  | kurmanci                     | arabic                   | turkish                 | farsi                     |
| ----------------------------------- | --------------------------- | ----------------------- | ---------------------------- | ------------------------ | ----------------------- | ------------------------- |
| `taxonomy.options.parts`            | Parts & accessories         | پارچەی یەدەگ و ئاکسسوار | Parçe û aksesûarên wesayîtan | قطع غيار وإكسسوارات      | Yedek parça ve aksesuar | قطعات و لوازم جانبی خودرو |
| `taxonomy.options.part_engine`      | Engine & gearbox            | مەکینە و گێڕ            | Motor û vîtes                | المحرك وناقل الحركة      | Motor ve şanzıman       | موتور و گیربکس            |
| `taxonomy.options.part_body`        | Body & lights               | بۆدی و چرا              | Laş û çira                   | الهيكل والأضواء          | Kaporta ve farlar       | بدنه و چراغ‌ها            |
| `taxonomy.options.part_electrical`  | Electrical, audio & screens | کارەبا، دەنگ و شاشە     | Elektrîk, deng û ekran       | الكهرباء والصوت والشاشات | Elektrik, ses ve ekran  | برق، صوت و نمایشگر        |
| `taxonomy.options.part_brakes`      | Brakes & suspension         | برێک و هەڵپەساردن       | Frên û süspansiyon           | الفرامل والتعليق         | Fren ve süspansiyon     | ترمز و سیستم تعلیق        |
| `taxonomy.options.part_interior`    | Interior & seats            | ناوەوە و کورسی          | Hundir û kursî               | المقصورة والمقاعد        | İç döşeme ve koltuklar  | داخل خودرو و صندلی‌ها     |
| `taxonomy.options.part_wheels`      | Tyres & rims                | تایە و ویل              | Lastîk û jant                | الإطارات والجنوط         | Lastik ve jant          | لاستیک و رینگ             |
| `taxonomy.options.part_accessories` | Accessories                 | ئاکسسوار                | Aksesûar                     | إكسسوارات                | Aksesuar                | لوازم جانبی               |
| `taxonomy.options.part_other`       | Other                       | هی تر                   | Yên din                      | أخرى                     | Diğer                   | سایر                      |
| `taxonomy.fields.partType`          | Part type                   | جۆری پارچە              | Cureya parçeyê               | نوع القطعة               | Parça türü              | نوع قطعه                  |
| `sell.questions.vehiclePartType`    | What kind of part is it?    | چ جۆرە پارچەیەکە؟       | Cureya parçeyê çi ye?        | ما نوع القطعة؟           | Ne tür bir parça?       | چه نوع قطعه‌ای است؟       |

`search.categoryDescriptions.vehicles` (the Search screen's Vehicles row) now ends with parts, in each language's own list style: English "Cars, motorbikes, trucks, vans, parts"; Sorani «ئۆتۆمبێل، ماتۆڕسکیل، بارهەڵگر، ڤان و پارچەی یەدەگ»; Kurmanji "Otomobîl, motorsîklet, kamyon, van û parçe"; Arabic «سيارات ودراجات نارية وشاحنات وفانات وقطع غيار»; Turkish "Otomobil, motosiklet, kamyon, minibüs ve yedek parça"; Farsi «خودرو، موتورسیکلت، کامیون، ون و قطعات». Drafts like the rest of this section; Sorani and Kurmanji still need native review.

## Home without a city, and empty search results

Owner decision, 2026-12-02: a person who skipped the city step browses the whole region on Home under "All cities", with a dismissible prompt to choose a city; an empty search offers "Notify me" and "Nearby listings". Drafts like the rest of the file; Sorani and Kurmanji still need native review. Kurdish uses «ڕیکلام» (Sorani) and "reklam" (Kurmanji) for a listing.

| key                     | english                                   | sorani                                  | kurmanci                                         | arabic                              | turkish                                    | farsi                                        |
| ----------------------- | ----------------------------------------- | --------------------------------------- | ------------------------------------------------ | ----------------------------------- | ------------------------------------------ | -------------------------------------------- |
| `home.allCities`        | All cities                                | هەموو شارەکان                           | Hemû bajar                                       | كل المدن                            | Tüm şehirler                               | همه شهرها                                    |
| `home.chooseCityPrompt` | Choose your city to see listings near you | شارەکەت هەڵبژێرە بۆ بینینی ڕیکلامی نزیک | Bajarê xwe hilbijêre da ku reklamên nêzîk bibînî | اختر مدينتك لرؤية الإعلانات القريبة | Yakındaki ilanları görmek için şehrini seç | شهرت را انتخاب کن تا آگهی‌های نزدیک را ببینی |
| `search.notifyMe`       | Notify me                                 | ئاگادارم بکەرەوە                        | Min agahdar bike                                 | أعلمني                              | Bana haber ver                             | به من خبر بده                                |
| `search.nearbyListings` | Nearby listings                           | ڕیکلامی نزیک                            | Reklamên nêzîk                                   | إعلانات قريبة                       | Yakındaki ilanlar                          | آگهی‌های نزدیک                               |

## New listings notification toggle

Owner-suggested copy, 2026-12-02, for `settings.newListingsInMyCity`: the Settings > Notifications switch for the daily "N new listings in your city" push (`newListings`). «ڕیکلام» in Soranî and "reklam" in Kurmancî, as the glossary says. Native review pending for Sorani and Kurmanji (blocking for launch); Turkish, Arabic and Farsi are drafts for the contracted translators.

| key                            | english                 | sorani                 | kurmanci                  | arabic                  | turkish                 | farsi                   |
| ------------------------------ | ----------------------- | ---------------------- | ------------------------- | ----------------------- | ----------------------- | ----------------------- |
| `settings.newListingsInMyCity` | New listings in my city | ڕیکلامی نوێ لە شارەکەم | Reklamên nû li bajarê min | إعلانات جديدة في مدينتي | Şehrimdeki yeni ilanlar | آگهی‌های تازه در شهر من |

## Favorites and own-listing notification switches

Owner-suggested copy, 2026-12-03, for `settings.favoriteUpdates` and `settings.listingActivity`: the Settings > Notifications switches for price drops, sold and expiring alerts on favorites, and for saved, stale and stats notices on the person's own listings. The nouns reuse the app's established terms: favorites = «دڵخوازەکان» (Soranî), "bijarte" (Kurmancî), المفضلة, Favoriler, علاقه‌مندی‌ها; listing = «ڕیکلام», "reklam", إعلان, ilan, آگهی. Native review pending for Sorani and Kurmanji (blocking for launch); Turkish, Arabic and Farsi are drafts for the contracted translators.

| key                        | english                 | sorani                    | kurmanci               | arabic           | turkish                       | farsi                       |
| -------------------------- | ----------------------- | ------------------------- | ---------------------- | ---------------- | ----------------------------- | --------------------------- |
| `settings.favoriteUpdates` | Updates on my favorites | نوێکارییەکانی دڵخوازەکانم | Nûçeyên bijarteyên min | تحديثات مفضّلاتي | Favorilerimdeki güncellemeler | به‌روزرسانی علاقه‌مندی‌هایم |
| `settings.listingActivity` | Activity on my listings | چالاکیی ڕیکلامەکانم       | Çalakiya reklamên min  | نشاط إعلاناتي    | İlanlarımdaki hareketler      | فعالیت آگهی‌هایم            |

## Unfinished listing reminder

Owner decision, 2026-12-02: a local notification, once, 24 hours after the last edit of a sell draft that has a photo (`notifications.draftReminderTitle` and `notifications.draftReminderBody`). Owner-supplied copy. «ڕیکلام» in Soranî and "reklam" in Kurmancî, as the glossary says. Native review pending for Sorani and Kurmanji (blocking for launch); Turkish, Arabic and Farsi are drafts for the contracted translators. The text is chosen in the app language at the moment the reminder is scheduled.

| key                                | english                     | sorani                   | kurmanci                | arabic              | turkish                   | farsi                  |
| ---------------------------------- | --------------------------- | ------------------------ | ----------------------- | ------------------- | ------------------------- | ---------------------- |
| `notifications.draftReminderTitle` | Your listing isn’t finished | ڕیکلامەکەت تەواو نەبووە  | Reklama te temam nebûye | إعلانك لم يكتمل بعد | İlanın henüz tamamlanmadı | آگهی‌ات هنوز کامل نشده |
| `notifications.draftReminderBody`  | Come back and publish it.   | بگەڕێوە و بڵاوی بکەرەوە. | Vegere û biweşîne.      | ارجع وانشره.        | Geri dön ve yayınla.      | برگرد و منتشرش کن.     |

## Sign-in code channel hint

Owner decision, 2026-12-03: production shows the phone code arrives by Viber, then Telegram, then SMS, sometimes WhatsApp (the provider picks), so the code stage of the sign-in gate adds one helper line under "We sent a code to <number>" for phone codes only (`auth.codeChannelsPhone`). Soranî is native-reviewed (owner's reviewer, 2026-12-03). Kurmancî, Arabic, Turkish and Farsi are not yet reviewed. Product names stay as people know them: Viber, Telegram, WhatsApp, SMS in Latin script in Kurmancî and Turkish, transliterated in Soranî, Arabic and Farsi.

| key                      | english                                            | sorani                                                              | kurmanci                                                            | arabic                                                     | turkish                                                | farsi                                                  |
| ------------------------ | -------------------------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------ | ------------------------------------------------------ |
| `auth.codeChannelsPhone` | It may arrive by Viber, Telegram, WhatsApp or SMS. | کۆدەکە لە ڕێگەی ڤایبەر، تێلیگرام، واتسئاپ یان کورتەنامە بۆت نێردرا. | Kod bi rêya Viber, Telegram, WhatsApp an SMS'ê ji te re hat şandin. | أُرسل الرمز عبر فايبر أو تيليغرام أو واتساب أو رسالة نصية. | Kod Viber, Telegram, WhatsApp veya SMS ile gönderildi. | کد از طریق وایبر، تلگرام، واتس‌اپ یا پیامک فرستاده شد. |

Owner decision, 2026-12-03: the helper line names the exact channel once the provider reports it (`auth.codeChannel.*`, shown for `sent` or `delivered`; the generic line above stays until then and whenever the channel is unknown). Soranî Viber, Telegram, WhatsApp and SMS derive from the native-reviewed sentence of 2026-12-03 with the same structure (SMS and RCS both read «کورتەنامە»). The Soranî voice sentence and every Kurmancî, Arabic, Turkish and Farsi string are not native-reviewed.

| key                         | english                           | sorani                                  | kurmanci                                  | arabic                    | turkish                            | farsi                              |
| --------------------------- | --------------------------------- | --------------------------------------- | ----------------------------------------- | ------------------------- | ---------------------------------- | ---------------------------------- |
| `auth.codeChannel.viber`    | Sent to you on Viber.             | کۆدەکە لە ڕێگەی ڤایبەر بۆت نێردرا.      | Kod bi rêya Viber ji te re hat şandin.    | أُرسل الرمز عبر فايبر.    | Kod Viber ile gönderildi.          | کد از طریق وایبر فرستاده شد.       |
| `auth.codeChannel.telegram` | Sent to you on Telegram.          | کۆدەکە لە ڕێگەی تێلیگرام بۆت نێردرا.    | Kod bi rêya Telegram ji te re hat şandin. | أُرسل الرمز عبر تيليغرام. | Kod Telegram ile gönderildi.       | کد از طریق تلگرام فرستاده شد.      |
| `auth.codeChannel.whatsapp` | Sent to you on WhatsApp.          | کۆدەکە لە ڕێگەی واتسئاپ بۆت نێردرا.     | Kod bi rêya WhatsApp ji te re hat şandin. | أُرسل الرمز عبر واتساب.   | Kod WhatsApp ile gönderildi.       | کد از طریق واتس‌اپ فرستاده شد.     |
| `auth.codeChannel.sms`      | Sent to you by SMS.               | کۆدەکە لە ڕێگەی کورتەنامە بۆت نێردرا.   | Kod bi rêya SMS'ê ji te re hat şandin.    | أُرسل الرمز برسالة نصية.  | Kod SMS ile gönderildi.            | کد با پیامک فرستاده شد.            |
| `auth.codeChannel.rcs`      | Sent to you by message (RCS).     | کۆدەکە لە ڕێگەی کورتەنامە بۆت نێردرا.   | Kod bi rêya SMS'ê ji te re hat şandin.    | أُرسل الرمز برسالة نصية.  | Kod SMS ile gönderildi.            | کد با پیامک فرستاده شد.            |
| `auth.codeChannel.voice`    | We are calling you with the code. | بە پەیوەندیی تەلەفۆنی کۆدەکەت پێ دەگات. | Em ji bo kodê telefonî te dikin.          | سنتصل بك لإبلاغك بالرمز.  | Kodu bildirmek için sizi arıyoruz. | برای گفتن کد با شما تماس می‌گیریم. |

## Seller interest counts

Owner decision, 2026-12-04 (design string `account.viewsLabel`): an owner sees how many people looked at their listing (a pill on their own cards, and a quiet line on their listing page with the contact attempts). Plural forms with the count passed as `displayCount`, so Soranî and Arabic show their own digits. «بینین» (Soranî) and "dîtin" (Kurmancî) are the verbal nouns for seeing and stay the same for every count; Arabic carries its six plural categories. Not native-reviewed: Soranî (the owner's reviewer to confirm), Kurmancî, Arabic, Turkish and Farsi.

| key                     | english            | sorani           | kurmanci               | arabic          | turkish             | farsi            |
| ----------------------- | ------------------ | ---------------- | ---------------------- | --------------- | ------------------- | ---------------- |
| `account.viewsLabel`    | 128 views          | ١٢٨ بینین        | 128 dîtin              | 128 مشاهدة      | 128 görüntüleme     | ۱۲۸ بازدید       |
| `listing.ownerContacts` | 6 contact attempts | ٦ هەوڵی پەیوەندی | 6 hewldanên peywendiyê | 6 محاولات تواصل | 6 iletişim denemesi | ۶ تلاش برای تماس |

## Price units in the sell price step

Owner decision, 2026-12-07: a seller types the price in the unit they say it in (Dinar, Dollar, Waraqa = $100, Defter = $10,000) instead of choosing a currency, and the app stores a plain amount in dinars or dollars. Soranî is the owner's draft and still needs his review (digits are Soranî digits). Kurmancî, Arabic, Turkish and Farsi are the implementer's careful drafts and are not native-reviewed. «waraqa» and «defter» are the words sellers use for these amounts, so Latin-script languages keep them as they are. A listing is "reklam" in Kurmancî; none of these strings mention it.

| key                          | english                         | sorani                              | kurmanci                              | arabic                    | turkish                           | farsi                             |
| ---------------------------- | ------------------------------- | ----------------------------------- | ------------------------------------- | ------------------------- | --------------------------------- | --------------------------------- |
| `sell.priceUnits.dinar`      | Dinar                           | دینار                               | Dînar                                 | دينار                     | Dinar                             | دینار                             |
| `sell.priceUnits.dollar`     | Dollar                          | دۆلار                               | Dolar                                 | دولار                     | Dolar                             | دلار                              |
| `sell.priceUnits.waraqa`     | Waraqa                          | وەرەقە                              | Waraqa                                | ورقة                      | Waraqa                            | ورقه                              |
| `sell.priceUnits.defter`     | Defter                          | دەفتەر                              | Defter                                | دفتر                      | Defter                            | دفتر                              |
| `sell.priceUnitWords.waraqa` | waraqa                          | وەرەقە                              | waraqa                                | ورقة                      | waraqa                            | ورقه                              |
| `sell.priceUnitWords.defter` | defter                          | دەفتەر                              | defter                                | دفتر                      | defter                            | دفتر                              |
| `sell.priceUnitGroup`        | Price unit                      | یەکەی نرخ                           | Yekeya nirxê                          | وحدة السعر                | Fiyat birimi                      | واحد قیمت                         |
| `sell.priceHint.dinar`       | Iraqi dinars                    | دیناری عێراقی                       | Dînarên Iraqê                         | دينار عراقي               | Irak dinarı                       | دینار عراق                        |
| `sell.priceHint.dollar`      | US dollars                      | دۆلاری ئەمریکی                      | Dolarên Amerîkayê                     | دولار أمريكي              | ABD doları                        | دلار آمریکا                       |
| `sell.priceHint.waraqa`      | 1 waraqa = {{price}}            | ١ وەرەقە = {{price}}                | 1 waraqa = {{price}}                  | 1 ورقة = {{price}}        | 1 waraqa = {{price}}              | ۱ ورقه = {{price}}                |
| `sell.priceHint.defter`      | 1 defter = {{price}}            | ١ دەفتەر = {{price}}                | 1 defter = {{price}}                  | 1 دفتر = {{price}}        | 1 defter = {{price}}              | ۱ دفتر = {{price}}                |
| `sell.priceBuyersSee`        | Buyers see                      | کڕیار دەیبینێت                      | Kiriyar dibînin                       | يرى المشترون              | Alıcılar şunu görür               | خریداران می‌بینند                 |
| `sell.priceDinarStep`        | Dinar prices go in steps of 250 | نرخی دینار دەبێت بە کۆمەڵەی ٢٥٠ بێت | Nirxên dînarê bi 250 û 250 zêde dibin | أسعار الدينار تزيد كل 250 | Dinar fiyatları 250’şer artar     | قیمت دینار ۲۵۰ تا ۲۵۰ زیاد می‌شود |
| `sell.priceDidYouMean`       | Did you mean {{price}}?         | مەبەستت {{price}} بوو؟              | Mebesta te {{price}} bû?              | هل تقصد {{price}}؟        | Şunu mu demek istedin: {{price}}? | منظورت {{price}} بود؟             |
| `sell.priceFix`              | Fix                             | ڕاستی بکەوە                         | Rast bike                             | صحّح                      | Düzelt                            | اصلاح کن                          |

Removed with the Currency sheet in the sell flow: `sell.currency` and `sell.currencyPriceReset`. Reviewers: «وەرەقە» and «دەفتەر» are the owner's words; in Kurmancî confirm "Kiriyar dibînin" reads right before a price, and that "Mebesta te … bû?" is the natural question.
