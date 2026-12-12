# Playbook: pre-registered experiment

1. **planner**: fill `templates/experiment.yaml` (hypothesis, universe, in-sample and out-of-sample windows, cost $0.005 a share round trip, metric, success bar). Commit it BEFORE looking at any outcome. In the lab, claim an EXP number through the experiment-registration skill.
2. **researcher**: pull the data, paginating to the end. Log the row counts. Estimate the compute cost; above $1, stop and ask.
3. **builder**: run the in-sample test exactly as registered.
4. **verifier**: recompute the headline number independently, and spot-check 3 trades by hand.
5. If the result is negative, investigate before rejecting (a different regime, horizon or universe), and register any follow-up as a new experiment.
6. If the result is positive, run the out-of-sample period with costs.
7. **reviewer**: works from a fresh context. Checks for bias, snooping and the number of variants tried, then grades A–E.
8. **archivist**: record the result in the ledger, the learnings and the handover. Put the standout result in the first line of the report.
