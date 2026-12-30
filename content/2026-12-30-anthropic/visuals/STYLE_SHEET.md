# Style sheet: Anthropic film (one page; every chapter's art-director follows it)

Look: SpaceX v6/v7 (Albert: excellent). Realistic vivid photography; not cartoon; no 3D depth or parallax; soft cross-fades, no flashing.

**Palette.** Pictures: vivid, with the shop's deep bottle green, brass gold, cream paper and warm lamp light recurring; deep blue for night and computers. Screen: the v6 builder's chips (yellow #FFD21F headline, cyan #2EE6FF labels, orange dates, lime names, dark backing #05070D). Portrait grounds: press red #C8322A, green, ochre, slate, charcoal.

**Light and lens.** Real full-frame photo, natural texture, one clear source (low sun, warm lamp, blue hour). Wide 24-35 mm for places, close 85 mm for objects, straight-down or high view for "aerial". One subject a picture, big, readable on a phone. Leave a calm area where the text goes (right half for quotes).

**Returning picture: the shop.** A small corner shop, deep green paint, brass fittings. FRONT door glazed (customers); SIDE door narrow, in a brick alley (investors); BACK door heavy, loading (who gets paid); TILL ornate brass (cash); RECEIPT plain cream paper, blank, very long (promises). Show a different part from a different angle each time. The shop and the portraits are the only things that return.

**Portraits.** Only Dario Amodei. Painting that is plainly a painting (brush strokes, canvas), head and shoulders, dark curly hair, glasses, plain dark top, one flat colour ground, `portrait: true`, `--versions 3`. About 6 in the film. Order one master first, check the likeness against a reference, match the rest to it. Everyone else (Daniela Amodei, Hawley, Bankman-Fried, Hegseth, Dimon, Scherer, Luria, Brookhart): a name card over a place or object, no figure beside it. Anonymous people: from behind or far off.

**Quotes.** Words from the ledger row letter for letter, large, across a scene of that moment (empty room, chair, microphone), with name, date, place under them (`q: {who, when, where}`). No white card. No portrait or likeness placed in the moment. "Supposed case", "his argument", "his opinion", "as the court put it" stay on screen with the words.

**Court papers, letters, filings.** A blank sheet or folder in a real setting; black bars for redactions; the words are drawn by the page, never generated. Legal status word on screen (ALLEGED, APPEAL).

**Numbers.** From a ledger row only (`rows:`); ready-made graphic (`g: {design: number|compare|share ...}`) or bars/terms/rings with `claim:`; vary the form, no two neighbours alike; drawn to scale; units and period said ("Jan to Sep 2026"); OUR SUM, A PACE NOT A FORECAST, ON PAPER NOT CASH where true. Jars: COSTS AS BOOKED, NOT ALL CASH.

**Dates.** "25 July 2023", "July to September 2026". Orange chip, bottom left.

**Text on every picture,** one element, 3-9 words, arriving on its spoken word. Headline chip a scene. Source line starts "Facts:".

**Forbidden.** Logos, marks, lettering in pictures; press or web photos; drawn frames; 3D render look; a likeness other than Dario's; hands as the subject; a metaphor loosely tied to the words; a setting used before; a third office or boardroom (both used: ch2 desk, ch3 laptop); more than one rocket (ch4, SpaceX line) or one hourglass; any claim that the maker is independent of Anthropic.

**Prompts.** Write what IS seen: subject, count, place, light, view. Worked on SpaceX: "seen from behind", "drone view of ... at golden sunset", "very close", "blank plain spines", "no hands". Failed: a sentence about rockets in every prompt (drew rockets everywhere; name a thing only if wanted); asking for pages, screens or signs (fake lettering: say "completely blank"); hands holding papers or tools (bent); bare metaphors (rejected as off-subject); repeats of server racks, hourglasses, paper stacks, hands on circuit boards, satellites.

**Lessons from the 16-picture sample (30 Dec 2026; follow them in every prompt).**
- Interiors: name the materials, colours and light (panelled wood, marble, brass, lamps). A bare "empty corridor" or "room" comes back as a flat yellow 3D render.
- The shop: say "deep bottle green" and "brass" in EVERY shop prompt, or the doors come back teal, yellow or white.
- Receipt: "a narrow strip of thin cream till receipt tape"; "paper ribbon" drew a giant paper roll.
- Object close-ups on a counter: nothing behind them but plain wood or wall (a market or shop setting drew a lettered sign).
- No cars, vans or lorry cabs (badges and number plates); plain trailers or hand carts. Shop windows hold plain pottery only, no cards. People: plain coats, bare heads.
- Hands: hide them behind the body or keep the person distant; never two people working on one object.
- Portraits come back right of centre whatever is asked: say so, and put the text on the left (at: L). Check the corners for signature-like marks.
- One painted Dario in the whole film: the same description and brushwork every time; compare each new portrait with an_p03_04 and an_p15_01 before it is used.
- Night interiors: ask for soft neutral lamp light and calm colours; "brass lamps glowing" turned a corridor strong yellow.
- Coins: "smooth blank-faced gold coins"; plain "gold coins" came back with heads and pseudo-lettering even when "smooth" was asked beside them.
- Queues: ask for the view from the back of the line, one behind another; "seen from behind along a wall" drew men side by side facing the bricks. Shop doors: "clear glass with nothing on it", or a paper notice with fake text appears.
- Number pictures: number_style is set by join_scenes.py from what is drawn (graphic: bars, gauge or big figure; words: big card, rolling digits, timeline bar, small label); page2.html O.tag draws the last three differently.
