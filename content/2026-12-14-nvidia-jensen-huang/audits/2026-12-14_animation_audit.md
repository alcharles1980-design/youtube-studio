# Animation audit, video 2 (NVIDIA / Jensen Huang), 14 Dec 2026
Author: art-director. Script draft 5b (73 paragraphs after the hook). Plan: visuals/spec.py (re-aligned today). Opening: visuals/hook_page.py v3.

## 1. Opening (measured on the render, `render_video.py ... --opening`, then `pace_check.py --opening`)
| | v2 (Albert's note) | v3 (this run) | Pilot v6, first 45 s (comparison) |
|---|---|---|---|
| visible changes | 3 in 25.2 s = 7.2 a minute | **41 in 25.2 s = 97.7 a minute** | 22 in 45 s = 29.3 a minute |
| longest stretch without one | 14.8 s | **2.2 s** | 6.5 s |
| verdict (25+ a minute, no gap over 4 s) | FAIL | **PASS** | FAIL on the 4 s gap (3 gaps: 6.2 s at 13.2, 6.5 s at 24.8, 5.0 s at 37.4); passes the rate |
v3 output: `41 visible changes in 25.2 s = 97.7 a minute (target 25+)`, `longest stretch without a change: 2.2 s (target <= 4 s)`, `PACE: PASS`.
The 41 count includes in-shot motion (counter, bar and block stacking, flips) as well as the 20 planned cuts; the 20 cuts alone are 48 a minute.
Shot list (times from faster-whisper word times on voice/hook.wav): data-centre hall push-in (0.0), second hall + 2026 slam (1.25), coins falling over the
ledger, NVIDIA'S / SALES slams (2.5), counter racing to $215.9 with the red bar rising to scale (3.8), $215.9 BILLION slam with the hit (6.0), 31 small
yellow blocks stack to the height of the red bar (to scale: 31.25 x 6.9 = 215.9) and 31x slams (7.02), one block + $6.9 BILLION (8.3), nine ticks
Jan 2017 to Jan 2026 + NINE YEARS (8.85), NV1 box 1995 (10.35), close-up + crack + NEARLY WENT UNDER + Analyst (11.1), second NV1 drawing + VERY FIRST CHIP (12.0),
Huang portrait (approved refs/huang_63.jpg) slides in, CO-FOUNDER (13.4), close-up + name card (14.55), unsold-stock drawing + FAILURES (15.5), quote typed on the spoken words
with the portrait (17.2), three face-down cards fly in (19.17), flip in turn to a game PC, code, a server rack (20.35 / 21.45 / 22.5), flip back to "?" + "AND WHAT DID EACH ONE COST?" (23.72).
Stills every 1 s (26) looked at: layouts fine, nothing within 3 vh of an edge except the intended full-bleed pictures and the red band under $215.9 (a bar, not text);
the portrait edge is masked so no grey box; chart bars to scale and inside the frame (P22); the 31x slam sits between the two bars.
Notes for Albert's ear/eye: the counter shows the digits racing up before it lands on 215.9 (his idea); no number card appears before the voice says the number (P25: counter starts at "$215").
Rendered from a scratch copy of the folder (/tmp/r/content/vopen) because the engine's body build needs the re-voiced sentences.json; only hook_page.py and the voice/hook files matter for --opening.
Re-render from the real folder after the re-voice gives the same hook.

## 2. Body plan (from spec.py; estimated times = words x 0.402 s/word from the old body voice, + 0.3 s gaps; voice is stale for the body)
- Re-aligned to draft 5b: 73 entries for 73 paragraphs, steps never above sentences (checked on the script's own sentence split; contract_check on a copy without lines.json: PICTURES, NUMBERS 0 FAIL, QUOTES PASS).
  On the real folder PICTURES shows 22 step-count FAILs only because voice/lines.json is the old split; they clear when prep_lines.py is re-run (voice-producer).
- Planned visible changes (cuts + new overlays + frac reveals): 271 in about 14.0 min = **19.3 a minute** (benchmark 15+; the pilot's body: 15+). Plus 6 engine "second changes" inside long sentences.
- Longest planned stretch: **8.3 s only in the Close (n72), the end card, held by design (15-20 s)**; with the 6 s rule after the fixes below only these stay between 6 and 8 s (all under 8):
  n4 (6.5 s, 46 words), n5 (6.1), n9 (6.3), n12 (6.3), n67 (6.7), n68 (6.3). Left because each is one long quote/sentence; the engine's second change at 4.6 s covers most of them.
- Distinct backgrounds: **64 picture backgrounds + 2 cover pictures + 6 in the opening (packed_datacentre, racks_cables, racks_empty_v2 (also n34), coin_stacks_v4, nv1_box_1995_v3/v4 (v4 also n7), shelves_unsold, geforce_1999_v2, code_screen_v3)** against the benchmark 54 (16:44).
- Any background used more than twice: **none now** (diner_1993_v11 was used three times: the last use, the closing "Denny's booth again", now uses diner_end_1993_v3, the three founders over the napkin sketch). Twice: three_cards_v3, diner_1993_v11, taipei_hall, chalkboard_sums_v5, chart_sales_10, coin_stacks_v5. "paper" three times (neutral).
- Static stills without motion: **one** found (n42, earnings_night_v7, camera 1.0 to 1.0): now pushes in 1.0 to 1.1. Every other paragraph has a camera move; chart and bar pictures animate through steps.

## 3. What I changed in the plan
- Merged / dropped: old P13 (standards card moves into the NV1 paragraph as a cover picture of the standards flag), P33 into P32 (cuda-convnet + paper quote, now a cover over the Toronto lab), P43 (AlexNet echo, cut in 5b), P63 into P62 (the share bars sit under "It helped...", per the script note); steps cut to the new sentence counts in 22 paragraphs, with the old steps turned into frac reveals.
- Card wording synced to 5b: the Mellanox "nodes/fabrics" quote card is now a paraphrase card with no quotation marks; "It never went through" has its own stamp; "HAD TO GIVE THE CONTRACT UP" step; payoff has two steps; plus the showrunner's three: "CUDA, LAUNCHED IN 2006..." -> "NVIDIA SAYS CUDA OPENED UP THE CHIPS' PARALLEL POWER" (and the "CUDA, 2006" stamp -> "IN NVIDIA'S OWN WORDS"), "AT FIRST, IT BARELY SHOWED" -> "THE THIRD BET: THE DATA CENTRE", "THE HARM WILL GROW IN SEVERAL CASES" -> "THE HARM WILL GROW, IT WARNS".
- Added steps for gaps over 6 s: n4, n20, n38 (two), n54, n57, n69; camera on n42; diner reuse fixed.
- Not done / needs the re-voice: body stills (the engine's build.py stops on the old sentences.json), seam_stills, the pictures review. Frac positions are estimates until timings exist.
