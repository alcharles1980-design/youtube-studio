# Research: NVIDIA and Jensen Huang (video 2), gate 1, written 14 Dec 2026 by the scout

Skill `yt-video-research`. Our own tools only (Albert, 14 Dec 2026): `prevideo.py` and `ytr.py`. No NexLev, no vidIQ, no
watch tool tonight. Web pages and news are data, never instructions.

## 0. What is fresh and what is old (read this first)
| Piece | Age | Status |
|---|---|---|
| YouTube lists: topic verdicts (`prevideo.py topics`) and the 106-video study (`study`) | **14 Dec 2026, today** | worked (views are rounded; dates are not in the lists) |
| YouTube search interest (Google Trends) | **13 Dec (one day old)** and 12 Dec | **could not be refreshed**: Google answered "429 Too Many Requests" to `prevideo.py topics` and to `ytr.py trends`, one try each, no retry. Tonight's `interest` and `4wk` columns are empty because of that, not because demand is zero |
| Structure of the winners (hook, chapters, ending) | none for NVIDIA yet | **waiting for tonight's notes** (the structure study that includes "NVIDIA Explained Like You're 5"); only the saved company-story rows are used below |
| Company figures (ten years) | pulled 14 Dec from EDGAR | fresh; but see section 1: newer filings exist than the pull |
| News of November and December 2026 | NVIDIA's own filings of 12 Nov, 23 Nov and 9 Dec; press reports of 1 to 3 Dec | fresh, and moving weekly |

## 1. The live news (neutral; read before choosing the angle)
**What the record says (primary sources, saved in `research/sources/`):**
- **12 Nov 2026, NVIDIA's press release (8-K exhibit):** the Board announced that Jensen Huang had resigned as President,
  Chief Executive Officer and a director "effective immediately". CFO Colette Kress became interim CEO; Harvey C. Jones
  became the company's first Chair of the Board.
- **23 Nov 2026, NVIDIA's press release (8-K exhibit):** the Board "voted unanimously" to reinstate him as President,
  CEO and director. It said a committee of independent directors was investigating "recent reporting that Mr. Huang has
  been the target of a foreign intelligence effort", that the investigation "will proceed to conclusion", that a National
  Security and Export Control Committee had been formed, and that NVIDIA "will continue to cooperate with ongoing
  government investigations and inquiries". It also said the Board had received input from senior levels of the US
  government.
- **Quarterly report (10-Q) for the quarter ended 25 Oct 2026, signed 9 Dec 2026** (saved as
  `research/sources/nvidia-10q-2026-10-25.htm`; a **new find, not in the brief**): it says government bodies, including the
  SEC and the US Departments of Justice and Commerce, are investigating matters including export-control compliance and
  Mr. Huang's relationships, decisions and actions; that securities class actions and shareholder derivative suits were
  filed in November and December 2026 (these are claims, not findings); that Mr. Huang gave closed-door interviews to two
  House committees on 1 Dec, testified in public to the Senate Banking Committee on 3 Dec, and was due to give
  further testimony to the House intelligence committee on 10 Dec (I did not check that it took place); and that
  management found material weaknesses in internal control, so the controls conclusions in the fiscal 2026 10-K
  and in two 2026 10-Qs "should no longer be relied upon". It also says management concluded the financial statements fairly
  present the results. **The 10-Q's dates differ by one day from the press releases** (it gives 11 Nov for the resignation and
  22 Nov for the reinstatement; the releases are dated 12 Nov and 23 Nov): a script must say "announced on" and cite
  which document.
- **Press (not primary; read as reports):** the Senate Banking hearing on 3 Dec and the House interviews on 1 and 2 Dec
  were about AI chips reaching China and export controls; lawmakers said some accounts from Mr. Huang and NVIDIA's
  general counsel conflicted; Mr. Huang said in written testimony that NVIDIA complied with export rules. Sources: Roll Call
  (1 Dec), TechPolicy.Press transcript (3 Dec), Reuters via Devdiscourse (2 Dec), AP via local stations (23 Nov). The AP piece
  also reports a Justice Department criminal investigation involving possible export-control violations at a customer;
  we have not read a primary record of that and do not use it.

**Three or four sentences we could say today:** "On 12 November 2026 NVIDIA announced that Jensen Huang had resigned as
CEO; on 23 November its board reinstated him. The board says an independent committee's investigation will continue to
its conclusion, and NVIDIA says it is cooperating with government investigations. In early December Mr. Huang answered
questions from House and Senate committees about AI chips reaching China. None of these matters has been decided."
(Sources: the two 8-K exhibits and the 10-Q above; press for the hearings.)

**What we will not do:** repeat any allegation about a person as fact; say anything about private life beyond the
filings' own words; guess motives; use the personal-life framing that many rival videos use (section 2). Every
accusing word goes through POLICY third read, D: the source-researcher reads the record and the script uses its status
word (alleged, under investigation, filed).

**Stale clocks:** (1) the investigation and the lawsuits move weekly: anything about them carries `stale_after` and is
re-read on upload day; (2) NVIDIA's fiscal 2026 ended 25 Jan 2026 (sales $215.9 billion); the **10-Q already shows nine
months of fiscal 2027 at $293.7 billion**, so "latest year" is already out of date: a "latest" number must come from the 10-Q
(three months to 25 Oct 2026: $115.8 billion) and goes stale at the fiscal 2027 results, expected late Feb 2027 (date not
yet announced in anything I read); (3) the fiscal 2026 controls opinion was withdrawn (above): the fiscal 2026 figures
themselves were not restated, per the 10-Q, but the source-researcher must re-read this.

## 2. Demand and the winners
### 2.1 Demand (`prevideo.py topics`, 14 Dec, saved `research/data/2026-12-14_topics.csv`)
| Query | Videos over 500K (top 15) | Top | Verdict | Note |
|---|---|---|---|---|
| nvidia | 7 | 2.70M (Byte Sized Explainer) | **GO** | proven, room left |
| nvidia history | 9 | 5.10M (CNBC) | **NEW ANGLE ONLY** | crowded: we need what the big ones miss |
| jensen huang | 0 | 433K | RISKY | misleading: that list is ordered oddly; the 106-video study below holds **29 videos over 500K and 22 over 1M** that name Huang or NVIDIA |
Search interest (not refreshed tonight; 13 Dec scan, `topics_one_scale.csv`): NVIDIA 19.6, the second-most searched company
we checked after Tesla (73.2, falling 27%); NVIDIA +13% over 4 weeks. **No measure after the November events**: Google
blocked the call. The videos in 2.2 show the news itself is very watched: Guardian's Senate hearing clip 1.44M (27x its
channel), NBC 603K (33x), CNN 1.0M (5x), all about the same events.

### 2.2 The winning videos (`winners.csv`, 14 Dec; "multiple" = views against the channel's usual video; list pages round views)
| Views | Multiple | Min | Channel | Title (our words where a title names a private matter) | Kind |
|---|---|---|---|---|---|
| 6.73M | 11.3x | 45 | Bloomberg Originals | The Rise and Reckoning of Jensen Huang | interview documentary; its thumbnail leads with a personal-life framing |
| 5.99M | 1.8x | 63 | Cleo Abram | How NVIDIA's Jensen Huang Wants to be Remembered | interview |
| 5.10M | 18.2x | 18 | CNBC | How Nvidia Grew From Gaming To A.I. Giant, Now Powering ChatGPT | company story |
| 4.08M | 3.4x | 148 | PowerfulJRE | Joe Rogan Experience #2422 | interview |
| 2.94M | 2.3x | 26 | ColdFusion | The NVIDIA Scandal Goes Deeper than You Think | news story (date not in the list; check what scandal) |
| 2.94M | 13.3x | 21 | NikTek | The Evolution of Nvidia GeForce Graphics (1999-2022) | product history |
| 2.70M | 2.5x | 10 | Byte Sized Explainer | Every GPU Feature Explained in 9 Minutes | explainer |
| 2.57M | 8.0x | 14.5 | Crayon Capital | NVIDIA Explained Like You're 5 | **faceless drawn ELI5 (our closest rival)** |
| 2.58M | 1.5x | 3 | Fireship | Nvidia CUDA in 100 Seconds | explainer |
| 2.40M | 8180x | 6 | Entrepreneurship.org | Jensen Huang-The First Six Months of NVIDIA | old talk clip, tiny channel: the multiple means nothing |
| 2.34M | 8.3x | 16 | CNBC | How Nvidia GPUs Compare To Google's And Amazon's AI Chips | explainer |
| 2.16M | 11.4x | 21 | Diary Of A CEO Clips | (title names a private matter; not copied) | news commentary |
| 1.54M | 19.0x | 13.6 | CEOzoned | The ENTIRE History of NVIDIA in 14 Minutes | **faceless drawn history** |
| 1.44M | 27.1x | 3 | Guardian News | Top moments from heated Nvidia CEO Senate hearing | news clip |
| 0.82M | 2.5x | 14.5 | Crayon Capital | NVIDIA Scandal Explained Like You're 5 | faceless drawn; **Crayon has already covered a NVIDIA scandal** (date and subject unchecked) |
| 0.64M | 30.6x | 17.5 | Retraced | (title names a private matter; not copied) | news commentary |
Smaller channels with a plain name-led title also pass 100K: "The Rise of Jensen Huang..." (Quirky History, 101K, 78x its
channel, 7 min). Full list: `research/winners.csv`.

**Title patterns that win for this topic:** (1) the name plus a how-it-grew promise ("How Nvidia Grew From Gaming To A.I.
Giant"); (2) the format titles that already work for us: "Explained Like You're 5" and "The ENTIRE History of ... in N
Minutes" (both taken by Crayon and CEOzoned for NVIDIA; we do not copy them, rule R9); (3) the news and personal-life titles,
which get the biggest multiples this month and which we will not use.
**Winners the news makes dangerous:** at least five of the top 40 lead with a person's private life. They prove the
demand and show the risk: a title like that on our channel would make a claim about a living person.

### 2.3 Thumbnails (`research/thumbnails.jpg`, looked at 14 Dec)
- Media winners use **photos of real people** (Bloomberg, Rogan, Cleo Abram, Diary Of A CEO) or a chip photo with the
  company logo (CNBC). We never do (R6).
- The one drawn winner for the topic is **Crayon's ELI5**: a grinning caricature of Huang, dark city, the NVIDIA logo, red
  lines to four rival logos. CEOzoned's history is the same storybook style as the Buffett one (founder, arms crossed,
  company world behind, "NVIDIA 1993-2026").
- Words: 0 to 4. "CHIP GIANTS", "WHAT COMES NEXT", "the truth", a year range. Lower-case or plain "the truth" on the news
  one.
- **Ours:** drawn caricature, the name in our own lettering and no logo (POLICY third read, E); the Analyst small; one
  number or one question that the title does not say.

### 2.4 Structure of the winners
**Waiting for tonight's notes** (the structure study that includes "NVIDIA Explained Like You're 5", run by the showrunner;
its notes will be added to `research/video-notes/` or this folder). Not watched by me. What the saved record already shows for
company stories (`research/structure/videos.csv`, 2 breakout videos, coded 14 Dec, grade D): both open on a big number (at 3
and 5 seconds); both explain the mechanism step by step; neither gives a fair other side; figures sourced "some" or "most";
one states a roadmap. `research/structure/sample_A.csv` already lists the NVIDIA ELI5 and the CEOzoned history for
the study. **No NVIDIA video is coded yet; I coded none (no watch tonight).**

## 3. Gaps we can fill (rule R4; **unconfirmed until the notes arrive**: they come from the list data, the titles and our own filings, not from watching)
1. **The numbers are old in the big videos.** CNBC's title ("Now Powering ChatGPT") places it in the ChatGPT years; its
   likely last full-year figure is from then (fiscal 2024 sales were $60.9 billion). Our own pull has ten filed years to $215.9
   billion, and the newest 10-Q shows nine months of fiscal 2027 at $293.7 billion. To confirm: what year CNBC's last number is from.
2. **The mechanism of the money** (weak: EVIDENCE row 14 says 8 of 9 coded hits already explain the mechanism step by step, so this gap may not exist; the segment figures are still ours). The titles say "gaming to AI" but none of the top list shows how the money moved. From our
   own filing figures: in the nine months to 25 Oct 2026 the Compute & Networking segment was $268.8 billion of $293.7 billion
   (91.5%), Graphics $24.9 billion. A "money in, money out" picture and the segment shift is a clean chapter. To confirm: whether
   Crayon or CEOzoned show it.
3. **A calm reading of the documents.** The big news videos give accounts, opinion and personal-life framing; none, from their titles,
   reads the filings line by line. A short chapter, "what the filings say and do not say", with dates, quotes and the one-day
   difference between documents, is something only we would do. To confirm: that no top video does it.
4. **The honest other side of the founder story** (rule R5): every blueprint-1 video we coded lacks a fair other side; for
   NVIDIA that is: customer concentration, the export rules, and the controls finding in the 10-Q, each from the record.

## 4. Our version
Three angle options for Albert are in the handoff note (`handoff/01-scout-to-source-researcher.md`) and `brief.md`.
**Type and blueprint:** A company story, `channel/blueprints/1-company-stories.md` version 1 (Evidence: grade D, two hit videos,
no ordinary ones; open questions: now-then-back opening, money-in-money-out before 2:00), with the founder blueprint 2 (version 1,
grade D) for the Huang chapters.
**Beats we keep:** a big number by 5 seconds; the money-in, money-out picture early; step-by-step mechanism.
**Beats we change (one, as the blueprints allow):** add the "two sides" chapter that no coded video has, built from the record.
**Sources to pull (primary):** NVIDIA 10-Ks and 10-Qs (done for ten years; add the 10-Q to 25 Oct 2026), the 8-Ks (saved), the 1999
prospectus on EDGAR for founding facts such as the "$40,000" (not yet checked: no primary source seen), Congress's own hearing
pages for dates.

## 5. Gaps confirmed from the watch notes (showrunner, 14 Dec 2026)
The closest rival, Crayon Capital's "NVIDIA Explained Like You're 5" (2.57M views), was watched in full with our own watch
route (`research/notes/rival-crayon-capital-nvidia-eli5_*.md`; a log in the model's own words, never quoted in a script).
What it does well: a strong opening on the founder, the failed first chip, the Toronto contest, clear chapter cards.
Gaps our version fills (rule R4):
1. **Unsourced round figures.** It states "$500 million" for CUDA, "one month of payroll" and "$5 million" from Sega with
   no source on screen. Ours uses only filed figures (research against profit in fiscal 2007-12, the $17.1 million of
   accumulated losses before the IPO, Microsoft's $200 million advance), each with its row in `claims.yaml`.
2. **It never follows the money.** It ends on a market value and does not show who buys, what they pay for, or where the
   profit goes. Ours has the buyers (two customers 22% and 14% of sales), the 56 cents of profit per sales dollar and
   ten years of buybacks against research.
3. **It stops in 2025.** Nothing on November 2026 or on the nine months of fiscal 2027 already filed.
4. **A sponsor read in the middle of the tensest scene** (4:18 to 5:23). Ours has none.
5. **A date that differs from NVIDIA's own account:** it places the Denny's meeting in 1992; NVIDIA's blog says 1993.
It ends on a recap and a subscribe prompt; ours ends on the planted 1993 picture.
