Area: V5 film branch, tool changes after the limits review (video/spacex-v5-build)
REAL findings: 0
Reviewed: dffcae9012213d879262a77ad2addb476ad28667 (change = 1395b19a..dffcae90 in pipeline/publish/publish_prep.py, pipeline/qa/scene_plan.py and their tests)

| id | label | finding | proof |
|---|---|---|---|
| N1 | safe-but-noted | publish_prep's two helpers follow scene_plan.has() (the file exists), not filmed(): an older video with an unused SCENES.yaml would lose its 4 s tail. None exists today. | reading; block() before and after on every content folder: Buffett and NVIDIA identical |
| N2 | safe-but-noted | The local rev5 page predates the bar-order fix. | the showrunner looked at the finished film at 6:40 to 6:46: 2023, 2024, 2025 in order |

Length 936.65 s computed against 936.53 s of audio; ad breaks and captions agree. tests/test_v5_scene_tools.py, tests/test_scene_check.py and tests/test_pipeline_round2.py pass.

Verdict: PASS
