# Redesign: the stall monitor in area status (`stall.py`, `step_beat.py`)
Why: two reviews of this change found REAL faults. Fixing each finding where it showed had left the causes: a command rebuilt from a check's name, time
limits that did not add up, "new" guessed from age, a wrapper whose own output sat on the command's path, and advice to delete.
## Goal
Find hung or stuck work and say how to unstick it, without ever costing money, losing work, or calling something fine that was not read.
## Non-goals
Stopping or relaunching work, merging, booking costs, removing files. The restart rule's known gap (a restart that keeps the Claude worker's pid) is a follow-up.
## Invariants, and the test in `tests/test_stall.py` that holds each (names without `test_`)
1. A collect command is printed only if every job of that exact check has its own OPEN record with a job id, so running it adopts and launches nothing; a suite
   keeps its `--shards N`; otherwise "collect with the SAME command you launched". (`the_printed_collect_command_launches_nothing`,
   `it_launches_nothing_even_when_the_checkout_changed_since`, `no_command_when_a_job_of_the_suite_is_missing_or_already_closed`,
   `no_command_for_any_other_kind_or_an_unsure_one`, `the_other_paid_commands_launch_nothing`) It carries `YS_PAID_JOBS=off`: it collects and cannot launch,
   also pasted later (`a_pasted_collect_command_cannot_launch_after_the_record_closed`). No launch line while any suite for that commit is open; otherwise the
   queued-run line says it launches (`a_queued_run_does_not_print_a_launch_while_its_suite_is_open`, `an_open_one_job_suite_silences_the_launch_line_too`).
2. Local sources run and print first. Each remote source has a deadline, inside a check budget, inside the loop's limit; a stopped check keeps what it printed.
   (`the_limits_nest`, `two_silent_services_cannot_lose_the_local_findings`, `a_check_the_loop_has_to_stop_keeps_what_it_had_printed`)
3. A source that cannot be read is UNKNOWN and the run is not green, on the schedule too. One exception: GitHub's "mergeable not worked out yet" waits for its
   own limit. (`one_bad_answer_hides_nothing_else`, `no_hub_client_is_unknown_never_fine`, `mergeable_unknown_is_asked_again_and_never_fine`)
4. `--new-since FILE` keeps no state but the file the caller names: a damaged file makes everything new; keys are kept when a source was unread.
   (`only_a_stall_that_was_not_there_before_is_red`)
5. A failure of step_beat's own output or step file never changes the command's result. Stopping a command silent past its limit is its job, not covered here.
   (`step_beat_never_fails_its_command_over_its_own_output`, `the_step_file_never_stops_the_work_it_reports`)
6. No folder, media or work file is deleted, and no command to delete one is printed. (`scratch_is_listed_and_nothing_is_ever_deleted`)
   `--fix` frees a ship or heavy lock only when its record reads in full and its holder is seen gone (`fix_keeps_a_heavy_lock_whose_record_has_wrong_values`,
   `fix_keeps_a_ship_turn_unless_the_holder_is_seen_gone`). No `rm` of a heavy lock is printed (`the_heavy_lock_is_never_offered_for_rm`); a damaged
   paid-job record is shown and kept (`a_half_typed_paid_record_never_frees_the_launch_line_or_counts_as_booked`). `kill` is only printed, never run by the check.
7. `--fix` never kills, launches or cancels a paid job, merges or writes a tracked file. (`fix_writes_no_cost_row_and_launches_nothing`, `a_real_red_is_never_re_run`)
## States of one item
fine -> stalled (past its limit, or its holder dead) -> fine or gone. "unknown" is separate and never turns into fine without a successful read.
## Failure cases
| Case | Result |
|---|---|
| GitHub or Hugging Face silent or erroring | UNKNOWN for that source; local findings already printed |
| limits file or git unreadable | exit 2, nothing called fine |
| loop not running or report older than 10 min | `latest`, `state.py show`, `engine.py board` say so |
| loop's check stopped, killed or crashed | the partial report is kept; `latest` says the check did not finish |
## Not covered
Nothing pushes a local stall to anyone: the main chat reads `stall.py latest` at each wake-up. The GitHub schedule uses `--new-within 20` (age), not `--new-since`. `check --github` does not see the paid records, so it can print the launch line while a suite is open. B12a: a step of the same name stalling in a second worktree is not marked NEW; it is still listed.
## What is removed
Deriving a collect command from a check's name alone, the `tail` collect command, scratch patterns and every scratch delete command, unbounded hub and GitHub waits.
