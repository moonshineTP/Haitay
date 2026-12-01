---
title: Audit of milestone 30-11
project: Haitay (HUST IT4735)
auditor: QA seat, independent of the lead session
auditees: [Project 30-11 lead, Wokwi simulation 30-11]
pin: b11ac6ba8da5e1844462b8526100552e5c19f324
pin_tree: a3e52768f768f280835c6c6ecbeb7ddfbe4febf9
pin_time: 02-12-2026 00:47 +07
window: origin/main..pin, 77 commits from dabc7f9
last_green_gate: G6 at 861a8d3, 29-11-2026 14:47 +07
export: tmp/audit/b11ac6b/
opened: 02-12-2026 00:55 +07
status: open, verdict rule pending
tags: [audit, qa, milestone-30-11]
---

# Audit of milestone 30-11

This ledger judges the 77 commits of milestone `30-11` at one pinned SHA. Every command below runs from `Haitay/`, and the checks themselves run inside the export, so the live tree stays as its owners left it.

## Verdict rule

The words are fixed here, and the bar is the lead's. Because the rule is written before the first check, neither a producer nor the auditor can bend it to fit the evidence.

| Verdict | Meaning |
|---|---|
| CONFIRMED | The command reproduced the claim on the pin |
| REFUTED | The command ran and contradicted the claim |
| UNVERIFIED | No command settled it inside the time box; the command is quoted, ready to run |

| Severity | Consequence |
|---|---|
| blocker | Defined by the lead below |
| major | Fixed, or owned with a date, before gate SG3 |
| minor | Recorded in the open-items register |

> TODO(human): write three to five lines that say what makes a finding a blocker, and what a blocker stops (the merge of PR #3, the next gate, or a single package).

## Findings

| ID | Auditee | Lens | Severity | Claim | Command | Output | Verdict | Owner |
|---|---|---|---|---|---|---|---|---|

## Leads on entry

These twelve leads came up while the plan was drawn, so each one enters as unverified and leaves through the findings table.

| # | Lead | Lens |
|---|---|---|
| 1 | 57 commits since the last green gate; `.jidoka/ledger.json` untouched since 29-11 | L5 |
| 2 | `e0a196d` is titled "BOM-MAP names its source" yet carries the 376-line `scripts/wokwi_layout.py` and a pin remap staged by another session | L4 |
| 3 | The pin remap was pushed before run 4 verified it; `68a74a8` records that the pin table of chapter 5 now disagrees | L1, L3, L6 |
| 4 | Commits dated 01-12 and 02-12 sit on branch `30-11`, after that milestone closed | L4 |
| 5 | The deck has 18 pages while G6 C8 fixed 19; the packet's C11 row reads "Bảo 8, Minh 9" while `AGENTS.md` reads `B9` and eight packages for Minh | L0, L3 |
| 6 | `code/wokwi/RESULTS.md:78` says run 2 is still waiting, though its results start at line 98 | L3 |
| 7 | Unstaged edits changed hands without a note on 01-12 and 02-12 | L4 |
| 8 | Four deck lines carried as debt since 29-11 | L5 |
| 9 | The flash ring has no check on real hardware, though the deck names sector erase as the top risk | L1, L5 |
| 10 | The Wokwi session wrote the acceptance conditions for its own child sessions | L5 |
| 11 | `0ca3be5` records that the deck promises a status light the device lacks | L3 |
| 12 | Four rows the feed audit left with the lead: `README.md:61` and `AGENTS.md:20` call the feed append-only, the SG3 to SG5 dates of `ledger/milestone-W48.md:134` differ from the feed, the GATT commands of package G5 at `ledger/milestone-W48.md:142` differ from the shared contract, and the milestone labels M1 to M4 collide with Minh's package codes | L3 |

## Open items

| Item | Owner | Since | Source |
|---|---|---|---|
