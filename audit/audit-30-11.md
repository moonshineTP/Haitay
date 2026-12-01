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
closing_head: 206a405, read 02-12-2026 02:25 +07 and unchanged at 02:48 +07
closed: 02-12-2026 02:50 +07
status: closed; verdict rule locked 02-12-2026 02:01 +07; three blockers stand at the closing head
verdict: 30 confirmed, 26 refuted (3 blockers, 10 major, 13 minor), 6 unverified
tags: [audit, qa, milestone-30-11]
---

# Audit of milestone 30-11

This ledger judges the 77 commits of milestone `30-11` at one pinned SHA. Every command below runs from `Haitay/`, and the checks themselves run inside the export, so the live tree stays as its owners left it.

## Result

PR #3 does not clear the bar on the pin. Three findings are blockers, and all three still stand at the closing head `206a405`; each has a small exit. The merge belongs to the lead, so a written waiver in `.jidoka/ledger.json`, as he gave for G5 C2 on 13-11-2026, is the other way out.

| Blocker | What stands | Smallest exit |
|---|---|---|
| L0-C8 (B3), Lead | The deck builds 18 pages with an overfull hbox of 17.77 pt and a vbox of 14.33 pt, where gate G6 recorded 19 pages and 2.93 pt | Trim frames 4 and 6 until the log shows nothing above 5 pt, and lock a gate for the 18-page deck |
| L3-11 (B1), Lead | Deck line 614 says a sector erase takes 45 to 400 ms; the datasheet the report cites says 70 ms typical and 500 ms at most | One deck line |
| L3-7 (B2), Wokwi | The sketch frees a record once it is printed, before any PC acknowledges it | An acknowledgement on serial that moves `lastAck`, or the lead's waiver for a prototype with no PC |

| Verdict | Rows | Split |
|---|---|---|
| CONFIRMED | 30 | 13 of the 14 criteria of G6, all 6 reproductions, the 3 live objects, 8 claims and facts |
| REFUTED | 26 | 3 blockers, 10 major, 13 minor |
| UNVERIFIED | 6 | each names the command or the witness that settles it |

| Auditee | Blocker | Major | Minor |
|---|---|---|---|
| Lead | L0-C8, L3-11 | L3-13, L3-14, L3-15, L3-23 | L3-6, L3-12, L3-16, L3-17, L3-19, L3-24, L4-4, L4-5, L5-2 |
| Wokwi | L3-7 | L4-1 | L3-4, L3-5 |
| Shared | none | L3-1 (closed), L3-2, L3-3 (half closed), L4-2, L5-1 | L4-3 |
| Giang | none | none | L3-8 |

The ground under both sessions is sound, and that is the larger half of this ledger. Every check of the simulator and of the host harness reproduces on the pin, down to the stored JSON. The committed PDFs equal a rebuild of their sources, word for word. Overleaf and the public Wokwi project equal the repository at the closing head.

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

The lead handed the bar back on 02-12-2026: the audit "should figure it itself. The data is present and data is all we need." The Wokwi host relayed the ruling, and the words stand in that session's transcript. Hence the bar below is drawn only from rules that pre-date this ledger, and it was locked at 02:01 +07, before the first check ran.

A finding is a **blocker** when it is REFUTED on the pin and meets one of four tests.

| Test | A blocker when | Source rule |
|---|---|---|
| B1 | A graded surface fails to build, or states a number, a pin or a result that its own source contradicts | Stop classes A1 and A2 of `.jidoka/abnormalities.md` |
| B2 | A graded surface breaks a team decision of the root `AGENTS.md` or a hard invariant of `code/AGENTS.md`, or a credential sits in the repository | Stop class A3 |
| B3 | A check that a session reported green fails on the pin | Stop class A6 |
| B4 | An outward action went beyond the scope the lead approved | Stop class A8 |

The graded surfaces are the report in `writing/`, the deck in `presentation/`, their Overleaf copies and the public Wokwi project. A blocker stops one thing, the merge of PR #3 into `main`; work on the branch goes on, and a blocker closes once the same command passes at a later SHA.

Three caps keep the bar narrow. An UNVERIFIED row is never a blocker: by the lead's norm of 02-12-2026 its claim moves to an appendix or takes a visible tag, so it is neither dropped nor overclaimed. A finding about history (commit scope, branch, gate hygiene, stop class A4) is major at most, because history is answered with a rule and never rewound. Drift in an internal file (`ledger/`, `code/wokwi/*.md`, an `AGENTS.md`, the feed) is major when it would misdirect a member's work package, and minor otherwise.

## Moves after the pin

The branch went on while this ledger was open: 21 commits from `b11ac6b` to `206a405` by 02:25 +07 on 02-12-2026. The pin stays, since a verdict needs one fixed target. Each REFUTED row is therefore read once more at the closing head `206a405`, and its verdict cell says whether the defect still stands there. At that head the report still builds clean: 88 pages, 0 errors, 0 undefined references, and the duplicate `LastPage` label of the pin is gone. The host's three notes of 02-12-2026 enter as claims: lead 11 closed by `8d10f78` and `bc46492` (status lamp on GPIO 38), lead 3 still open (chapter 5 pin table), lead 2 admitted with an erratum in `68a74a8`.

## Findings

Every command runs from `Haitay/`, with `X=tmp/audit/b11ac6b` for the export of the pin. The raw output of a row sits in `evidence/<ID>.txt`, and the two helper scripts sit in `checks/`. A confirmed row carries no severity.

### L0 and L2: what reproduces on the pin

| ID | Auditee | Lens | Severity | Claim | Command | Output | Verdict | Owner |
|---|---|---|---|---|---|---|---|---|
| L0-C1 | Lead | L0 | none | G6 C1: the report builds clean | `cd $X/writing && bash scripts/compile.sh`, then grep `build/main.log` | exit 0, 87 pages, 0 errors, 0 undefined references, 0 undefined citations, 3 overfull hboxes of at most 1.68 pt | CONFIRMED | — |
| L0-C2 | Lead | L0 | none | G6 C2: five sections in order, old labels kept once | `grep -n 'section{' $X/writing/chapters/chap3/*.tex`; labels of `origin/main` chapters 3 to 5 against the pin | five sections in the fixed order; 55 old labels, each once, `tab:ablation` absent and unreferenced | CONFIRMED | — |
| L0-C3 | Lead | L0 | none | G6 C3: exactly F1 to F8 and N1 to N8 in three places | `grep -ohE '\b[FN][0-9]+\b' <file> \| sort -u` | chap1, `chap3/business.tex` and the deck each hold F1 to F8 and N1 to N8; the token `N16` is the board variant | CONFIRMED | — |
| L0-C4 | Lead | L0 | none | G6 C4: scope holds, no legality claim | `grep -rnE 'UC5\|F9\|cloud\|đám mây\|hợp lệ\|WCA chấp thuận' writing/chapters presentation/checkpoint1.tex` | 4 hits, none offending: the cloud sits in the out-of-scope column, and "hợp lệ" speaks of a CRC | CONFIRMED | — |
| L0-C5 | Lead | L0 | none | G6 C5: 1,775,000 and 2,000,000 agree in three files | grep the report, the deck, `ledger/*.md`, `ledger/haitay-ledger.tex`; re-add the rows | all four carry both figures; 885+170+0+88+50+390+192 = 1,775 thousand; the planned buy re-adds to 1,905,000 | CONFIRMED | — |
| L0-C6 | Lead | L0 | none | G6 C6: every entry has `verified` and an access date | count `^@`, `verified =`, `note =` per `.bib` | 60 entries, 60 `verified`, 60 `note`; 3 visible `\unverified` tags (`chap1.tex:234`, `chap1.tex:236`, `chap2/comm.tex:33`), the count G6 recorded; whether the three are listed anywhere was not tested | CONFIRMED | — |
| L0-C7 | Lead | L0 | none | G6 C7: the three lecturer points are answered | `sed -n 149,159p` and `188,243p` of `$X/writing/chapters/chap1.tex`; `sed -n 125,129p $X/writing/chapters/chap3/preop.tex` | of 28 glossary terms 16 cite a source, 2 carry `\unverified` and 10 are labelled working or project terms; N1 to N8 each hold a number, a unit and a method, with N8's "7 trên 7" in the method cell; the ladder has the flat-button rung, thresholds and SG3 on 06-12 | CONFIRMED | — |
| L0-C8 | Lead | L0 | blocker (B3) | G6 C8, recorded as a pass on 29-11 with 19 pages and 2.93 pt: the deck keeps 19 pages and overfull under 5 pt | `cd $X/presentation && latexmk -pdf -outdir=build checkpoint1.tex`; `pdfinfo`; grep the log | 18 pages; 11 overfull boxes, the worst an hbox of 17.77 pt on frame "6. Lựa chọn công nghệ và lý do" and a vbox of 14.33 pt on frame "4. Kiến trúc bốn lớp"; 10 commits reworked the deck after the gate (297 lines in, 131 out) | REFUTED; stands at `206a405`, where the deck is unchanged. The 17.77 pt box also passes the 10 pt line of stop class A2 | Hưng |
| L0-C9 | Lead | L0 | none | G6 C9: no em dash in new prose | Python count of U+2014 over 22 `.tex` and `.md` files | 0 em dashes; the banned-word list was not found in the export, so that half stays open | CONFIRMED for the dash | — |
| L0-C10 | Lead | L0 | none | G6 C10: the forecast is shown as arithmetic | grep `chap1.tex:153-163`; redo the division | 12,600 / 200 = 63; 5 x 63 = 315; design 512; called "dự báo"; 3,600 s stated | CONFIRMED | — |
| L0-C11 | Lead | L0 | none | G6 C11: at most 10 packages a member and 4 a week, one owner each | count `$X/ledger/milestone-W48.md:130-133` and `$X/writing/chapters/chap3/management.tex:124-135` | Hưng 10, Giang 9, Bảo 9, Minh 8; no week above 4; 36 codes, the same in the report, the deck and the lookup sheet | CONFIRMED on the register; the packet's result row of 29-11 keeps the older split under its own date (L3-18) | — |
| L0-C12 | Lead | L0 | none | G6 C12: `bai6` builds, submitted PDFs untouched | `bash scripts/compile.sh bai6.tex`; `git rev-parse <ref>:writing/assignment{5,6}_HaiNguoi.pdf` | exit 0, 7 pages; blob hashes equal on `master`, `origin/main` and the pin | CONFIRMED | — |
| L0-C13 | Lead | L0 | none | G6 C13: the packet PDF builds from markdown | `python -I scripts/build_md_pdf.py ledger/milestone-W48.md` | `milestone-W48.pdf 626896 via msedge.exe` | CONFIRMED | — |
| L0-C14 | Lead | L0 | none | G6 C14: no text calls the USB cable or MPR121 a fallback | `grep -n 'dự phòng' $X/writing/chapters/chap2/*.tex $X/writing/chapters/chap3/*.tex $X/presentation/checkpoint1.tex` | no hit sits beside USB or MPR121; USB is "chỉ cấp nguồn và nạp firmware", MPR121 is "linh kiện cứu" | CONFIRMED | — |
| L2-1 | Wokwi | L2 | none | 17 of 17 scenarios pass and the stored JSON is theirs | `python -I code/sim/test/run_scenarios.py`; `python -I audit/checks/json_leaf_diff.py b11ac6b ...` | `17/17 passed`; the regenerated `results.json` differs from the pin in one leaf, the run stamp | CONFIRMED | — |
| L2-2 | Wokwi | L2 | none | The six ablation counts are the stored ones | `python -I code/sim/test/run_ablations.py`; same diff | A1 198/200, A2 11, A3 28, A4 184, A5 11, A6 20/20; one differing leaf, the run stamp | CONFIRMED | — |
| L2-3 | Wokwi | L2 | none | The core demo replays seven cases with no hardware | `python -I code/sim/test/run_core_demo.py --list` | one happy path and six alternatives listed, exit 0 | CONFIRMED | — |
| L2-4 | Wokwi | L2 | none | The sketch agrees with the Python reference | `python -I code/sim/test/core-logic-check/check.py` | `18/18 host checks pass`, both display branches built with `g++` | CONFIRMED | — |
| L2-5 | Wokwi | L2 | none | The ingest keeps every boot of a multi-run log | `python -I code/sim/test/ingest_multi_boot.py` | `12/12 ingest checks pass`; run 2 followed by run 3 parses as two boots | CONFIRMED | — |
| L2-6 | Wokwi | L2 | none | `diagram.json` is what the generator writes | `python -I scripts/wokwi_layout.py` | no unwired pin, no overlap, no crossing; "matches the generator: yes" | CONFIRMED | — |

### L1 and L6: claims and live objects

The live rows were read in the browser on 02-12-2026 between 02:11 and 02:14 +07, in a tab of the QA seat that only read. Because the branch moved after the pin, each live object is compared with the pin and with the closing head `206a405`.

| ID | Auditee | Lens | Severity | Claim | Command | Output | Verdict | Owner |
|---|---|---|---|---|---|---|---|---|
| L1-1 | Lead | L1 | none | `f60c8ed`, `b11ac6b`: the committed report and deck PDFs are built from the pinned sources | `git show b11ac6b:writing/main.pdf`, `pdftotext -layout`, `diff` against the rebuild; same for the deck | 87 and 18 pages; 0 differing text lines in either | CONFIRMED | — |
| L1-2 | Lead | L1 | none | `be48a6e`: every text file has LF endings | `git grep -lI $'\r' b11ac6b -- . \| wc -l` | 0 | CONFIRMED | — |
| L1-3 | Wokwi | L1 | none | `f1cb832`: run 4 ran on the new pin map | `head -24 $X/code/wokwi/serial_run4.txt` | the banner prints `sda=9 scl=8` and `cs=14 dc=12 rst=13 sck=10 mosi=11`, the constants of `sketch.ino:40-49` | CONFIRMED by the log | — |
| L1-4 | Wokwi | L1 | minor | `56388b8`: run 4 records what the panel drew | `ls $X/code/wokwi/media $X/code/wokwi/ingest_run*.txt` | the pin holds no screenshot of run 4 and no saved ingest output of runs 2 and 4; `media/` shows run 3 | UNVERIFIED: the panel reading has no file behind it | Wokwi host |
| L6-1 | Lead | L6 | none | `b11ac6b`: the Overleaf deck is 636 lines, `b85b42106b33` | SHA-256 of the editor text; `git show b11ac6b:presentation/checkpoint1.tex \| sha256sum` | 636 editor lines, 26,673 bytes, `b85b42106b33ebd6` on both sides; the deck is the same file at `206a405` | CONFIRMED | — |
| L6-2 | Lead | L6 | none | The Overleaf report follows `writing/` | `python -I audit/checks/overleaf_compare.py audit/evidence/L6-overleaf-report.live.txt writing b11ac6b 206a405` | 15 of 22 files equal the pin and 21 of 22 equal `206a405`; the odd one is an empty `chapters/references.tex` that only Overleaf holds | CONFIRMED at the closing head; the stray file enters the open items | — |
| L6-3 | Wokwi | L6 | none | `a998fba`: the public project is the circuit of the repository | SHA-256 of the three editor models; `git show <ref>:code/wokwi/<file> \| sha256sum` | `sketch.ino` equals `8d10f78` and `206a405` (the lamp commit, six minutes after the pin); `diagram.json` equals the pin and the head; `libraries.txt` lists the same three libraries under Wokwi's own header | CONFIRMED at the closing head | — |

### L3: one fact, one value

| ID | Auditee | Lens | Severity | Claim | Command | Output | Verdict | Owner |
|---|---|---|---|---|---|---|---|---|
| L3-1 | Wokwi, Lead | L3 | major on the pin | The simulation is wired like the board that chapter 5 documents | `sed -n 24,46p $X/writing/chapters/chap5.tex`; `grep -nE 'PIN_\w+ *=' $X/code/wokwi/sketch.ino`; `git show origin/main:writing/chapters/chap3.tex \| grep -nE '^ *(8\|9\|1[0-4]) & '` | six of twelve shared signals differ: SDA 8 against 9, SCL 9 against 8, CS 10 against 14, SCLK 12 against 10, DC 13 against 12, RST 14 against 13. The table equals its origin on `main`, and the sketch is what moved in `e0a196d`. The pads (4, 5) and the buttons (15 to 17) agree, so the timing core that `chap4.tex:724` sends to package G1 was never misdirected | REFUTED on the pin; closed at `206a405`, where `e1a0c28` gives the table the sketch's map on every shared signal. B1 is not met, because the table never left its source | Hưng (closed) |
| L3-2 | Lead, Wokwi | L3 | major | The MPR121 interrupt has one pin | `grep -n IRQ` over `chap5.tex`, `BOM-MAP.md`, `LAYOUT.md` | `chap5.tex:50` says GPIO 7; `BOM-MAP.md:17` and `LAYOUT.md:81` say GPIO 6 | REFUTED; stands at `206a405` | Hưng |
| L3-3 | Lead, Wokwi | L3 | major on the pin | Deck line 242 promises a status lamp: red, green, yellow | `grep -nE 'OUTPUT\|digitalWrite\|LED\|LAMP' $X/code/wokwi/sketch.ino` | no output pin on the pin | REFUTED on the pin; half closed at `206a405`: `8d10f78` drives `PIN_LAMP = 38` red, green and amber in the sketch, while the pin table of chapter 5 still has no row for GPIO 38. Run 5 read the lamp off the canvas, so that reading has no file | Wokwi host, then Hưng |
| L3-4 | Wokwi | L3 | minor | `RESULTS.md` tells each run as it stands | `grep -n 'waiting for a turn\|^## Run\|^# \|five rows\|56 lines' code/wokwi/RESULTS.md`; `wc -l serial_run4.txt` | the title still reads "Wokwi run 1 results"; line 78 says run 2 is waiting while line 100 reports it; run 3 has no section; line 135 counts five differing rows where six differ; line 147 counts 56 lines where the log has 55 | REFUTED in five small places; the first three stand at `206a405` | Wokwi host |
| L3-5 | Wokwi | L3 | minor | `LAYOUT.md:122`: the panel shares no pin with the Arduino variant's SCK and MISO | `sed -n 122p $X/code/wokwi/LAYOUT.md`; `sed -n 44,49p $X/code/wokwi/sketch.ino` | the sketch's own comment says the variant's SCK 12 and MISO 13 land on D/C and RST | REFUTED; stands at `206a405` | Wokwi host |
| L3-6 | Lead | L3 | minor | The simulator stores what the contract fixes | `grep -nE 'FM24CL64B\|SIZE =\|SLOTS' $X/code/sim/haitay/device.py`; `sed -n 455,492p $X/writing/chapters/chap4.tex` | the simulator models 8,192 bytes and 512 slots under the name of the dropped FRAM part; chapter 4 states the gap and hands it to package H6 | REFUTED; the report states the gap and H6 owns it, and the simulator is no graded surface | Hưng (H6) |
| L3-7 | Wokwi | L3 | blocker (B2) | Hard invariant of `code/AGENTS.md:28`: the device deletes a record only after the PC acknowledges it | `sed -n '105,108p;115,119p;348,354p' $X/code/wokwi/sketch.ino` | `dumpUnsynced()` sets `lastAck = head` right after printing, and `ringFull()` lets any slot at or below `lastAck` be overwritten, so a record that no PC acknowledged becomes reusable. Line 107 labels it "stands in for the PC ACK", and chapter 4 rests its no-loss claim on S2 and A5 of the simulator | REFUTED; stands at `206a405` (lines 121 and 370) on the public project. B2 has no clause for a labelled stand-in, so the letter decides | Wokwi host |
| L3-8 | Giang | L3 | minor | `code/hardware/README.md:5` names `pinmap.md` as the home of the pin map | `ls $X/code/hardware` | the folder holds the README alone, so the map lives in chapter 5 and in the sketch | REFUTED: the file is absent; due with G1 | Giang |
| L3-9 | Wokwi | L3 | none | The code side agrees on its thirteen pins and on its check counts | scout table rows 17, 19, 20, 21; L2-6 | sketch, diagram, `LAYOUT.md`, `BOM-MAP.md`, `README.md`, `SERIAL-FORMAT.md` agree; 17, 18 and 12 checks in every doc; record layout and regex equal in sketch, format note and parser | CONFIRMED | — |
| L3-10 | Both | L3 | none | No credential sits in the repository | `grep -rniE 'ssid\|passw(or)?d\|token\|api[_-]?key\|secret' $X --exclude=*.png --exclude=*.xlsx` | prose hits only, no `.env`, `.pem` or `.key` file | CONFIRMED for text files | — |
| L3-11 | Lead | L3 | blocker (B1) | Deck line 614: a sector erase stalls a task for 45 to 400 ms | `grep -n '45 đến 400' $X/presentation/checkpoint1.tex`; `grep -rn '70~ms' $X/writing/chapters` | the report gives 70 ms typical and 500 ms at most in three places (`chap2/device.tex:139`, `chap3/management.tex:180`, `chap4.tex:161`), each citing the module datasheet | REFUTED; stands at `206a405`. The packet owns the line with a date (`ledger/milestone-W48.md:314`, Hưng, before Checkpoint 2), which alone would read as major; the wording of B1 decides, since the deck states a number its cited datasheet contradicts | Hưng |
| L3-12 | Lead | L3 | minor | Talk script line 110: in a 60-minute session the ring peaks at 13 of 512 slots | `sed -n 110p $X/presentation/checkpoint1-script.md`; `sed -n '246,248p' $X/scripts/slide_figs.py` | the figure code sets `SESSION_MIN = 210` and three sectors of 256 slots, 768 in all; the deck caption (line 534) says 210 minutes, and so does the second half of the same script line | REFUTED; stands at `206a405`. The script is speaker notes and no graded surface, so the cap rates it minor, though it is said aloud at the checkpoint | Hưng |
| L3-13 | Lead | L3 | major | Deck line 510 prints the command that reruns the 17 checks | `grep -n 'sim/run' $X/presentation/checkpoint1.tex $X/ledger/haitay-ledger.tex`; `ls $X/code/sim/run_scenarios.py` | the deck and the lookup sheet (lines 106, 107) say `code/sim/run_scenarios.py`; since `ba3a006` the file sits in `code/sim/test/`, so the printed command fails | REFUTED; stands at `206a405` | Hưng |
| L3-14 | Lead | L3 | major | Gates SG3, SG4 and SG5 have one date each | `sed -n 134p $X/ledger/milestone-W48.md`; `grep -n 'SG[345]' ../tmp/iot-bon-nguoi-feed.md` | the packet and the report say 06-12, 13-12 and 20-12; the feed ties them to 10-12, 20-12 and 30-12 | REFUTED; stands at `206a405`. SG3 settles the pad type and bounds every major row of this ledger | Hưng |
| L3-15 | Lead | L3 | major | Package G5 builds the commands of the frozen contract | `grep -n 'Dựng GATT' $X/ledger/milestone-W48.md $X/writing/chapters/chap3/management.tex`; `grep -n GATT $X/code/AGENTS.md` | G5 reads "LOG, ACK, SET_TIME"; the contract fixes SYNC, ACK, SET_TIME and WIPE; LOG is a notify frame, WIPE sits in G7, and SYNC is in no package name | REFUTED; stands at `206a405` | Hưng |
| L3-16 | Lead | L3 | minor | The slogan is one sentence | `grep -n 'từng giây'` over deck, script and `chap1.tex` | deck lines 121 and 630: "Đồng hành từng giây, từng tiến bộ."; script line 36 and `chap1.tex:181`: "Đo từng giây, thấy từng tiến bộ." | REFUTED; stands at `206a405` | Hưng |
| L3-17 | Lead | L3 | minor | The board variant is decided | `grep -nE 'N16\|N8'` over `AGENTS.md`, `chap2/device.tex`, `chap3/preop.tex`, `chap4.tex`, `chap5.tex`, the deck, the packet | on the pin the choice between N16 and N16R8 is stated as open and was due on 30-11. At `206a405` the packet settles N16, while `AGENTS.md:55`, chapters 4 and 5 and deck line 420 still name N8 | REFUTED on the pin, where the choice is open and past its date; the N8 wording is new drift at the head | Hưng |
| L3-18 | Lead | L3 | none | The packet's result table is the record of gate G6 | `grep -nE '19 trang\|88 trang\|Bảo 8, Minh 9' $X/ledger/milestone-W48.md`; `sed -n 291p $X/ledger/milestone-W48.md` | "19 trang", "88 trang" and "Bảo 8, Minh 9" sit under line 291, which dates the table to 29-11-2026 and to the last commit of `spec/ch1-3` | CONFIRMED: a dated record, where the first draft of this row called it stale | — |
| L3-19 | Lead | L3 | minor | The repository and the feed tell one set of rules | `grep -n -i append $X/README.md $X/AGENTS.md`; `grep -n '4 gói/mốc\|M1 -' ../tmp/iot-bon-nguoi-feed.md` | `README.md:61` still calls the feed append-only against its rule 6, and `AGENTS.md:20` says each update is appended at the end; the feed caps "4 gói/mốc" where the repository caps 4 a week; the feed names milestones M1 to M4, which are also Minh's first packages | REFUTED in three small places | Hưng |
| L3-20 | Lead, Wokwi | L3 | minor | N2: the screen redraws 10 times a second | `grep -n '10 lần mỗi giây' $X/presentation/checkpoint1.tex`; `sed -n 687p $X/code/wokwi/sketch.ino` | the prototype redraws at most every 250 ms; no document claims the prototype meets N2, and none names the package that will | UNVERIFIED for N2 on any prototype | Giang |
| L3-21 | Lead | L3 | none | N1 to N8, the 5 to 10 link drops, the forecast and the extension read the same in report, deck and packet | scout table rows 11 to 23 | each N target is word for word the same in `chap1.tex`, the deck and the packet; 12,600 s, 200 s, 63, 315, 512 and 3,600 s agree everywhere and are called a forecast | CONFIRMED | — |
| L3-22 | Lead | L3 | minor | The lookup sheet points at the right report pages | `pdftotext -layout` of the report against `$X/ledger/haitay-ledger.tex:39-46` | six sampled references are off by one or two pages; the sheet is dated 29-11 | UNVERIFIED beyond six samples | Hưng |
| L3-23 | Lead | L3 | major | `chap4.tex:641`: Wokwi has no ST7789 TFT | `grep -n 'Wokwi không có' $X/writing/chapters/chap4.tex`; `grep -n 'board-st7789' $X/code/wokwi/BOM-MAP.md` | `BOM-MAP.md:14` lists `board-st7789` as the "exact-match option" of the same TFT, passed over by choice | REFUTED; stands at `206a405`. The report gives absence as the reason where the team's own note gives a choice | Hưng |
| L3-24 | Lead | L3 | minor | `chap4.tex:685`: the circuit of run 2 is public at the project link | `sed -n 2p $X/code/wokwi/serial_run2.txt`; `sed -n 43p $X/code/wokwi/sketch.ino` | run 2 ran with `sda=8 scl=9`; since `e0a196d` the link and the repository hold the reordered circuit, and since `8d10f78` the lamp as well | REFUTED on the run label; the link does equal the repository (L6-3). Stands at `206a405` | Hưng |
| L3-25 | Wokwi | L3 | minor | Hard invariant of `code/AGENTS.md:27`: the timing path never waits on the display, storage or the link | `grep -n 'xTaskCreatePinnedToCore\|hw_timer\|sample_drops' $X/code/wokwi/sketch.ino` | the sketch pins no task to a core and counts dropped samples; harness check C15 and the log of run 4 read `sample_drops=0`, and `9ac230a` records that the harness cannot test the queue hazard | UNVERIFIED on the site under load | Wokwi host |

### L4 and L5: history and gates

A row here speaks of history, so its severity stops at major and its answer is a rule.

| ID | Auditee | Lens | Severity | Claim | Command | Output | Verdict | Owner |
|---|---|---|---|---|---|---|---|---|
| L4-1 | Wokwi | L4 | major | `e0a196d`: "BOM-MAP names its source and the hardware checks" | `git show --stat e0a196d` | 8 files, 424 lines in and 37 out: the new 376-line `scripts/wokwi_layout.py`, the pin remap in `sketch.ino` and `diagram.json`; the message names neither. The host admits it; the erratum `68a74a8` never cites the SHA | REFUTED: the subject hides a pin remap | Wokwi host |
| L4-2 | Both | L4 | major | Work lands on the current milestone branch | `git log --format=%ad --date=format:%d-%m origin/main..b11ac6b \| sort \| uniq -c`; `git branch -a` | 25 of 77 commits are dated 01-12 or 02-12 and sit on `30-11`; no later milestone branch exists, and 16 more commits followed the pin by 02:00 +07 | REFUTED: PR #3 now carries two milestones | Hưng |
| L4-3 | Both | L4 | minor | One idea per commit | `git show --stat` on each | `b47a9cd`, `88a9109` and `ba3a006` carry a second idea; `1929a14`, `6b90f46` and `6d87237` change code, ledger and report under one subject; eight report commits of 29-11 and 30-11 name several ideas in the subject itself; `66ff8a3`, `c0d9033` and `2531a95` say "page 12" for figures that sit on page 14 | REFUTED on 17 commits | Both |
| L4-4 | Lead | L4 | minor | Members own their folders | `git log --name-only origin/main..b11ac6b -- code/firmware code/hardware code/pc code/api code/bench code/tests code/qa code/procurement` | `6d87237`, `1929a14` and `6b90f46` wrote READMEs and the purchase sheet inside the folders of Giang, Bảo and Minh | REFUTED on three commits; the lead scaffolded those folders | Hưng |
| L4-5 | Lead | L4 | minor | One main branch plus milestone branches | `git branch -a` | `wokwi-demo-gif` and `wokwi-demo-v2` locally, `origin/spec/ch1-3` and `origin/wokwi-demo-gif` on the remote | REFUTED: four feature branches remain | Hưng |
| L5-1 | Both | L5 | major | Work starts under a gate locked first | `git rev-list --count 861a8d3..b11ac6b`; `git log --oneline origin/main..b11ac6b -- .jidoka` | 57 commits after G6; no gate file was added; `ledger.json` still reads `last_green 861a8d3` and debt 1 | REFUTED: no gate covered the Wokwi rebuild, the pin remap or the deck rework, and L0-C8 is what slipped through | Hưng |
| L5-2 | Lead | L5 | minor | The debt entry of 29-11, four deck lines, is current | grep the four in `$X/presentation/checkpoint1.tex` | line 614 still gives 45 to 400 ms (L3-11) and line 420 still calls STM32WB55 "dự phòng"; line 599 now gives Bảo nine packages; the price line was not compared; the entry itself never changed | REFUTED: two lines stand, one is fixed, and the entry never moved | Hưng |
| L5-3 | Wokwi | L5 | none | The hardware check of the flash ring has an owner | `grep -nE '^\| *[HGBM][0-9]' $X/ledger/milestone-W48.md \| grep -iE 'flash\|xóa'` | packages G4 (ring write and recovery) and G6 (sector erase time on the real board) own it; nothing is measured yet, and no document says otherwise | CONFIRMED | — |
| L5-4 | Wokwi | L5 | minor | The Wokwi session set the acceptance conditions of its child sessions | none: the transcript tool returned 3 of 1,827 messages, and the pin holds no brief | no output | UNVERIFIED; the host can settle it by quoting one child brief | Wokwi host |
| L5-5 | Both | L5 | minor | Unstaged edits changed hands without a note on 01-12 and 02-12 | none: a past working tree leaves no record | no output | UNVERIFIED | Both |

## Leads on entry

These twelve leads came up while the plan was drawn, so each one entered as unverified and left through the findings table.

| # | Lead | Leaves as |
|---|---|---|
| 1 | 57 commits since the last green gate; `.jidoka/ledger.json` untouched since 29-11 | L5-1, major |
| 2 | `e0a196d` is titled "BOM-MAP names its source" yet carries the 376-line `scripts/wokwi_layout.py` and a pin remap staged by another session | L4-1, major |
| 3 | The pin remap was pushed before run 4 verified it; `68a74a8` records that the pin table of chapter 5 now disagrees | L1-3 confirmed; L3-1, major on the pin and closed at the head |
| 4 | Commits dated 01-12 and 02-12 sit on branch `30-11`, after that milestone closed | L4-2, major |
| 5 | The deck has 18 pages while G6 C8 fixed 19; the packet's C11 row reads "Bảo 8, Minh 9" while `AGENTS.md` reads `B9` and eight packages for Minh | L0-C8, blocker; L0-C11 and L3-18 confirmed |
| 6 | `code/wokwi/RESULTS.md:78` says run 2 is still waiting, though its results start at line 100 | L3-4, minor |
| 7 | Unstaged edits changed hands without a note on 01-12 and 02-12 | L5-5, unverified |
| 8 | Four deck lines carried as debt since 29-11 | L5-2, minor; one of the four is L3-11, blocker |
| 9 | The flash ring has no check on real hardware, though the deck names sector erase as the top risk | L5-3, confirmed as owned by G4 and G6 |
| 10 | The Wokwi session wrote the acceptance conditions for its own child sessions | L5-4, unverified |
| 11 | `0ca3be5` records that the deck promises a status light the device lacks | L3-3, major on the pin and half closed at the head |
| 12 | Four rows the feed audit left with the lead: the append-only wording, the SG3 to SG5 dates, the GATT commands of package G5, and the labels M1 to M4 | L3-14 and L3-15, major; L3-19, minor |

## Critic round

One critic on Opus attacked the first draft on 02-12-2026 and tested 44 of its 54 judged rows. It re-ran five commands, of which four agreed and one found a third `\unverified` tag. The auditor re-ran each of its points before a verdict moved, and that output sits in `evidence/critic-recheck.txt`.

| Row | First draft | After the critic | Reason |
|---|---|---|---|
| L0-C8 | major | blocker (B3) | G6 recorded C8 as a pass and it fails on the pin; the history cap does not cover a live artifact |
| L3-7 | CONFIRMED, minor | REFUTED, blocker (B2) | the sketch frees records before any acknowledgement, and B2 has no clause for a labelled stand-in |
| L3-1 | blocker (B1) | major | the table equals its origin on `main`, the sketch is what moved, and the timing-core pins agree |
| L3-12 | major | minor | speaker notes are no graded surface; the row now also names 512 against 768 slots |
| L3-18 | REFUTED, minor | CONFIRMED | line 291 of the packet dates the result table |
| L0-C6 | 2 tags | 3 tags | the first grep missed `chap1.tex:234` |
| L3-3 | closed at the head | half closed | chapter 5 has no row for GPIO 38 |
| L3-6, L3-8, L3-17, L4-1 to L4-5, L5-1, L5-2 | CONFIRMED with a severity | REFUTED | the claim cell holds the rule, so a breach refutes it |
| L3-23, L3-24, L3-25 | absent | added | the critic's three candidates, re-run |

Two readings stay open beside the locked wording, and the ledger records both. L3-11 is owned with a date in the packet, which reads as major by consequence, while B1 names it by content. L3-12 would meet B1 if the talk script counted as the deck, and the bar names the deck alone.

## Evidence index

| Rows | File in `evidence/` |
|---|---|
| L0-C1 to L0-C6, L0-C8 to L0-C10, L0-C12, L0-C13 | `L0-<criterion>.txt` |
| L0-C7, L0-C11, L0-C14, L3-10, L3-19, L3-21, L4-3, L4-4 | `scout-recheck.txt` |
| L2-1 to L2-6 | `L2-<n>.txt` |
| L1-1 | `L1-pdf.txt` |
| L1-2, L1-3, L1-4, L4-1, L4-2, L4-5, L5-1 | `L4-L5-history.txt`, `L1-commits.txt`, `L3-wokwi-docs.txt` |
| L3-1 | `L3-pins.txt`, `critic-recheck.txt` |
| L3-2, L3-4, L3-5, L3-8, L3-9 | `L3-wokwi-docs.txt`, `L3-ring.txt` |
| L3-3, L3-7, L3-25 | `L3-ack-lamp.txt`, `critic-recheck.txt` |
| L3-6 | `L3-ring.txt` |
| L3-11, L3-12, L3-13, L3-16 | `L3-deck.txt`, `critic-recheck.txt` |
| L3-14, L3-15, L3-17, L3-18, L3-20 | `L3-packet.txt`, `critic-recheck.txt` |
| L3-23, L3-24 | `critic-recheck.txt` |
| L5-2, L5-3 | `L5-debt.txt`, `L5-flash.txt` |
| L6-1, L6-3 | `L6-live.txt` |
| L6-2 | `L6-overleaf-report.txt`, `L6-overleaf-report.live.txt` |
| L3-22, L5-4, L5-5 | none; the row says what would settle it |

## Hand-over and errata

The ledger closed at 02:50 +07 on 02-12-2026, and this section is the only text added after that. The rows above stand as they closed.

| When (+07) | Event | Evidence |
|---|---|---|
| 02:51 | The Wokwi host committed `audit/` unchanged by pathspec as `a0540e4` and pushed it, after `sha256sum -c audit/MANIFEST.sha256` printed OK for all 37 files in its working tree | `git show --stat a0540e4` lists 37 files, all under `audit/` |
| 02:52 | Erratum of the auditor, found by the host: nine evidence files (`L0-C1`, `L0-C8`, `L0-C13`, `L2-1` to `L2-6`) were hashed with CRLF endings, and git stored them with LF, so a clone of `a0540e4` fails nine manifest lines | `python -I audit/checks/verify_manifest.py a0540e4` prints nine FAILED lines and "28 of 37" |
| 02:53 | Fix: the nine files were rewritten with LF, byte for byte the committed blobs; the manifest was rebuilt; `checks/verify_manifest.py` now proves a hand-over on the bytes git stores | the same command on the next commit of this folder must print every line as matching |
| 02:52 | L3-7: the host read the three places and agrees with the blocker; it put both exits to the lead and recommends the serial acknowledgement | the host's message of 02-12-2026 |
| 02:52 | L5-4: the host states that it wrote the goal, scope, deliverable and stopping condition of each child session, and offers that message as its admission | by the evidence rule the row stays UNVERIFIED by command; the admission settles the fact, and the host itself asks that the QA seat stay outside its reach at the next milestone |
| 02:52 | L3-4: the host will fix `RESULTS.md` in one pathspec commit; the pin keeps the record, so nothing needs to stay broken for a re-check | closes when the grep of the row passes at a later SHA |

## Open items

Every row that is neither confirmed nor closed sits here with one owner. A blocker waits on the merge of PR #3, a major on gate SG3, whose own date is item L3-14.

| Item | Owner | Since | Source |
|---|---|---|---|
| Deck: overfull boxes up to 17.77 pt and 18 pages against the 19 of G6 C8; no gate for the reworked deck | Hưng | 30-11-2026 | L0-C8, blocker |
| Deck line 614: erase time 45 to 400 ms against 70 and 500 ms | Hưng | 29-11-2026 | L3-11, blocker |
| Sketch: `lastAck = head` frees records with no acknowledgement | Wokwi host | 30-11-2026 | L3-7, blocker |
| MPR121 interrupt: GPIO 7 in `chap5.tex:50`, GPIO 6 in `BOM-MAP.md:17` and `LAYOUT.md:81` | Hưng | 01-12-2026 | L3-2, major |
| Chapter 5 has no row for the lamp on GPIO 38; run 5's reading has no file | Hưng, Wokwi host | 02-12-2026 | L3-3, major |
| Deck line 510 and the lookup sheet (lines 106, 107) print `code/sim/run_*.py`, a path that is gone | Hưng | 30-11-2026 | L3-13, major |
| SG3, SG4, SG5: 06-12, 13-12, 20-12 in the repository; 10-12, 20-12, 30-12 in the feed | Hưng | 30-11-2026 | L3-14, major |
| Package G5 names LOG, ACK, SET_TIME; the contract fixes SYNC, ACK, SET_TIME, WIPE, and SYNC has no package | Hưng | 29-11-2026 | L3-15, major |
| `chap4.tex:641` says Wokwi has no ST7789; `BOM-MAP.md:14` lists `board-st7789` | Hưng | 01-12-2026 | L3-23, major |
| Commit by pathspec: `e0a196d` took a shared index under one subject | Wokwi host | 01-12-2026 | L4-1, major |
| No milestone branch after `30-11`; PR #3 carries the work of 01-12 and 02-12 | Hưng | 01-12-2026 | L4-2, major |
| No gate since G6; `.jidoka/ledger.json` stands at `861a8d3` and debt 1 | Hưng | 29-11-2026 | L5-1, major |
| `RESULTS.md`: title of run 1, the waiting sentence of line 78, no section for run 3 | Wokwi host | 30-11-2026 | L3-4, minor |
| `LAYOUT.md:122` contradicts the sketch comment on SCK 12 and MISO 13 | Wokwi host | 01-12-2026 | L3-5, minor |
| Simulator still models 512 byte-wise slots under the FRAM name | Hưng (H6) | 13-11-2026 | L3-6, minor |
| `code/hardware/pinmap.md` does not exist | Giang (G1) | 30-11-2026 | L3-8, minor |
| Talk script line 110: 60 minutes and 512 slots against 210 minutes and 768 slots | Hưng | 01-12-2026 | L3-12, minor |
| Slogan: two wordings between the deck and the script with chapter 1 | Hưng | 30-11-2026 | L3-16, minor |
| Board variant: N16 settled in the packet at `206a405`, N8 still named in `AGENTS.md:55`, chapters 4 and 5 and deck line 420 | Hưng | 30-11-2026 | L3-17, minor |
| `README.md:61` append-only; feed "4 gói/mốc" and its labels M1 to M4 | Hưng | 02-12-2026 | L3-19, minor |
| `chap4.tex:685` calls the public project the circuit of run 2 | Hưng | 01-12-2026 | L3-24, minor |
| 17 commits with more than one idea or a wrong page in the subject | Both | 29-11-2026 | L4-3, minor |
| Three lead commits wrote inside members' folders | Hưng | 30-11-2026 | L4-4, minor |
| Four feature branches remain beside `30-11` | Hưng | 30-11-2026 | L4-5, minor |
| Debt entry of 29-11 never updated; deck line 420 still says "dự phòng" for STM32WB55 | Hưng | 29-11-2026 | L5-2, minor |
| Empty `chapters/references.tex` on Overleaf only | Hưng | 02-12-2026 | L6-2 |
| Run 4: no screenshot and no saved ingest output | Wokwi host | 01-12-2026 | L1-4, unverified |
| N2's 10 redraws a second: no prototype measures it, and no package is named | Giang | 29-11-2026 | L3-20, unverified |
| Lookup sheet page references, beyond six samples | Hưng | 29-11-2026 | L3-22, unverified |
| Timing path under load on the site; the harness cannot test the queue hazard | Wokwi host | 01-12-2026 | L3-25, unverified |
| Acceptance conditions of the Wokwi child sessions: quote one brief | Wokwi host | 01-12-2026 | L5-4, unverified |
| Hand-over of unstaged edits on 01-12 and 02-12 | Both | 01-12-2026 | L5-5, unverified |
| G6 C9: the banned-word list was not found in the export | Hưng | 29-11-2026 | L0-C9 |
| G6 C6: whether the three `\unverified` claims are listed anywhere | Hưng | 29-11-2026 | L0-C6 |
