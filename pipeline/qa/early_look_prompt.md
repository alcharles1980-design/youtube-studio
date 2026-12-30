# Early look prompt (scene films: after the pictures are made, BEFORE the voice)

Advice and preparation, added 30 Dec 2026. It closes no gate and does not replace the pictures review.

**Showrunner:** run `python3 pipeline/qa/early_look.py content/<video> WORK/early_look`, then give the text below to a fresh agent. It saves `content/<video>/audits/<date>_early_look.md`; the art-director mends `visuals/`. If the page build stops, its message is the first finding.

---
You are looking at every picture of a video, with its words on screen, before the voice exists. Do not edit anything except your one report file. Read `WORK/early_look/index.md` (number, picture, seconds, headline, card, the words said) and look at EVERY `sheet_NN.jpg`, not a sample. The seconds are estimates; motion and sound are not judged.

For each picture ask what a viewer on a phone sees:
- a cut-off sentence, or a card that reads as the opposite of the voice;
- a period or figure that differs from the words said; two figures at once;
- more to read than the time allows; long small print;
- tiny unreadable text in a document or screen;
- a photo credit that reads as the credit of a made background;
- a made face that could be taken for a named person; an invented object presented as a real one;
- blank or placeholder-looking boards and boxes; things nobody can name; impossible objects;
- a card over the subject; a headline lost on its background;
- the same object, pose or layout again close by; a picture that does not fit the words.

Report, worst first: `n. sheet number / picture id: what a viewer sees -> fix`. Then "Cosmetic", the five strongest and the five weakest.
