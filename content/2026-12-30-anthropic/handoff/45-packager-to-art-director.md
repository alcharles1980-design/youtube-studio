# 45: packager -> art-director (31 Dec 2026, four NASA credits)

1. **Done:** the four NASA credit lines are in the description (metadata.json, UPLOAD.md). All four photographs accepted: iss067e102153, GSFC_20171208_Archive_e002034, e002030 and e002027.
2. **Checks run:** archive_sources.py: PASS at render and at --stage upload. package_check.py: photo credits PASS; 1 FAIL (chapter times wait for the film), 2 WARN (money figure in the title only, both pairs). precheck --stage pictures: not finished, stopped at 100 s.
3. **Open doubts:** "Photo: NASA, December 2017" on screen (SCENES.yaml, sources.yaml) is the archive date. NASA's metadata.json for each of the three Discover photographs says DateTaken 3, 4 and 5 May 2010. The description states both dates.
4. **For the next stage:** art-director: change those three credit lines to "Photo: NASA, May 2010" before filming, and tell the packager, because the archive check matches the description word for word.
5. **Definition of done met:** yes for the credits; the package itself still waits for the film.
6. **Suggestion:** NEW: take a NASA photograph's date from metadata.json DateTaken, not the search API's date_created (three wrong dates here).
