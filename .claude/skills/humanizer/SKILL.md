---
name: humanizer
description: >-
  Strict copyedit that takes AI-sounding patterns out of a Capital Unwrapped
  script, description or post without changing any fact. Use after ai_tells.py
  and before the fact check, when text sounds written by an AI, or when Albert
  says humanize, "sounds like AI" or "make it sound natural".
version: 1.0
last_verified: 2026-12-27
---
> **Upstream:** github.com/blader/humanizer 5.0.2, commit 772ddef0, MIT (`LICENSE`), copied unchanged as `UPSTREAM.md`. Added on Albert's word, 27 Dec 2026 22:47 ET. Read in full first: text only, nothing to run.

# Humanizer: our rules win over UPSTREAM.md

1. **Strict copyedit.** Use only what the draft and `claims.yaml` say. UPSTREAM's step "you can add a fact you know to be true" does NOT apply here.
2. **Never touch** a number, date, name, quote, source, a hedge that carries meaning ("the filing says", "about"), or our required wording (`channel/RULES.md`, KNOWN-WRONG list).
3. **It is spoken text.** Short lines, questions and deliberate pauses stay: UPSTREAM's rules on fragments and on headings, bold, dashes and quote marks are for the page, not for narration.
4. **Order:** scriptwriter's draft -> `python3 pipeline/qa/ai_tells.py script.md` -> this pass -> `ai_tells.py` again -> cold review -> fact check on the text as it now stands.
5. **Output:** the changed lines only, before and after, each with the pattern it fixes. A line that is fine is left alone.
6. It fixes wording, not a flat voice: that is the voice plan and the monotony check.
