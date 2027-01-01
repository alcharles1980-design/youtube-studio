# 30 art-director -> showrunner (1 Jan 2027): portraits
1. **Done:** nobody reached the bar, so nobody has a face. All 11 portraits are now an object, a place or a person from behind, each with the name or the quote's source on screen.
   | Person | Best result | Why it failed | Shown instead |
   |---|---|---|---|
   | Matt Murphy | Qwen seed 1, the nearest of all | brows and ears too heavy, hair too full, jaw too square | p03_01 man from behind at a stage curtain; p16_04 feet on a high board; p20_01 bat and ball; p32_11 starting blocks; p43_05 round table, chairs of every colour |
   | Jensen Huang | Qwen seed 2 | hair far too long and wavy, white bushy brows | p02_04 black leather jacket; p26_07 stake in a field at sunrise; p27_03 wall of parts drawers |
   | Michael Hurlston | Qwen seed 3 | hair too long, skin orange, face a stranger's | p31_02 two men in a restaurant window at night |
   | Sehat Sutardja | Z-Image third set | face too heavy; only photos from 2009 and 2010 found, he is needed in 1995 | p07_01 Indonesian rooftops |
   | Weili Dai | Z-Image third set | fringe and age wrong; only photos from 2009 to 2012 found | p08_02 hand with an old handset |
2. **Checks run:** portraits.py check PASS (0 portraits); the looks are in `visuals/refs/*.yaml`. Three sets of 33 by Z-Image-Turbo (the third was already out when the new bar came; the sheets record it only for Sutardja and Dai), then 18 by Qwen-Image-2512. SCENES.yaml changed only in credits (PAINTED PORTRAIT is now ILLUSTRATION) and shot labels; no word on screen changed.
3. **Open doubts:** the judge also wrote the words: a fresh pair of eyes is fairer. Murphy and Huang might pass with milder words on Qwen: about $0.25 a person for 5 seeds, not ordered because the brief stops here.
4. **For the next stage:** the fact review's fingerprint of SCENES.yaml is out of date because of the credits and labels: have it re-confirmed. Pages used (looked at only, nothing kept): marvell.com, optica.org (Murphy, Hurlston), milkeninstitute.org, nvidianews.nvidia.com, spectrum.ieee.org, citris-uc.org, engineering.berkeley.edu.
5. **Definition of done met:** yes. Model: Qwen-Image-2512, Apache-2.0 on its card, revision 25468b98, added to `channel/models_allowed.yaml`. Qwen-Image-2.1 is newer but its card says "other" licence: not used. Spend on portraits and their swaps $1.81, of it Qwen $0.93.
6. **Suggestion:** NEW: paint one person with 3 seeds before a whole set. Script kept: `research/tools/qwen_portraits.py`.
