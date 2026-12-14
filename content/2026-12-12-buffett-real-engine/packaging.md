# Packaging worksheet: How Warren Buffett Turned Insurance Into $176 Billion (title A; title B: The Real Engine Behind Warren Buffett's Fortune)   (process: channel/PACKAGING.md)

The pilot was packaged on 12 Dec 2026, before this process existed; this sheet records what was decided and what the
13 Dec 2026 checks found and Albert decided. `python3 pipeline/qa/package_check.py content/2026-12-12-buffett-real-engine`: 0 FAIL.

## 1. Evidence
- The first title (now title B) and the first thumbnail chosen by Albert on 12 Dec 2026 from the faceless-finance study; on 13 Dec the researched title became A and both thumbnails were remade (sections 2-3) (research/2026-12-11_faceless-finance-study.md).
- Closest rival: "Buffett History" storybook thumbnail, 929K (CONTENT_GUIDE.md section 4): Buffett drawn, arms crossed.
- The three searches: "how did warren buffett get rich", "berkshire hathaway insurance float", "buffett's alpha" (UPLOAD.md).

## 2. Titles (title.py, 13 Dec 2026)
| Candidate | Score | Status |
|---|---|---|
| How Warren Buffett Turned Insurance Into $176 Billion | 94 | **Title A** (Albert, 13 Dec 2026) |
| The Real Engine Behind Warren Buffett's Fortune | 76-80 | **Title B** (the original, 12 Dec) |
| The Hidden $176 Billion Behind Warren Buffett's Fortune | 94 | not used |
| How Buffett Got Paid to Hold $176 Billion | 94 | not used (drops "Warren") |

## 3. Thumbnails (Albert, 13 Dec 2026: Buffett's name on both; each paired with the title it doesn't repeat)
| | Words | Shown with | Lint | Scene | Face | File |
|---|---|---|---|---|---|---|
| A (layout 6) | BUFFETT'S SECRET / $176 BILLION | title B | PASS | coin mountain crop, arrow | 7 thinking | thumbnail/thumbnail.png |
| B (drawn scene) | BUFFETT'S / OTHER PEOPLE'S MONEY | title A | PASS | caricature of Warren Buffett, arms crossed, beside a brass engine pouring gold coins (drawn, R6) | 6 money eyes | thumbnail/thumbnail-b.png |
- Was (12 Dec): A said "IT WASN'T LUCK... / THIS WAS THE REAL ENGINE" with a $176B tag: it repeated the title and had 8 words.
- B scene: klein4, style reference office_1964.jpg, prompt recipe in PACKAGING.md; picked from 2 drafts for the most
  recognisable face. Phone-size check (320 px): words readable, Buffett recognisable; the length badge covers only the
  Analyst's sweater; no fake lettering.

## 4. Description, tags, hashtags, chapters
All in metadata.json and UPLOAD.md: package_check 0 FAIL. Hashtags #WarrenBuffett #BerkshireHathaway #Investing.
Chapters v6 (8). Pinned comment in UPLOAD.md.

## 5. A/B test log
| Started | Test | Options | Ended | Result | Watch-time shares |
|---|---|---|---|---|---|
| (when public) | title and thumbnail pairs | 1 = title A + thumbnail B; 2 = title B + thumbnail A | | | |
