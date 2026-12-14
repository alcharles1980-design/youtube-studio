# How well two coders agreed: the ten hit videos watched on 12 Dec 2026 (coded 14 Dec 2026)

Two fresh agents coded the same ten videos separately from the saved watch notes (`research/video-notes/`), with `research/structure/codebook.yaml` v1.
Agreement shows that a field can be coded the same way twice from the same notes. It does not prove the notes were right: they were written by a video-watching model.

```
10 videos coded by both. Agreement by field (a field under 80% is not used in comparisons):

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
  ending_type             8 of 10    80%  ok
  presenter               8 of 10    80%  ok
  question_stated_s       6 of 10    60%  NOT RELIABLE: tighten its question in the codebook, or drop it
  chapters                6 of 10    60%  NOT RELIABLE: tighten its question in the codebook, or drop it
  twist_pct               6 of 10    60%  NOT RELIABLE: tighten its question in the codebook, or drop it

14 of 17 fields reliable: hook_type, hook_first_number_s, roadmap, first_context_s, order, mechanism_explained, analogy, other_side, numbers_sourced, ending_type, direct_advice, sponsor_early, presenter, visual_style
```

## What the ten hits do (fields both coders agreed on; all ten are hits, so this describes, it does not compare)

| Field | Count among the ten |
|---|---|
| hook_type | big_number 5, other 2, contradiction 2, question 1 |
| roadmap | no 8, yes 2 |
| order | concept_by_concept 5, now_then_back 3, chronological 1 (blank: 1) |
| mechanism_explained | step_by_step 8, sketched 1 (blank: 1) |
| analogy | yes 6, no 4 |
| other_side | no 7, yes 2 (blank: 1) |
| numbers_sourced | some 7, most 2, none 1 |
| ending_type | answer_callback 3, cta_only 2, whats_next 1, moral_advice 1 (blank: 3) |
| direct_advice | no 9, yes 1 |
| sponsor_early | no 9, yes 1 |
| presenter | faceless 6, host_on_camera 2 (blank: 2) |
| visual_style | mixed 7, stock_footage 1, drawn_cartoon 1, motion_graphics 1 |
| hook_first_number_s | median 5 s, range 1-31 s (n 9) |
| first_context_s | median 71 s, range 24-125 s (n 10) |

## What this says about our own rules (see `channel/EVIDENCE.md`)
- Rule R2 asks every video to open on a huge number. Among these ten hits, see the hook_type row: a big number is the most common opening, not the only one.
- "A twist near the middle" and "three chapters" are in our spine, but where the turn lands, how many parts there are and when the question is stated could not be coded reliably from notes (60% agreement). Those three need real transcripts and tighter questions before anything rests on them.
