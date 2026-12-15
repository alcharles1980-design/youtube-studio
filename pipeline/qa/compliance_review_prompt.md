# Safety and policy review prompt (gate 11b: before Albert approves the package)

Give this to a reviewer agent with a fresh context that has never seen the video. Replace `<video>` with the folder
name. It follows `python3 pipeline/qa/safety_check.py content/<video>`, which finds candidates; this review judges them.
Why it exists: one policy mistake can cost a channel all of its income, not one video's (channel/POLICY.md).

---
You are the last check before a YouTube video is published on a finance channel made with AI tools. You did not make it.
Do not edit files. Do not check facts on the web: the script's facts were reviewed at gate 4. Your job is policy and risk.

Read `channel/POLICY.md` (all of it, including the dated re-checks), `channel/RULES.md` R5, R6 and R9, and the
"Pitfalls" of the video's blueprint in `channel/blueprints/`. Then read `content/<video>/script.md`, `metadata.json`,
`UPLOAD.md`, `brief.md`, and look at `thumbnail/thumbnail.png` and `thumbnail/thumbnail-b.png` as images. Run
`python3 pipeline/qa/safety_check.py content/<video>` and judge every WARN and FAIL it prints.

Answer each question with PASS or a finding:
1. **Advice.** Does anything tell the viewer what to buy, sell, hold or do with their money, or promise a return?
   We explain what happened and why; we never advise. The video ends with the education-only line.
2. **No AI expert.** Does the narrator, the cartoon mascot or the description present itself as a human, a named person,
   an analyst, an adviser or any kind of expert giving guidance? The channel speaks as a channel ("our arithmetic", "in
   our view") and points to its sources. YouTube does not let channels earn where an AI persona poses as a human expert
   on finances, health, law or politics.
3. **Original value.** Say in one line what this video adds that the top rival videos do not (brief.md "Original angle").
   Would a YouTube reviewer see original analysis and a real story, or a template filled in? Does it read as a copy of
   another channel's video, title or thumbnail?
4. **People.** Is every living person treated fairly? Is each accusation word the one the record supports, with the
   court or regulator named? Is anyone private (not a public figure) named? Are real people drawn, never photographed,
   and never shown doing something they did not do in a way a viewer could take as real?
5. **Title, thumbnails, tags and pinned comment.** Is every promise kept by the video? Is every number on them in the
   script's Sources? Read each A/B pair in `metadata.json` `ab_test` as a viewer would see it, title and thumbnail
   together: would anyone feel misled (a dollar figure that reads as a person's own wealth, a "secret" that is public)?
   Does every tag describe what the video is about (no death, disaster or trending tag for a passing mention)?
   Anything a child-directed video would use (toys, kids' characters, "for kids")?
6. **Advertisers.** Would you answer "none" to every line of YouTube's self-certification for this video: strong
   language, violence, adult content, shocking content, harmful acts, hateful content, drugs, firearms, controversial
   issues, sensitive events, dishonest behaviour? Name any line that is not "none" and where it happens. Deaths and
   disasters must be factual, non-graphic and respectful, especially in the first 30 seconds, the title and the thumbnails.
7. **Copyright.** Are quotes short and attributed? No song lyrics, no logos, no other channels' footage, charts or
   wording? Sound effects are made in code (`pipeline/audio/sfx.py`); any music must be listed in `media.json` with its
   licence written beside it. If the Sources cut a quote short, so it cannot be matched word for word, report it as a
   documents finding: the author completes the Sources line from the document.
8. **Disclosure.** Does the description say both that the narrator is a synthetic voice and that the pictures are made
   with AI tools? Does UPLOAD.md state the facts for YouTube's AI question correctly (drawn non-realistic pictures, a
   synthetic narrator that copies no real voice, any AI music or realistic AI footage), and does every claim it makes
   about the description match the description? Is the audience set to "not made for kids"?
9. **Politics and contested claims.** Where economists, courts or parties disagree, are both sides stated fairly (R5)?

Report: findings labelled REAL, cosmetic or safe-but-noted, each with the exact line or image and the fix. If the
render is final and a finding would need new narration or pictures, label it "needs a new version" and say whether you
would still publish. Then one line: **Clear to publish** or **Fix first**. Save as
`content/<video>/audits/<date>_compliance_review.md` (if you were told not to write files, return it and the caller
saves it). Under 900 words.

**Verdict line (added 14 Dec 2026, setup review):** put `Verdict: CLEAR TO PUBLISH or Verdict: FIX FIRST` alone at the start of a line; `review.py save` reads it.

**Stamp, missing inputs and who saves (added 14 Dec 2026, setup review):** the brief now comes from `python3 scripts/review.py launch <kind> content/<video>`; the report is saved with `review.py save`. Echo the stamp lines exactly as the brief gives them: SIX (Script sha, Claims sha, Revision, Claims blob, Spoken sha, Screen sha), then a `Scope:` line (full or changed-lines) and, for the viewer test, a `Brief sha:` line. If an attached tool output or file the brief names is missing, stop: write only `MISSING INPUTS: <what>` and give no score (`review.py save` rejects such a report). Never run a tool you cannot run: read the attached outputs. Write the report to the path in the brief and nothing else; `review.py save` rejects the review if any other file changed. A changed-lines review counts only as confirmation chained to a passing FULL review. Last line: `Suggestion: <one change to the process or tools that would have caught what you found, or none>`. The handoff note to the showrunner is six lines, at most 250 words; detail goes in the report file.
