# 68: scriptwriter -> voice-producer, art-director and the fact reviewer (1 Jan 2027, script draft 14, the hook only)

1. **Done:** "at 83 dollars each" is out of the spoken hook (the card keeps $83, THE LISTING PRICE); c107's says emptied. Amodei's own sale is its own paragraph, same words, so body paragraph numbers match the picture plan again (drafts 12 and 13 had shifted them by one). `voice/lines.json` rebuilt: the hook's 11 lines are new, the body lines are identical to before.
2. **Checks run:** contract_check --stage script, precheck, ai_tells, fact_diff (`audits/2027-01-01_fact_diff_draft13_to_14.txt`): results in the commit's report.
3. **Open doubts:** length is an estimate, 68 to 71 s.
4. **For the next stage:** voice the whole hook from `voice/lines.json`; hook_sentences, hook_words, hook_takes and hook_mix still hold draft 11. Hook pictures: notes 65 and 67, with paragraph 3 = his sale, 4 = the promise, 5 = the quote.
5. **Definition of done met:** yes for the draft; the fresh fact review is still to run.
6. **Suggestion:** NEW: a check that fails when a script change shifts the body paragraph numbers under an existing picture plan.
