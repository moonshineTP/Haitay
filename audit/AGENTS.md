# audit/

The ledger of the QA seat, which is independent of the lead session. Only the QA session writes here, and every other session reads.

- One ledger per milestone, `audit-<milestone>.md`, with raw command output in `evidence/`, one file per finding ID.
- Pin rule: an audit judges one pushed SHA of the milestone branch, exported with `git archive` into `tmp/audit/<sha>/`. The live tree is never the target.
- Evidence rule: a verdict needs a command that runs from `Haitay/` and the output it gave. A session's own report counts as a claim.
- Bar rule: the group lead writes the verdict rule of a ledger before its first check runs.
- Verdict words are CONFIRMED, REFUTED and UNVERIFIED. Severity words are blocker, major and minor.
- Additive only: an audit creates files in this folder and changes nothing else. The Wokwi host commits this folder by pathspec, and the hand-over quotes the SHA-256 of each file.
- Findings reach an auditee as one batch message per ledger.
