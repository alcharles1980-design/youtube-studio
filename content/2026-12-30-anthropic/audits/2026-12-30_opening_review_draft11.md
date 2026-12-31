Script sha: 544645ae1875
Claims sha: 6ac139fb99b2
Revision: 28a88a54
Claims blob: ec45ae5eecad0c5b903fd2a4e43a7cd72d591fd1
Spoken sha: e220eef4f669
Screen sha: de2f6aa7c971
Scope: full

# Opening review, draft 11, round 1 (69.8 s cut)

How checked: the brief's tool outputs, plus my own frames at 1 a second, closer sets round 11, 21 and 50 s, and eight frames at full size; the twelve 0.5 s sheets seen reduced. Picture times come from WORK/anthropic/hook_meta.json and spoken times from voice/hook_words.json. The sound was not heard by ear: only the listen reports were read.

## Findings

1. finding-1, hook paragraph 5 (45.9-55 s): the supposed case runs about 2 to 3 seconds ahead of the voice. REAL, P6.
   - "SUPPOSED CASE: A TRILLION DOLLARS A YEAR" shows 46.2-48.7 s, starting while the voice still says "February 2026". It is gone before "trillion" is spoken (48.9 s).
   - "COMPUTE: THE COMPUTERS THAT RUN AI" shows 49.6-51.2 s; the voice explains it at 51.0-52.7 s, over the bar chart.
   - $800BN is on screen from about 51.8 s and spoken at 54.5 s, so the punch is given away.
   - Fix: start the slab scene at 47.8 s, the chip at 51.0 s and the chart at 53.3 s; bring in the $800BN bar on the spoken number. Add a second text step to the longer podcast room, and hold the chart to the quote at 55.8 s.
2. finding-2, hook paragraph 2 (20.8-23.3 s, the maker's 21 s): the report card does not show what is said. REAL, P29 and P16.
   - The voice says nearly all the 900 billion goes on computers. The biggest object is a white strip reading "Data Centers and Their Energy Consumption:", which is about electricity, ends on a dangling colon and is mostly blank.
   - It sits beside NEARLY ALL FOR COMPUTERS as if it were the proof, but the proof is the Anthropic prospectus credited at the bottom. That is two sources and five pieces of text in 2.5 s.
   - The building behind has rows of small house-like windows and does not read as a data centre.
   - Fix: remove the report and its credit. Show rows of AI servers, clearly different from the 31 s racks, with NEARLY ALL FOR COMPUTERS and the prospectus line.
3. finding-3, hook paragraphs 2 to 3 (21-28 s): the film's main question arrives late. REAL, P6.
   - The data centre and A VERY LONG RECEIPT stay up until 23.3 s, but "So when money goes into Anthropic" starts at 22.4 s.
   - WHO ENDS UP WITH IT? appears at 26.1 s; the words run 24.8-26.3 s. It then hangs over the next sentence, which starts at 26.9 s.
   - Fix: data centre 19.1-22.4 s, coin 22.4-24.8 s, doors and question from 24.8 s, envelopes from 26.9 s.
4. finding-4, hook paragraph 5 (45.9-48.7 s): the picture for "a trillion dollars a year of compute" is a field of bare concrete slabs. REAL, P29.
   - It reads as a building site.
   - Fix: endless rows of servers or data halls to the horizon, unlike the pictures at 21, 31 and 63 s.
5. finding-5, hook paragraph 4 (37.2-39.7 s): the portrait named DARIO AMODEI, CHIEF EXECUTIVE does not match its own picture note. REAL, P24.
   - The note in visuals/image_notes.yaml asks for a man in his early forties; the painting reads as a man in his twenties. There is no visuals/refs folder, so no approved reference exists to compare with.
   - Albert's 22:01 ET note of 30 Dec, on the thumbnails, says the likeness is not familiar and asks for a more recent picture and a data centre setting. This frame has a plain red ground. Applying his note to the film as well is my reading, not his words.
   - Fix: repaint from the recent reference chosen for the thumbnail, with a data centre behind, and use that one reference for every portrait in the film.
6. finding-6, last paragraph (63.3-65.8 s): BUYING A HELL OF A LOT sits above WHY HE WOULD NOT BUY THAT MUCH. cosmetic, P10. The two lines read as opposites and give away the closing quote. Fix: headline "BUT STILL BUYING", or bring the headline in with the quote at 66.8 s.
7. finding-7, first quote (54.8-59 s): a hard vertical edge at about x 1114 runs through the first letters of each line, where yellow wall meets black. cosmetic, NEW. It looks like a faulty fade. Fix: soften the edge, or show the podcast room closer.
8. finding-8, podcast room (42.6-45.9 s): each microphone stands on a desk base and also hangs from a boom arm. cosmetic, P31. Fix: repaint with one support each.
9. finding-9, headlines: THREE DOORS INTO THE SHOP is not explained until chapter 1 and the doors have no FRONT, SIDE, BACK labels; TWO UNFLATTERING ANSWERS sits over TWO AWKWARD FACTS, the same idea twice. cosmetic, P15. Fix: label the doors, or use FOLLOW THE MONEY; keep one wording for the two facts.
10. finding-10, quote cards: "hedge" is spoken at 58.0 s, but its meaning appears only on the second card from 59.1 s. cosmetic, P6. Fix: put the meaning on the first card.
11. finding-11, chip (48.7-51.2 s) and lorry (65.8 s on): marks that look like broken letters on the chip and a faint garbled number on the lorry side. cosmetic, P1. Fix: clean both.
12. finding-12, voice: the close listen covered only the two sentences naming Anthropic. "Amodei" and "Dwarkesh" were not in it, and the word timing pass wrote them as "Amode", "Amade" and "Dworkshish". safe-but-noted, V2. This may only be the listening tool's spelling. Someone should listen to 38-39 s and 43.7-45.3 s, and to the three flagged sentence ends (15, 55 and 57 s).

Findings: 12
REAL: 5

What works: the 17 billion chart is to scale and readable; numbers and quotes on screen match the script; pace passes.

## Improvement ideas

1. Cut every picture from hook_words.json rather than from estimated seconds; that fixes finding-1 and finding-3 together.
2. On the sales chart, add a bracket over the first three bars reading "$5.0BN together", so "put together" is seen as well as heard.
3. Label the three doors CUSTOMERS, INVESTORS, WHO GETS PAID, so the question sets up the whole film.

## Verdict

I would keep watching: the question and the bankruptcy quote are strong. But the picture at 21 s is off the point, and the key example is shown before it is spoken, so it needs one more pass.

Opening review: FIX FIRST
Verdict: FIX FIRST
REAL findings: 5

Suggestion: add a check that compares each on-screen text's start and end in hook_meta.json with its arrives_on words in hook_words.json, and fails when they are more than 1 s apart.
