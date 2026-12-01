---
title: Re-check of audit 30-11
project: Haitay (HUST IT4735)
ledger: audit-30-11.md, closed 02-12-2026 02:50 +07 on pin b11ac6b
recheck_refs: [040a1cf, af5e280, 311442a]
run: 02-12-2026, 02:57, 03:22 to 03:26 and 03:38 to 03:42 +07
status: no blocker of the ledger stands on PR #3 at 311442a; L3-7 fixed at d903909, and the lead's waiver of 03:30 +07 stays on file
tags: [audit, qa, milestone-30-11, recheck]
---

# Re-check of audit 30-11

The ledger stays as it closed, so this file records what later commits closed. Each row re-runs the command of its ledger row at a later SHA, read with `git show` or built from a `git archive` of that SHA. The raw output sits in `evidence/recheck-040a1cf.txt`.

## Result

All three blockers are closed: two at `040a1cf`, and the third, L3-7, at `d903909`, three minutes after the lead had waived it in writing (section "Waiver"). Hence no blocker of the ledger stands on PR #3 at `311442a`, and the merge is the lead's to make.

| Row | Was | Command at the later SHA | Output | Now |
|---|---|---|---|---|
| L3-11 | blocker (B1) | `git show 040a1cf:presentation/checkpoint1.tex \| grep -n '45 đến 400\|70~ms'` | line 614 reads "điển hình 70~ms, tối đa 500~ms"; the old figure has 0 hits | CLOSED at `c157f3a` |
| L0-C8 | blocker (B3) | `git archive 040a1cf presentation`, then `latexmk -pdf -outdir=build checkpoint1.tex`; `grep -n Overfull build/checkpoint1.log`; `pdfinfo` | exit 0, 18 pages, 7 overfull boxes, the largest a vbox of 4.79 pt and an hbox of 3.00 pt | CLOSED as a blocker at `c157f3a`: the 5 pt bound of C8 holds again. The 19 pages of C8 is a retired bar, since `presentation/AGENTS.md:10` has fixed 18 pages since 30-11 (`3cbb33e`); restating it in a gate is L5-1, which stays open |
| L3-7 | blocker (B2), waived at 03:30 | `git show 311442a:code/wokwi/sketch.ino \| grep -n lastAck`; `git archive 311442a code scripts`, then `python -I code/sim/test/core-logic-check/check.py`; SHA-256 of the sketch on the public project, read at 03:40 +07 | `lastAck` is assigned once, at line 410, inside the reader of `ACK <seq>`, and `dumpUnsynced()` no longer moves it; 20/20 host checks, with C11, C19 and C20 on the new rule; the public project holds the same sketch, `76e7bdbf144a55d8` | CLOSED at `d903909`. Run 7 on the site is recorded at `RESULTS.md:173` and was not replayed here |
| L3-13 | major | `git show 040a1cf:presentation/checkpoint1.tex \| grep -n 'sim/'`; same for `ledger/haitay-ledger.tex`; `git ls-tree --name-only 040a1cf code/sim/test/` | deck line 510 and sheet lines 106, 107 print `code/sim/test/run_*.py`, and the files exist | CLOSED at `c157f3a` and `8de3968` |
| L3-15 | major | `git show 040a1cf:ledger/milestone-W48.md \| grep -n 'Dựng GATT'`; same for `chap3/management.tex` | G5 reads "SYNC, ACK, SET_TIME" in both; WIPE stays in G7 (packet line 144); the committed report PDF shows the new wording | CLOSED at `8de3968` |
| L3-23 | major | `git show 040a1cf:writing/chapters/chap4.tex \| sed -n 641p` | the sentence now says the ST7789 exists on Wokwi only as a community part by one author, so the sketch uses the stock ILI9341, which is what `BOM-MAP.md:14` records; the old sentence has 0 hits and the committed PDF carries the new one | CLOSED at `8de3968` |
| L3-12 | minor | `git show 040a1cf:presentation/checkpoint1-script.md \| sed -n 109,110p`; `grep -n SESSION_MIN scripts/slide_figs.py` | the bullets speak of 63 solves in 210 minutes and of 1,280 mAh with 56% left; "60 phút" and "512 khe" are gone | CLOSED at `8de3968`. The new figures 4,353 s, 607 mAh and 79% were not re-derived, since `slide_figs.py` was not run here |
| L3-5 | minor | `git show af5e280:code/wokwi/LAYOUT.md \| grep -n 'SCK and MISO'` | line 123 names GPIO 12 and 13 as the variant's own SCK and MISO | CLOSED at `af5e280` |
| L3-4 | minor | `git show af5e280:code/wokwi/RESULTS.md \| grep -n '^# \|waiting for a turn\|six rows\|55 lines'` | title "Wokwi run results"; the waiting sentence is gone; "six rows" at line 135; "55 lines" at line 121 | CLOSED in four of five places; run 3 keeps no section by the owner's choice, since lines 117, 137 and 171 tell it |
| L6-1 | confirmed | SHA-256 of the Overleaf editor text, read at 03:25 +07; `git show 040a1cf:presentation/checkpoint1.tex \| sha256sum` | 636 editor lines, 26,774 bytes, `2856df8588a80af8` on both sides | CONFIRMED again: the fixed deck is the one on Overleaf |

## Waiver

The ledger named two exits for L3-7, a serial acknowledgement or a written waiver, and the lead chose the second in the QA session.

| When (+07) | Row | The lead's words | Scope, as the auditor reads it |
|---|---|---|---|
| 02-12-2026 03:30 | L3-7, blocker (B2) | "à ko miễn bằng văn bản thôi làm gì phức tạp" | The blocker is lifted for PR #3, and the Wokwi sketch stays as it is (`lastAck = head` at line 370 of the head). The row itself stays REFUTED, because a waiver accepts a fact and does not change it. The hard invariant of `code/AGENTS.md:28` binds the real firmware as before |

The lead session copied the waiver into the jidoka register at `b924cde`. The fix landed in the same minute (`d903909`, 03:33 +07), so the waiver stays on file and has nothing left to cover.

The rest of the Wokwi side holds at `311442a` as well: 17 of 17 scenarios, the six ablations with their stored JSON, 12 of 12 ingest checks, a clean layout check and seven demo cases.

## What stays open

| Row | Severity | Waits on |
|---|---|---|
| Leftovers of the L3-7 fix | minor | Wokwi host: `code/sim/test/README.md:21` still says eighteen host checks where the harness has 20, and `sketch.ino:110` still calls `lastAck` a stand-in. Hưng: the talk script has no ACK step, so a presenter sees the ring hold after Sync, and chapter 4 does not yet name the acknowledgement line |
| L3-14, L3-17, L4-2, L5-1 | major, minor, major, major | decisions of the lead: gate dates, board variant wording, milestone branch, a gate for the work since G6 |
| L3-2, L3-3 | major | Giang's pin map: the MPR121 interrupt and a row for the lamp on GPIO 38 |
| L4-1 | major | a rule, commit by pathspec, already followed in `a0540e4`, `44243e2` and `af5e280` |
| the other minor and unverified rows | minor | the open-items register of the ledger |

The two sessions closed nine rows within forty-five minutes after the ledger went out, each with a commit that names the row, and that is the loop this seat was set up to run.
