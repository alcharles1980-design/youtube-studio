# Anthropic video (30 Dec 2026): every REAL finding of the fact and cold reviews

Read from the video's `audits/` and `drafts/` (branch of the video; read only). "Held" = first script draft that already had the fault (by searching drafts 1-11 for its
words; for story and ear faults this is the first draft with the same passage, so it is close, not exact). "Found" = review and draft. "Sweep" = whether
`pipeline/qa/claims_sweep.py` points at that sentence on the measured drafts (3, 6, 9): yes, no, or - (not in a measured draft).

## Main lesson
Claim faults were few kinds and sat for several drafts: a figure without its period (top five: held from draft 3, found at draft 7), our group label over
named companies ("suppliers": held from draft 1, found at draft 8), a comparison with no row, a figure held only in a row's note, a card's noun unlike its
source. The cold reviews' findings were mostly story and ear, which no claim check can see.

## Fact reviews (rounds 1-11 = drafts 3-11): 11 REAL
| Fault | Kind | Held | Found | Sweep |
|---|---|---|---|---|
| Only one side's next step in the court case (appeal left out) | omission | 1 | fact r1, d3 | no |
| "first full-year results" (three years already printed) | comparison with no row | 3 | fact r1, d3 | yes |
| $582bn on a card, held only in a row's note | figure with no row | 2 | fact r1, d3 | yes |
| All of the rent given to Broadcom (leases partly passed on) | whole for part | 3 | fact r2, d4 | no |
| Card "outside buyers" (they already held shares) | label | 1 | fact r3, d5 | yes (spoken line) |
| Card "biggest gain so far" | comparison with no row | 1 | fact r3, d5 | no |
| "By February 2026 he was blunter" | comparison with no row | 6 | fact r4, d6 | yes |
| Top five customers, no period, present tense | period dropped | 3 | fact r5, d7 | yes |
| "seven of its own suppliers and partners" | group label | 1 | fact r6, d8 | yes |
| Card "amounts for those two sales: not given" | absence | picture plan | fact r8, d9 | - (card_sweep's ground) |
| Black bars beside two companies the letter only leaves unnamed | picture | picture plan | fact r8, d9 | - (a picture) |
Rounds 7, 9, 10, 11: 0 REAL.

## Cold reviews: 43 REAL (round 1: 21, round 3: 9, round 4: 8, round 5: 5, round 6: 0)
| Fault | Kind | Held | Found | Sweep |
|---|---|---|---|---|
| "names are blacked out" (they are only unnamed) | claim unlike source | 1 | r1, d2 | - |
| "Then come the results" (no date is known) | order with no row | 1 | r1, d2 | - |
| 119.5bn raised never spoken | story | 1 | r1, d2 | - |
| "It signed": no person at the decision | story | 1 | r1, d2 | - |
| Far over three figures a chapter | ear | 1 | r1, d2 | - |
| 451bn not said to be part of 900bn | meaning | 1 | r1, d2 | - |
| "Any payoff has to come from the customers" | absolute with no row | 2 | r1, d2 | - |
| The one meaningful cloud left out, then "all" quoted | quote's harder half | 1 | r1, d2 | - |
| "Two of the answers" is not an answer | story | 1 | r1, d2 | - |
| Closing question already answered | story | 1 | r1, d2 | - |
| 25 sentences open on a date | ear | 1 | r1, d2 | - |
| Lawsuits as an "also" list | ear | 1 | r1, d2 | - |
| "ordered to" dangles | meaning | 1 | r1, d2 | - |
| Appeal court scene left open | story | 1 | r1, d2 | - |
| Two "it"s after "Anthropic" (110bn) | meaning | 1 | r1, d2 | - |
| "About half of it" lost its noun | meaning | 1 | r1, d2 | - |
| "That was his reason for holding back" | meaning | 1 | r1, d2 | - |
| "is matched by the computer bill" | ear | 1 | r1, d2 | - |
| "ordered a year or more before" listed as narration | claim with no row | 2 | r1, d2 | - |
| "Who could write them?" answered two years late | story | 2 | r1, d2 | - |
| "Then came the key line" | ear | 2 | r1, d2 | - |
| "bought too little" answers a charge nobody made | story | 1 | r3, d3 | no |
| "drive them away" points at rule-breakers | meaning | 1 | r3, d3 | no |
| "how much of the computer money ... doesn't say" reads as contradiction | absence | 3 | r3, d3 | yes |
| Dimon sentence can be misheard | ear | 1 | r3, d3 | no |
| Store-fee sum can't be followed | ear | 1 | r3, d3 | no |
| "Anthropic signed": signed what? | meaning | 3 | r3, d3 | no |
| "brought in 6.6bn" sounds like takings | verb unlike source | 1 | r3, d3 | no |
| Three unclear "it"s (Pentagon) | meaning | 1 | r3, d3 | no |
| Chapter 3 question dropped | story | 1 | r3, d3 | no |
| Quote cut into reported speech | ear | 4 | r4, d4 | - |
| "all lawful uses", "supply-chain risk" unexplained | ear | 1 | r4, d4 | no |
| One event told three times | ear | 4 | r4, d4 | - |
| Repeated sentence at chapter 2's hinge | ear | 3 | r4, d4 | no |
| Two paragraphs on one template | ear | 1 | r4, d4 | no |
| Lawsuits joined by "too" | ear | 3 | r4, d4 | no |
| Two sales figures with no meaning | ear | 1 | r4, d4 | no |
| "to outside buyers" | label | 1 | r4, d4 | yes |
| Hawley's words run into our comparison | meaning | 1 | r5, d5 | no |
| "including fees to partners, staff" heard as one list | ear | 3 | r5, d5 | no |
| Chapter 4 dates zigzag | story | 1 | r5, d5 | no |
| Chapter 6 a row of named opinions | story | 3 | r5, d5 | no |
| SpaceX's size never spoken | story | 3 | r5, d5 | no |

## The early fact read of draft 2 (advice, not a gate)
11 REAL (a flattering or unsupported cause, a picture's split of the computer bill, a moved quote, a dropped limit and the like). Draft 2 was not measured.

## The sweep, measured (30 Dec 2026, script and ledger exactly as each fact review saw them)
| Run | Lines to read | Lines that point at a REAL finding | The rest |
|---|---|---|---|
| Anthropic draft 3 (188 sentences) | 14 | 6 | 8 noise or safe-but-noted ("subscribers") |
| Anthropic draft 6 (202) | 13 | 3 (all 3 spoken fact REALs it held) | 10 |
| Anthropic draft 9 (203) | 9 | 0 (its 2 REALs were pictures) | 9 |
| SpaceX v7, passed film (194) | 6 | 0 (no REAL in it) | 6 |

- Fact REALs: 6 of 11 pointed at (appeal, Broadcom and one card missed; 2 were pictures). Cold REALs: 2 of 43.
- **The rules were tuned on these same drafts, so this flatters them. The first honest figure is the next video's.**
- Dropped as mostly noise: "only", "biggest", "founders", "all/every/whole" beside "about", a label on a sentence with no row, a quote cut before words that turn nothing,
  and a second printing of `claim_words.py`'s lines.
- Numbers re-measured after review sweep_review1 (any company's possessive; "may" and "march" no months; card money matched with its unit against quote, fact or dollar value; a full stop no longer parts a row from its sentence).
- No rule is sure enough to FAIL. It cannot see omission, order, meaning, story, ear or pictures (`card_sweep.py` reads picture text).
