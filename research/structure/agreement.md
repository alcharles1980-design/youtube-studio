# How well two coders agreed: the ten hit videos watched on 12 Dec 2026 (coded 14 Dec 2026)

Two fresh agents coded the same ten videos separately from the saved watch notes (`research/video-notes/`), with `research/structure/codebook.yaml` v1.
Agreement shows that a field can be coded the same way twice from the same notes. It does not prove the notes were right: they were written by a video-watching model.
A video both coders left blank for a field is left out of that field's count.

```
10 videos coded by both. Agreement by field, counting only videos where at least one coder gave a value (a field under 80% is not used in comparisons):

  hook_type              10 of 10   100%  ok
  roadmap                10 of 10   100%  ok
  first_context_s        10 of 10   100%  ok
  analogy                10 of 10   100%  ok
  numbers_sourced        10 of 10   100%  ok
  direct_advice          10 of 10   100%  ok
  sponsor_early          10 of 10   100%  ok
  visual_style           10 of 10   100%  ok
  hook_first_number_s     9 of 10    90%  ok
  order                   9 of 10    90%  ok
  mechanism_explained     9 of 10    90%  ok
  other_side              9 of 10    90%  ok
  presenter               8 of 10    80%  ok
  ending_type             7 of  9    78%  NOT RELIABLE: tighten its question in the codebook, or drop it
  question_stated_s       6 of 10    60%  NOT RELIABLE: tighten its question in the codebook, or drop it
  chapters                6 of 10    60%  NOT RELIABLE: tighten its question in the codebook, or drop it
  twist_pct               5 of  9    56%  NOT RELIABLE: tighten its question in the codebook, or drop it

13 of 17 fields reliable: hook_type, hook_first_number_s, roadmap, first_context_s, order, mechanism_explained, analogy, other_side, numbers_sourced, direct_advice, sponsor_early, presenter, visual_style
```

## What the ten hits do (reliable fields only; a value is counted only where both coders gave the same one; all ten are hits, so this describes, it does not compare)

| Field | Count among the ten |
|---|---|
| hook_type | big_number 5, other 2, contradiction 2, question 1 |
| roadmap | no 8, yes 2 |
| order | concept_by_concept 5, now_then_back 3, chronological 1 (not agreed: 1) |
| mechanism_explained | step_by_step 8, sketched 1 (not agreed: 1) |
| analogy | yes 6, no 4 |
| other_side | no 7, yes 2 (not agreed: 1) |
| numbers_sourced | some 7, most 2, none 1 |
| direct_advice | no 9, yes 1 |
| sponsor_early | no 9, yes 1 |
| presenter | faceless 6, host_on_camera 2 (not agreed: 2) |
| visual_style | mixed 7, stock_footage 1, drawn_cartoon 1, motion_graphics 1 |
| hook_first_number_s | median 5 s, range 1-31 s (n 9) |
| first_context_s | median 71 s, range 24-125 s (n 10) |

## What this says about our own rules (see `channel/EVIDENCE.md`)
- Rule R2 asks every video to open on a huge number. Among these ten hits a big number is the most common opening (5 of 10), not the only one; most speak a number within seconds.
- 8 of 10 do not read out a roadmap of their parts; our spine asks for a promise of three things.
- 8 of the 9 where both coders agreed explain the mechanism step by step, which challenges rule R4's claim that the hits skip it.
- Figures are mostly sourced in 2 of 10, and a fair other side is given in 2 of 9: rules R3 and R5 are where we differ.
- Four fields could not be coded reliably from notes: when the question is stated, how many parts there are, where the turn lands, and how the video ends. Our spine has rules about all four ("a twist near the middle", "three chapters", the close). They need real transcripts and tighter questions before anything rests on them.
