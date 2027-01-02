Stamp: wav=0d3b6ad75b458a73a2b93392ce0a78044174ad215cb95c39b998d576647d8d81 sentences=be2feda9b6fc7a6d config=4ea3a3a2890f9ae4 tool=0bebf4ecc12a5edd
Result: FLAT

# Monotony report (a report, not a pass line: every limit is provisional, ours, 24 Dec 2026)

| measure | this narration | limit (provisional, ours, 24 Dec 2026) |
|---|---|---|
| sentences | 184 | - |
| pitch_level_sd_st | 1.626 | >= 1.8 and <= 4.5 |
| pitch_level_p10_p90_st | 3.866 | >= 4.5 |
| pitch_step_median_st | 1.304 | >= 1.5 |
| rate_cv | 0.112 | >= 0.13 and <= 0.3 |
| loudness_sd_db | 0.675 | >= 0.8 |
| long_pause_share | 0.193 | >= 0.12 |
| pause_median_s | 0.42 | - |
| pitch_windows_lively_share | 1.0 | >= 0.9 |
| flat_runs | 1 | <= 0 |

## Limits missed
- pitch_level_sd_st is 1.626 (must be at least 1.8)
- pitch_level_p10_p90_st is 3.866 (must be at least 4.5)
- pitch_step_median_st is 1.304 (must be at least 1.5)
- rate_cv is 0.112 (must be at least 0.13)
- loudness_sd_db is 0.675 (must be at least 0.8)
- flat_runs is 1 (must be at most 0)

## Flat stretches (1; times from the start of the file)
- 13:11.9 to 13:35.7, sentences 147-150: pitch within 0.75 st, pace CV 0.049. Starts: "Sales more than doubled after that, from 4.7 billion dollars that quarter to 11.6 billion "

WARN: pitch jumps over 6 st between neighbours (may sound pasted) at 2:13.7, 7:08.0, 15:24.2, 15:27.2
