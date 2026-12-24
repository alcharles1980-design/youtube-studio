"""A test file split into parts, so CI can run it in more than one shard (scripts/ci_shards.py, docs/SHIPPING.md).
The file declares `CI_PARTS = n` at module level, makes `PART = ci_part.Part()`, asks `PART.takes()` once for EVERY case, in the same order in
every part, and calls PART.report() before it exits. Part i of n takes case k when k % n == i - 1; where the cases differ a lot in length, takes(g) says instead which group a case is in
(group g goes to part g % n + 1). Every part still counts every case, so the proof is the same. With no CI_PART in the environment (a run by
hand, the unsharded check, cloud_checks `tests`) every case is taken. The report line is how tests/check_repo.py and the gate job prove that the
parts together ran every case exactly once."""
import os, re


class Part:
    def __init__(self, spec=None):
        spec = os.environ.pop('CI_PART', '') if spec is None else spec      # popped: what this test starts runs whole
        m = re.fullmatch(r'(\d+)/(\d+)', spec or '1/1')
        if not m or not 1 <= int(m.group(1)) <= int(m.group(2)): raise ValueError(f'bad CI_PART {spec!r}: give i/n with 1 <= i <= n')
        self.i, self.n = int(m.group(1)), int(m.group(2))
        self.seen = self.ran = 0

    def takes(self, group=None):
        """-> is the next case this part's? Call once per case."""
        mine = (self.seen if group is None else group) % self.n == self.i - 1
        self.seen += 1; self.ran += mine
        return mine

    def report(self):
        if self.n > 1: print(f'ci-part {self.i}/{self.n}: ran {self.ran} of {self.seen}', flush=True)
