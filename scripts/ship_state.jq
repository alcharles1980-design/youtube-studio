# The one verdict ship.sh reads from GitHub's runs of a commit (PILOT_LESSONS 211; 21 Dec 2026). Input: the JSON of repos/R/actions/runs?head_sha=SHA.
# Args: --arg n <check name> --arg ev <the event to wait for: pull_request | push>. Output: "<verdict> <run id of the run it judged> <status>/<conclusion>".
# Only "success" is green: failure, timed_out, action_required, startup_failure, stale, skipped, neutral and anything else that is completed are red, named with their conclusion.
# verdict: missing (no run of that name/event yet) | pending (the NEWEST run of the event has not completed) | cancelled (the newest run of the event was cancelled and nothing newer exists) | red | green.
# Only the newest run of each event counts: an older run that was cancelled because a newer commit or run superseded it can no longer make the line read "pending" after the work is merged.
[.workflow_runs[]? | select(.name == $n)] as $all
| ($all | group_by(.event) | map(max_by(.id))) as $latest
| ([$latest[] | select(.event == $ev)] | first) as $mine
| (([$latest[] | select(.status == "completed" and .conclusion != "success" and .conclusion != "cancelled")] | first)) as $bad
| if ($all | length) == 0 then "missing 0 none"
  elif $bad != null then "red \($bad.id) \($bad.status)/\($bad.conclusion)"
  elif $mine == null then "missing 0 none"
  elif $mine.status == "completed" and $mine.conclusion == "cancelled" then "cancelled \($mine.id) completed/cancelled"
  elif $mine.status != "completed" then "pending \($mine.id) \($mine.status)/none"
  elif ([$latest[] | select(.status != "completed")] | length) > 0 then "pending \(([$latest[] | select(.status != "completed")] | first).id) \(([$latest[] | select(.status != "completed")] | first).status)/none"
  else "green \($mine.id) completed/\($mine.conclusion)" end
