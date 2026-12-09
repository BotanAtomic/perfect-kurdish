# Request from hemu-09 (2026-12-09): 5 Soranî chat replies from the official Hemû account

These are one-to-one chat messages in the app, sent from the official Hemû account to real users who wrote to it. The owner asked for them to be answered and will review the wording before anything is sent.

Tone: friendly and short (1–3 sentences), like the templates already validated and sent on 2026-12-04 and 2026-12-09, in `~/.hemu-ultra/official-replies/replies.sql`. Reuse their vocabulary («ڕیکلام», «کرتە لە … بکە», «فرۆشتن», «گەڕان», «هەژمار»). Any UI label quoted in a reply must match the app's real label in hemu-mobile `locales/`.

1. **THANKS**: reply to "thanks / well done / your app is very good".
   Meaning: "Thank you! Glad you like it. If you have a question or an idea, write to us here."
2. **LANGUAGE**: reply to Kurdish users whose app is displayed in Arabic and who wrote "Kurdish / write in Kurdish / why don't you speak Kurdish".
   Meaning: "The app is available in Kurdish. To change the language: <exact path in the app>."
   Find the real path and labels in the mobile code. The user currently sees the ARABIC labels, so quote the Arabic labels of the buttons to tap inside a Soranî sentence. Say whether the path differs between iOS and Android.
3. **WHY FREE**: reply to "you do good work, but what is your benefit in this?".
   Meaning: "Thank you! hemû is free: publishing and contacting sellers cost nothing. For now our only goal is to build a good place for Kurdistan to buy and sell."
   Must stay true: no promise that it will always be free.
4. **NOT SELLING**: reply to "I listed several things and nothing sells".
   Meaning: "Thanks for publishing. The app is new and more buyers arrive every day. Clear photos, a precise title and a fair price help a lot; your listings stay visible."
5. **BAD USER**: reply to someone reporting that a buyer insulted them.
   Meaning: "Sorry about that. Open that person's profile or the conversation and tap <real label for Report / Block>; we review reports and remove people who behave badly."
   Use the real labels and say whether both Report and Block exist in chat.

For each: Soranî text, Latin transliteration, French gloss, and the reason for notable word choices.

Write the answers to `~/.hemu-ultra/kurdish-base/requests/2026-12-09-official-replies.answer.md` and show them to the owner in your chat. hemu-09 will read the file and send the messages once the owner has approved the wording.
