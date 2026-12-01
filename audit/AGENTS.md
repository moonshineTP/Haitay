# audit/

The ledger of the QA seat, which is independent of the lead session. Only the QA session writes here, and every other session reads.

- One ledger per milestone, `audit-<milestone>.md`, with raw command output in `evidence/` and the helper scripts of its checks in `checks/`. The ledger's evidence index maps each finding ID to its files.
- `MANIFEST.sha256` lists every other file of this folder. The repository stores text with LF, so the manifest hashes LF bytes: before it is built, `grep -rlU $'\r' audit` must print nothing.
- A hand-over is proved on the committed bytes with `python -I audit/checks/verify_manifest.py <commit>`, and on a checkout with `sha256sum -c audit/MANIFEST.sha256`, both from `Haitay/`.
- A verdict word answers the claim cell: a row whose claim is a rule reads REFUTED when the rule was broken, and a CONFIRMED row carries no severity.
- Gate-end: one critic on Opus tries to overturn the draft before it goes out, and the ledger records what moved.
- Pin rule: an audit judges one pushed SHA of the milestone branch, exported with `git archive` into `tmp/audit/<sha>/`. The live tree is never the target.
- Evidence rule: a verdict needs a command that runs from `Haitay/` and the output it gave. A session's own report counts as a claim.
- Bar rule: the verdict rule of a ledger is locked, with its time, before the first check runs. The group lead writes it; when he hands it back, as he did on 02-12-2026, the QA seat derives it only from rules that pre-date the ledger (`.jidoka/abnormalities.md`, the team decisions, the hard invariants).
- Verdict words are CONFIRMED, REFUTED and UNVERIFIED. Severity words are blocker, major and minor.
- Additive only: an audit creates files in this folder and changes nothing else. The Wokwi host commits this folder by pathspec, and the hand-over quotes the SHA-256 of each file.
- Findings reach an auditee as one batch message per ledger.
- A closed ledger stays as it closed. Rows that later commits close are re-run and recorded in `recheck-<milestone>.md`.
