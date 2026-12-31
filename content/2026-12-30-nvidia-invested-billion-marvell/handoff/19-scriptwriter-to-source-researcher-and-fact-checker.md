# Handoff: scriptwriter to source-researcher and fact-checker (31 Dec 2026, draft 9)
1. **Done:** draft 9 of `script.md` (= `drafts/script_draft9.md`), 2,849 spoken words, every one the same as draft 8. Picture notes only:
   - **Finding-1, REAL:** the jury card shows the finding and the patents, no sum. We hold no court record.
   - Finding-2: Hurlston's reply comes up at the same moment as the analyst's line and stays to its end. Finding-4: the small print naming the share count is marked "never left out" on both cards. Finding-5: "FOUR THAT HOLD A STAKE OR A RIGHT".
   - Finding-3: not fixed. No saved file defines "enterprise value", so it needs a new row (below).
   **Every other card that says what a court, regulator or other party decided or said:**
   - From that body's own record: SEC settlement (c118, c119, SEC release 2019-175); Nvidia's competitor list (c23) and its line on the cash (c11); Broadcom on the TPU (c62); Nvidia's money in Lumentum (c37, c38; Lumentum's filing); Huang's words (c16, c18, c21, c273 to c276, recordings); Tom's Hardware (c27, c28).
   - From a paper of both parties: the 750 million settlement (c112, joint release); Cavium's terms (c144, c262); both shareholder votes and the 33 percent (c52, c200, joint prospectus).
   - From one party's paper only: **Marvell's** for Google's agreement and right (c60, c61, c63 to c67, c72), Amazon's (c81, c83), the unnamed customer's (c84), the 22 and 46 percent (c230, c231), and Mattel's choice of its chip (c132, shown as Marvell's own release). **Lumentum's** for Nvidia's purchase promise and the use of the money (c39, c260). Each names that filing as its source; none gives a finding or a sum as the other side's own words.
   - The UBS analyst and Hurlston (c203, c258, c259): a transcript Marvell filed. The card now says so.
2. **Checks run:** `contract_check.py --stage script` 0 FAIL, 20 WARN; `ai_tells` must-be-empty lists empty; `safety_check` 0 FAIL; `precheck.py --stage script`: run on this commit.
3. **Open doubts:** none new.
4. **For the next stage:** source-researcher: a caution in c111's note, and a sourced row for "enterprise value" behind c145. Story-editor: `outline.md` line 97 still plans the 1.54 billion on that card.
5. **Definition of done met:** yes.
6. **Suggestion:** none.
