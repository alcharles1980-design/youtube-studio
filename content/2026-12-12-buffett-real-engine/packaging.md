# Packaging worksheet: The Real Engine Behind Warren Buffett's Fortune   (process: channel/PACKAGING.md)

The pilot was packaged on 12 Dec 2026, before this process existed; this sheet records what was decided and what the
13 Dec 2026 checks found. `python3 pipeline/qa/package_check.py content/2026-12-12-buffett-real-engine`: 1 FAIL (thumbnail A, below).

## 1. Evidence
- Title and thumbnail A chosen by Albert on 12 Dec 2026 from the faceless-finance study (research/2026-12-11_faceless-finance-study.md).
- Closest rival: "Buffett History" storybook thumbnail, 929K (CONTENT_GUIDE.md section 4): Buffett drawn, arms crossed.
- The three searches: "how did warren buffett get rich", "berkshire hathaway insurance float", "buffett's alpha" (UPLOAD.md).

## 2. Titles (title.py, 13 Dec 2026)
| Candidate | Score | Status |
|---|---|---|
| The Real Engine Behind Warren Buffett's Fortune | 76-80 | **Title A** (Albert, 12 Dec; kept because the upload package was ready) |
| How Warren Buffett Turned Insurance Into $176 Billion | 94 | proposed **title B**, awaiting Albert |
| The Hidden $176 Billion Behind Warren Buffett's Fortune | 94 | alternative |
| How Buffett Got Paid to Hold $176 Billion | 94 | alternative (drops "Warren") |

## 3. Thumbnails
| | Words | Lint with title A | Scene | Face | File |
|---|---|---|---|---|---|
| A (layout 6) | IT WASN'T LUCK... / THIS WAS THE REAL ENGINE | **FAIL**: repeats "real engine" and has 8 words | coin mountain photo-crop, $176B tag | 7 thinking | thumbnail/thumbnail.png |
| B (drawn scene) | OTHER PEOPLE'S / MONEY | PASS | caricature of Warren Buffett, arms crossed, beside a brass engine pouring gold coins (drawn, R6) | 6 money eyes | thumbnail/thumbnail-b.png |
- Proposed fix for A, awaiting Albert: lead "IT WASN'T LUCK..." and key "$176 BILLION" (lint PASS: no repeat).
- B scene: klein4, style reference office_1964.jpg, prompt recipe in PACKAGING.md; picked from 2 drafts (the third
  request failed) for the most recognisable face. Phone-size check (320 px): words readable, Buffett recognisable; the length
  badge covers only the Analyst's sweater, not his face; no fake lettering.

## 4. Description, tags, hashtags, chapters
All in metadata.json and UPLOAD.md: package_check PASS (first two lines carry 2 of 3 searches fully, "buffett's alpha" in line 2's study name).
Hashtags #WarrenBuffett #BerkshireHathaway #Investing. Chapters v6 (8). Pinned comment in UPLOAD.md.

## 5. A/B test log
| Started | Test | Options | Ended | Result | Watch-time shares |
|---|---|---|---|---|---|
| (when public) | title and thumbnail pairs | 1 = title A + thumb A; 2 = title B + thumb B | | | |
