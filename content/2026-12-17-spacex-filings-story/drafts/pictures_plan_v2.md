# Pictures plan v2 (art-director, 19 Dec 2026). Albert's v1 notes: "Faster animation in general"; "infographic content always where the user has something to read whilst listening"; blank text pages at 2:14 and 2:19; slow at 1:57-2:03; "more in line with the nvida style". Rules: R15, R16 (every financial figure carries a MEANS line).

## 1. What NVIDIA does that SpaceX v1 did not (measured, 19 Dec 2026)
| | NVIDIA full v2 | SpaceX v1 (body, chapters 1-4) |
|---|---|---|
| Visible changes a minute (pace_check on the page as filmed) | 26 (phone copy; minute 1: 60, then 16-31) | 14.5 (chapters 1-4, 0-460 s); 14.6 whole body; 40 stretches over 8 s, longest 18.2 s (14.8 s inside chapters 1-4) |
| New background picture | a new drawn scene or chart for every paragraph, 73 in 784 s (one per 10.7 s) | 58 in about 890 s (one per 15.3 s); several paragraphs reuse one scene for 25 s (P12, P19) |
| What carries the sentence | a big card on EVERY step, with the figure and what it is compared with ("$4.86B / $1.98B = 2.45", "ABOUT $2.50 OF RESEARCH PER $1 OF PROFIT"); 103 cards, 66 stamps in 73 paragraphs | small stamps and kickers (87 stamps, 29 kickers) over a scene; a stamp is a few words in a corner and does not register as a change |
| How numbers are drawn | the number is the picture: a bar, a pie, a worked sum, the two ends of a ten-year chart, one idea per card | numbers sat in tags and stamps beside a drawing; document pages (424B4, NASA history, payslip, note 1) were GREY PLACEHOLDER LINES under a title: nothing to read (the 2:14 and 2:19 notes) |
| Document pages | a card with the quote on it (the Taipei speech, the prospectus words) | blank pages carrying only a heading |
| Cut speed | a card lands every 2-3 s; a hold over 8 s is rare | a sentence of 8-10 s with one small stamp; plan_holds and the pace check found 24 stretches over 8 s in chapters 1-4 alone |
Why the count fell short even though the plan listed 21 overlay events a minute (NVIDIA 20): an event only counts for the viewer if it moves enough of the frame. Stamps, kickers and source lines do not. Full-frame swaps and big cards do. The v1 plan had 23 covers in chapters 1-4; v2 has 128.

## 2. The v2 rules for SpaceX (built into visuals/panels.py and spec.py)
1. **An information panel on every step.** `visuals/panels.py` draws 49 panels (cols, rows, doc, flow) in stages, so each spoken item lands as a new full-frame picture with its words on it. The step-by-step build is the infographic; the voice names the item and it appears.
2. **No document page without its real words.** All six `doc` pages now show a highlighted quote from their claims row (c01, c-NASA 2006, c08 Shotwell, c209 landing words, the Customer B row, the special-committee row) plus an "IN PLAIN WORDS" line. The payslip and note-1 pages are replaced by the wages panel and the filing's recast words. info_check: 0 DOCPAGE.
3. **A drawn scene always has a card or tag in its first second** (tag/card at frac None), then a panel cover takes over within 2-4 s.
4. **Pace target = NVIDIA: 26 visible changes a minute;** a new full-frame picture or chart stage every 2.5-4 s inside a sentence of 6 s or more; two or more per sentence of 8 s or more.
5. **R16 "MEANS:" lines** on the panels that carry a financial figure, written only from the script's own words (list below).
6. Stretches over 8 s named by the fixed pace check (P57, P47-48, P61, P5-6, P32-33): P5-6 and P32-33 are rebuilt here; P47-48, P57 and P61 are chapters 5-7 and wait for script draft 3v.

## 3. Paragraph by paragraph (chapters 1-4, body indexes 0-32 = script P4-P36)
Each entry: v1 problem -> v2 build (panels named; stage = spoken item).
- P4 three blocks of little text -> `three` panel, 3 stages at 0, 33, 66% (ROCKETS / STARLINK / AI with a plain line each).
- P5 one bar then three -> `sales3` rows panel builds the three bars phrase by phrase, then the question; MEANS line.
- P6 grey 424B4 page -> scene with the date card at once, then the 424B4 sentence on the page (`founded`), Musk name card.
- P7 piggy bank with a word -> card at once, then the SEC notice page with its words (`sec`).
- P8 one scene with a tag -> tag at once, then `f1a` three stages (when, what, the cause).
- P9 card and tag -> `nasa06` flow in three stages, `purpose` rows.
- P10 stepping stones -> `incr` quote page, `steps` rows (finance / design reviews and tests / demonstration flights).
- P11 chart with two stamps (7.9 s still) -> `rest` rows, cots chart stage, `silicon` flow (Musk's resources, Silicon Valley, over half); MEANS line.
- P12 (2:13-2:25, 25 s of one desk with a grey page) -> `struggle` quote page; Shotwell name card; `hardest` two boxes; `shotwell` quote page.
- P13-P14 -> attempts chart, `roll` and `sep` flow (three steps of what went wrong).
- P15 -> chart stage, the FAA words page, `tally`.
- P16 (empty payslip) -> `wages` three stages.
- P17-P18 -> `cargo` three boxes; `payhow` two boxes; MEANS lines.
- P19 (24.9 s on one scene) -> `two_veh`, `f9first`, `berth`, a crew picture with a kicker.
- P20-P21 -> `landing` quote page; `reuse_how` flow; the 34-times chart.
- P22-P25 -> `carry`, `starlink_what`, `tl_starlink`, `constellation`, `three_years`, `sub_vs_launch`, `customers` (four stages), the growth chart in two stages.
- P26-P29 -> `opdef` (sales minus costs = profit), the rocket bar, `launch_share`, `starship`, `reading`; MEANS lines.
- P30-P36 -> `prospectus` (what it is), `prosp_flow`, `merge` (three boxes), `recast` filing words, `thennow`, `fromhere`, `cagr`, `ai_sources`, `shares`, `use_of`.

## 4. R16 MEANS lines added (chapters 1-4; script words only)
sales3 (P5), nasa06 (P9), silicon (P11), cargo (P17), payhow (P18), sub_vs_launch (P24), opdef (P26), launch_share (P27), starship (P28), cagr (P33).
**Cards that still need a MEANS line once draft 3v lands (they carry a figure but the current script has no summary sentence to quote):** the existing charts `starlink_sales` (P25), `starlink_profit` (P26 rockets bar), `rocket_sales` (P28), `two2025` (P29), `group_sales` (P33, loss), `ai_vs_starlink` (P34), `ipo` (P35, three stages); and every figure card in chapters 5-7 (q3, q3seg, ops9, gap, cash, perdollar, nine, backlog, launches, revsub, good, reuse, compute, payers).

## 5. New screen words that are glosses, not claims (definitions without figures; need no claims row but are listed for the fact check)
"INCORPORATED = THE COMPANY WAS LEGALLY CREATED"; "PRIVATE SALE = SHARES SOLD TO CHOSEN INVESTORS, NOT TO THE PUBLIC"; "A MILESTONE = AN AGREED JOB, PAID WHEN IT IS DONE"; "COMMERCIAL = SOLD AS A SERVICE"; "FINANCIAL STRUGGLES = MONEY WAS HARD TO RAISE"; "LEO = LOW EARTH ORBIT; A CONSTELLATION = A GROUP OF SATELLITES"; "A RISK FACTOR = A WARNING THE COMPANY MUST GIVE BUYERS OF ITS SHARES"; "A COMBINATION = TWO COMPANIES JOINING"; "OPERATING PROFIT = what was left after the costs of running it"; one-line plain descriptions in `three` ("LAUNCHES FOR CUSTOMERS", "THE INTERNET SERVICE"), `starlink_what` ("FROM SPACE TO THE GROUND"), `reuse_how` ("INSTEAD OF BEING THROWN AWAY"), `two_veh` ("GOES ON TOP OF THE ROCKET"), `nasa06` ("THE US SPACE AGENCY").
Rows that may want a claims row: none with a figure. The `shares` panel's "SHARES"/"THEIR CASH" and `thennow`'s "SALES AS SPACEX'S OWN WERE AT THE TIME" restate script sentences P35 and P32. `reading` restates P29 ("on our reading of the figures").
