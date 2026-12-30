# Handoff: art-director to source-researcher (30 Dec 2026)

1. **Done:** scene plan in `visuals/parts/`; seven pictures want a public-domain or CC0 archive photo, each needing a `visuals/sources.yaml` row and the file `visuals/archive/<id>.jpg` (landscape, 1920 wide or more, no logo or emblem as the subject, no identifiable person as the subject):

| id | Words it covers | Where to look | Search words |
|---|---|---|---|
| an_p11_01 | "As for who got that money..." | Wikimedia Commons; LoC Highsmith | Securities and Exchange Commission headquarters building Washington |
| an_p13_01 | "One of its backers came up..." | Architect of the Capitol; LoC Highsmith | United States Capitol summer exterior |
| an_p15_04 | "and a month later..." (January 2021) | Wikimedia Commons (CC0 or PD) | San Francisco street winter morning |
| an_p16_04 | "and sentenced to 25 years" | Wikimedia Commons; LoC | Daniel Patrick Moynihan United States Courthouse Manhattan |
| an_p38_01 | "One very powerful user..." | DVIDS; Wikimedia Commons (US DoD) | Pentagon aerial view |
| an_p39_07 | "A California court ruled..." | Wikimedia Commons (PD or CC0) | Phillip Burton Federal Building San Francisco |
| an_p39_08 | "In Washington, an appeals court..." | Wikimedia Commons; LoC Highsmith | E. Barrett Prettyman Federal Courthouse |

2. **Checks run:** `python3 visuals/join_scenes.py`: 0 FAIL. No search was run and no photo has been seen.
3. **Open doubts:** which courthouse heard Bankman-Fried (Moynihan is my recollection, check it) and which the California case (check the court of the 27 August 2026 ruling); a wrong building must not be shown.
4. **For the next stage:** where no suitable photo exists, say so: the art-director drops `arch:` and the picture is made, credited ILLUSTRATION.
5. **Definition of done met:** no; the plan's chapters 3 and 4 are another art-director's and may add archive photos.
6. **Suggestion:** none
