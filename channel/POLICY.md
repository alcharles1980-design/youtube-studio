# Platform and content policy (read before every video)

Researched 9-10 Dec 2026; re-check YouTube's own pages before relying on any line for a new decision.

## YouTube monetisation
- AI content is allowed and can earn. What gets removed is **template-made, mass-produced or repetitive content**
  ("inauthentic content", renamed from "repetitious content" on 15 Jul 2025). The test: would a reviewer see real
  value, or spam?
- The penalty is channel-wide: enough bad videos remove monetisation from the whole channel.
- YouTube ran a large enforcement wave against AI-generated channels in Jan 2026, including synthetic kids' content.
- So: original analysis, a real story arc, a consistent style, a sensible upload rate. Never mass-produce near-identical videos.

## Disclosure
- Tick YouTube's "altered or synthetic content" box when a video shows realistic AI footage (people, places, events
  that look real). Cartoon or chart animation does not need it.
- Instagram labels realistic AI content too.

## Made for kids
- Avoid unless deliberately chosen: kids' videos get non-personalised ads only (median RPM about $0.33 per 1,000
  views in one 2025-26 study) and lose comments, end screens and memberships.

## Money topics
- Educational only. Never "buy this" or "sell that", no promised returns, no income claims.
- Every finance video ends with: "Educational only. Not investment advice."
- Numbers on screen are sourced or labelled "example".
- Albert is outside the US: check local financial-promotion rules before launching a finance channel.

## Copyright
- Music only from licensed libraries or generated tracks we own. Never a commercial recording.
- No song lyrics, no copyrighted characters, no other channels' footage.
- Real people's photos only if we have the rights.

## Uploads through the API
- Videos uploaded through the YouTube Data API by an unverified Google Cloud project stay private until the
  project passes YouTube's API compliance audit. Default quota: 100 uploads a day.
  **(No longer true since 2 Nov 2026: see "Update of 13 Dec 2026, second read", point A, at the end of this page.)**

---

## Re-check of 13 Dec 2026 (system review): what changed in 2026, and what we do about each
Read from YouTube's own pages on 13 Dec 2026 (sources at the end). Everything above still stands; this section adds to
it. The next re-check is due every 60 days (`ops/engine.json`, `python3 scripts/engine.py check`).

### 1. The bar for earning doubles on 1 Feb 2027
- From 1 Feb 2027 a new channel needs **1,000 subscribers and 8,000 public watch hours in the last 365 days** (or 20
  million Shorts views in 90 days) to share ad income. Until then it is 4,000 hours (or 10 million). Channels already in
  the programme are not affected. Shorts income will also need 10 million Shorts views in 90 days.
- The lower tier (fan funding, no ads) is unchanged: 500 subscribers, 3 public uploads in 90 days, 3,000 watch hours.
- Reported by vidIQ's summary of the new terms, not yet read on YouTube's own page: once in the programme a channel must
  stay active (about 1,000 watch hours in 365 days or 1 million Shorts views in 90 days, with 90 days to recover).
  Confirm on YouTube's page when we apply.
- What we do: plan on 8,000 hours (`channel/GROWTH.md` has the arithmetic) and track it with `scripts/scoreboard.py`.

### 2. What cannot earn, as YouTube clarified it on 16 Jul 2026
YouTube named three kinds of "inauthentic content". It is a clarification of rules it already enforced, not a new
rule, and it is judged across the whole channel: a channel with too much of any of them loses monetisation.
1. **Generic or repetitive content:** videos with little variation, templated storylines, slideshows with minimal
   narrative, and AI-made content from generic templates with none of the creator's own insight. A series with a
   recurring character is allowed when each video has its own storyline, focus or concept.
2. **Unsatisfying or off-putting content:** emotionally manipulative formulas, formats copied so that videos feel
   interchangeable, shock for views, deceptive imagery (YouTube's example: a fake celebrity death).
3. **AI personas on sensitive topics:** channels that use an AI-generated persona to deliver information on health,
   legal issues, **finances** or politics, including anything that "presents itself as a human expert providing
   advice". YouTube's examples include AI podcast hosts giving investment tips. AI personas are allowed elsewhere, and
   using AI to help make a video is allowed when the video adds its own value.

The older **reused content** rule also stands: other people's material without significant commentary or change
cannot earn (the "YouTube monetisation" section above).

What we do (each is checked by `pipeline/qa/safety_check.py` and the fresh-agent compliance review, gate 11b):
- **We never advise** (the rule above). No tips, no guidance, no "what to do with your money".
- **The narrator speaks as the channel, never as a person or an expert.** No "I", no "in my experience", no job title.
  The Analyst is a silent cartoon mascot who reacts; he is never the speaker and never presented as an adviser.
- **Every video carries our own analysis and says so** ("our arithmetic", "in our view"), and `brief.md` records what it
  adds that the rival videos do not ("Original angle").
- **No two videos share a storyline.** The spine in STRUCTURE.md is a shape, not a script: each video has its own
  question, turns and ending (outline gate 1b). Titles vary too (`channel/GROWTH.md`, "Title mix").
- **A death or a disaster is reported, never staged:** sourced, dated, non-graphic, respectful.
- **Lessons are said as what the story shows, not as instructions to the viewer** ("the machine worked because Berkshire
  knew what its money cost", not "know what your money costs you"). Suggested 13 Dec 2026 after the pilot's compliance
  review; the safety check flags such lines so the reviewer and Albert can judge each one.
- **Titles, thumbnails and tags say only what the video is about:** a dollar figure next to a person's name must be that
  person's money, and a tag is never added for a death or a disaster the video only mentions.

### 3. AI labels (YouTube, 27 May 2026)
- Disclosure is required when altered or synthetic content looks **realistic**; drawn or clearly unrealistic content
  does not need it. **AI-generated music must be disclosed.** Labels for non-realistic AI content sit in the expanded
  description; realistic content gets a label under the player. YouTube may add a label itself. A label does not
  change recommendations or earnings; repeatedly failing to disclose realistic content can bring penalties.
- What we do: answer YouTube's upload question as asked, with the facts written in the video's UPLOAD.md ("Upload-day
  extras"). Every description says how the video is made: "Narrated with a synthetic voice and illustrated with AI tools". Realistic AI clips (Kie.ai, Wan) or AI music in a video mean **Yes** and `contains_synthetic_media: true`.

### 4. "Made for kids" can be set by YouTube
- Cartoon characters are one of the listed signs of a children's video, and YouTube's systems can override our setting.
  A video set to "made for kids" loses comments, end screens, personalised ads and A/B tests.
- What we do: set the whole channel to "not made for kids" (`channel/LAUNCH.md`); look at each video's audience line
  again after upload and appeal a wrong one; nothing child-directed in titles, thumbnails or pictures. Titles with
  "Like You're 5" over cartoon pictures are flagged by the safety check for this reason.

### 5. Facts the process relies on
- End screens fill the last 5-20 seconds of a video. Mid-roll ads need a video of 8 minutes or more.
- A phone-verified channel can upload videos over 15 minutes and use custom thumbnails. "Advanced features" (channel
  history, or ID or video verification) are needed for A/B tests, pinned comments and more.
- Ads: since Jan 2026 non-graphic videos on controversial issues can earn in full; in Sept 2026 YouTube clarified how
  depictions of death in educational and documentary videos are treated. A factual mention is not a depiction.
- Uploads through the API from an unaudited project are still locked to private. **(No longer true since 2 Nov 2026: see point A of the second read below.)**
- Half of all channels and videos have an impressions click-through rate between 2% and 10% (YouTube Help).

### Sources (read 13 Dec 2026)
- Partner Programme: https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/ ; https://support.google.com/youtube/answer/72851
- What cannot earn: https://support.google.com/youtube/answer/1311392 ; https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/ ; https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/ ; https://www.searchenginejournal.com/youtube-explains-what-can-stop-a-channel-getting-paid
- Partner Programme, activity condition (second-hand): https://vidiq.com/blog/post/youtube-partner-program-changes-2027/
- AI labels: https://support.google.com/youtube/answer/14328491 ; https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/
- Made for kids: https://support.google.com/youtube/answer/9528076 ; https://support.google.com/youtube/answer/9527654
- Feature access: https://support.google.com/youtube/answer/9890437 ; https://support.google.com/youtube/answer/9891124
- End screens: https://support.google.com/youtube/answer/6388789 . Mid-rolls: https://support.google.com/youtube/answer/6175006
- Ad guideline updates: https://support.google.com/youtube/answer/9725604 . Click-through rate: https://support.google.com/youtube/answer/7628154
- API uploads: https://developers.google.com/youtube/v3/docs/videos/insert

## Update of 13 Dec 2026, second read (from the agents-and-tools research, `research/2026-12-13_agents-and-tools.md`)
Each point says whether we read the primary page ourselves or have it second-hand.

### A. Uploads through the API are no longer locked to private (read on Google's own page)
- Google's YouTube Data API revision history, entry of **2 Nov 2026**: videos uploaded with `videos.insert` from
  unverified API projects are no longer restricted to private viewing mode. Google says this reverses the policy it
  announced on 28 Jul 2020. With no privacy status set, an upload now defaults to public. The entry of 1 Jun 2026
  gives `videos.insert` its own quota.
- The two older lines above that say such uploads stay private are kept as history and marked. This is the current fact.
- What we do: **nothing changes in who uploads.** Uploading and publishing are Albert's alone (`channel/ENGINE.md`
  section 5; the publish guard). The lock we had counted on as a safety net is gone, so if an upload tool is ever
  built it must (1) be run only by Albert, (2) set the video to private itself on every call, and (3) fail if the
  privacy setting is missing. No such tool exists today.

### B. The enforcement wave of November 2026 (second-hand: creator reports and trade press, not a YouTube statement)
- Between about 16 and 24 Nov 2026 many faceless channels reported losing monetisation. One count of TeamYouTube's
  public replies in those days found "generic or repetitive content" as the reason most often, then "unsatisfying or
  off-putting". One network said 14 of its channels, all made with the same automated engine, were demonetised in a day.
- This fits the rule we already work to (the three kinds of inauthentic content, judged across the whole channel:
  "Re-check of 13 Dec 2026" above). It adds no new rule. It does show the rule being applied to channels whose
  videos look alike.
- What we do (already in the process; listed here so it is never traded away for speed): our own arithmetic in every
  video, said as ours and shown on screen; primary sources on screen with dates; a different story shape, opening and
  set of pictures for each video (`channel/CONTENT_GUIDE.md`; no background used more than twice); a person's
  judgement at five approvals. A production engine that made every video the same way would be the risk itself.

### C. A real person is never shown saying or advising something they did not (read on YouTube's disclosure page)
- YouTube's page on disclosing altered or synthetic content lists, among the things that must be disclosed, making a
  real person appear to say or do something they did not, and making it appear that someone gave advice they did not give. AI-made music is on the same list. Help with a script, outline,
  title or thumbnail, and clearly unrealistic animation, are not.
- What we do: drawn people never speak invented words. Words in quotation marks, spoken or on a card, are the
  source's exact words and sit in the claims ledger with their source (`pipeline/qa/contract_check.py`, QUOTES, on
  trial: it reads quotation marks around three words or more, inside one ledger row; shorter quotes, reported
  speech and what a drawing implies are the fact-checker's and the compliance review's to read). A paraphrase carries no quotation marks and says it is in our words. The narrator never speaks as the person.

### Sources for the second read
- API uploads: https://developers.google.com/youtube/v3/revision_history (entries of 2 Nov 2026 and 1 Jun 2026)
- Disclosure: https://support.google.com/youtube/answer/14328491
- Enforcement wave (second-hand): https://www.revid.ai/youtube-ai-monetization-policy ; https://monetizedchecker.com/blog/youtube-inauthentic-content-policy-2026

## Third read, 14 Dec 2026: trust after publishing, people, logos, data (from the gap audit, `research/2026-12-14_gap-audit.md`)
Nothing above is changed. These are the parts the page did not have. Points A to D apply from today; E is a default
until Albert decides.

### A. Corrections: what happens when a published video has an error
A video's file cannot be swapped after upload, so an error is corrected in the open, never silently.
| Kind | Example | What happens |
|---|---|---|
| Small | a date a year out, a rounded figure, a mislabel that changes nothing | a line at the top of the description ("Correction, <date>: at 4:12 we said X; it is Y. Source: ..."); logged |
| Material | a wrong number or name that changes what the viewer takes away | the description line **and** a pinned comment with the same words; logged; the lesson goes to PILOT_LESSONS the same day |
| Serious | a false statement about a living person; anything that reads as advice; a wrong quote | tell Albert the same hour; he decides between trimming it out in YouTube's editor, making it private, or removing it; logged |
Claude drafts every note; **Albert posts it** (posting is his alone). The log is `business/corrections.csv`. A
correction is never an edit that hides the mistake.

### B. Facts go stale between the script and upload day
A figure that a coming report will replace carries a `stale_after` date in the claims ledger. On upload day
`python3 pipeline/qa/contract_check.py content/<folder> --stage upload` fails for any row past its date until the
source is read again and the day of that reading is written in the row's `rechecked`. If it changed: Albert decides
between a line in the description and a new version.

### C. A complaint, a takedown notice or a legal letter
Stop work on that video. Do not reply, argue in the comments, edit or delete anything. Tell Albert the same day with
the message exactly as it came. Keep it in the video's `audits/`. The answer is his (and, if he chooses, a lawyer's).
A copyright claim: check it against what the video really uses (our own drawings, our own voice, no music, short
credited quotes); the reply is still his.

### D. Living people, and words that accuse
- Before any accusing word about a living person (fraud, scam, stole, lied, criminal and the rest of the list in
  `pipeline/qa/safety_check.py`), the source-researcher reads the court or regulator record itself, and the ledger row
  carries it. The script uses the record's own status word: **alleged, charged, convicted, pleaded guilty, settled
  without admitting, acquitted, overturned.** A later ruling is always said (rule R5).
- Opinion is said as ours and rests on stated facts. No insulting nicknames. No guessing at motives or health.
- **Likeness:** a real person is drawn in our ink style, clearly a drawing, never photo-real and never an AI picture
  that could pass for a photograph. A caricature may exaggerate a face; it never shows the person doing something
  they did not do as if it happened, and never humiliates (rule R6; the disclosure rule in the second read, point C).
- The compliance review (gate 11b) checks all of this; question 4 of its prompt.

### E. Company logos and trademarks (a default, until Albert decides)
Two pages disagreed: the compliance review said "no logos"; two blueprints drew logos on thumbnails and scenes. **Until
Albert decides otherwise the stricter one holds:** write the company's name in our own lettering, or draw its product
or building; do not reproduce its logo. Naming a company is always fine. (Many channels show logos when discussing a
company; whether we do is a judgement for Albert, and for a lawyer if he wants one.)
- Added 14 Dec 2026 (Albert, video 2): "the opening image should also feature the nvida logo too" / "Use the name in our
  lettering but also you can fetch it too". When Albert asks for a company's logo, use the official file (fetched from a
  named source, recorded in `content/<folder>/visuals/logos/SOURCES.md` with his words), shown unaltered and only to name the company; we
  never redraw a logo ourselves. Everywhere else the default above stands.

### F. Data we may show
`data/SOURCES.md` says, for every kind of fact, whether it may appear in a public, money-earning video and with what
credit. Licensed market data (the lab's share prices) is for checking only until Albert has cleared a source.
**14 Dec 2026, Albert's words:** on prices, "Can we use only figures a company's own filing states are cleared?"; on
research, "We can use results from our research lab, but we can also run our own research for the video and use that."
**Our reading and our conditions (on trial until he confirms them, `channel/QUALITY_STANDARD.md` section 5):** prices on
screen are only figures a company's own filing states, and no licensed price source is bought for now. Our own
research is shown as results only, never the raw licensed data; said in the past tense with the period and the number
of cases; never as a rule for the future or as something the viewer should do (`data/SOURCES.md`, "Our own research").
**Later on 14 Dec 2026**, asked to confirm or change these handling rules, Albert answered: "Confirmed we can use what I said plus our research lab for specific data and content". They stand.

## Rights register (added 14 Dec 2026, setup review; the sections above stay as written)
`channel/RIGHTS.md` is the asset-rights register: one row for each kind of asset (voice, picture models, fonts, music, logos, our name, drawn likenesses, quotes, public data, vendors' data, third-party skills), what the repo records, where the evidence is and what is missing, the look-ups of 14 Dec 2026 (`research/licences/2026-12-14_lookups.md`, what each page said on the day it was read) and one question for Albert per gap. It is not legal advice.
Dated corrections to the sections above (15 Dec 2026 ET): (1) four places still say "no logos" (the compliance prompt, two agent files, the safety check's message); section E above, an official wordmark on Albert's request recorded in that video's logos `SOURCES.md`, is the rule. (2) The upload sheet's line that the voice "copies no real person" is unproven; it rests on where the reference voice came from (`channel/RIGHTS.md`, "The voice statement"; ours, awaiting Albert). Boxes for platform rules are in `content/_template/status.md` sections 10 and 12.

## Dated line, 28 Dec 2026 (Albert, 23:23 ET): the on-screen label
P32 -> no label on the pictures, one line at the end (scene_plan)

What does not change: YouTube's altered-content question is answered **Yes** whenever realistic AI pictures are used, the description says it, and real people are only painted portraits with their credit. YouTube's own rule asks for the upload answer, not for a label on each picture (section 3 above).

## Re-read of 29 Dec 2026 (launch look-ups; every source in `research/2026-12-29_launch_lookups.md`)
- The upload question is now called "AI use" (Attributes). AI help with thumbnails, titles and infographics needs no disclosure.
- A person can ask YouTube to remove a realistic synthetic likeness of them (privacy complaint; answer 2801895).
- **Advanced features are needed for clickable links in the description, chapters, pinned comments, A/B tests, and to apply to earn.** Ask for them before the first upload; only the primary owner can verify.
- From 1 Feb 2027 an "active" channel means any one of: 1,000 watch hours in 365 days, 1 million Shorts views in 90 days, or 2 long videos or 5 Shorts every 90 days (answer 12843009; first-hand now, it replaces the second-hand line of 13 Dec).
- Earnings may be switched off after 6 months with no upload or post (answer 72851).
