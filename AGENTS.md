# Haitay

Haitay is a speedcubing timer (two touch pads, on-device Ao stats, BLE sync) plus a PC service (long-term per-user storage, dashboard). It is a group project for HUST IT4735 "IoT và ứng dụng" (class 175680, lecturer Ts. Đặng Tuấn Linh), group "Hai Người": Phạm Gia Hưng (20230036), Đỗ Trường Giang (20235066), Dương Thanh Minh (20230047), Nguyễn Anh Bảo (20220014). Title pages list all four; keep `titlepage.tex`, `titlepage-bai5.tex`, and `titlepage-bai.tex` in step.

## Folders

Each folder has its own `AGENTS.md` with the rules for that topic.

- `writing/`: LaTeX report, the graded written deliverable (Hưng).
- `reports/`: research notes and the prior-art report; the evidence base for design choices (Hưng).
- `code/`: all code plus the hardware, test, QA and purchase records, split by member as in "Members" below; `code/AGENTS.md` describes each subfolder. Shared code and module integration live in `code/src/`, and `code/src/build/` holds the hard handoffs.
- `presentation/`: defense slides and demo script (Hưng).
- `scripts/`: project-level helper scripts, including the markdown-to-PDF builders and `generate_procurement_xlsx.py`.
- `ledger/`: the presenter lookup sheet and the weekly milestone packet (`milestone-W48.md`, built to PDF with `python -I scripts/build_md_pdf.py ledger/milestone-W48.md`). The packet holds the work-package register, the Gantt table, and the roles for agent sub-sessions.
- `tmp/`: scratch; nothing here is a source of truth.
- `../materials/`: course PDFs (IT4735 Ch1, Ch2.1, Ch5). The Read tool reports them "password-protected" but they are not encrypted; extract text with `pypdf` and print through `sys.stdout.buffer` (the Windows console breaks on Vietnamese).

## Members

The lead's map of 30-11-2026, taken from the header of the Team Feed (a Google Doc where each update is appended at the end, `poster: H|G|B|M`). Keep this order and add a new member or folder at the end of its row or of the table.

| Code | Member | Owns |
|---|---|---|
| H | Phạm Gia Hưng | lead, `writing/`, `presentation/`, `code/sim/`, `code/web/` |
| G | Đỗ Trường Giang | `code/firmware/`, `code/hardware/` |
| B | Nguyễn Anh Bảo | `code/pc/`, `code/api/`, `code/bench/` |
| M | Dương Thanh Minh | `code/tests/`, `code/qa/`, `code/procurement/` |

- Bảo builds and optimises the bench that puts the software on the hardware (B9), and only that; Minh owns every test and the QA.
- Outside the map: `code/src/` is shared, with `code/src/contract/` held by Hưng (H5); `code/wokwi/`, `ledger/` and `reports/` stay with Hưng as lead.
- Test folders: `code/tests/` is the one project-wide acceptance folder; a module keeps its own tests in `test/` (`code/pc/test/`, `code/sim/test/`, `code/wokwi/test/`).

## Course mapping

- Chapter 2 of the report: 2.1 general description, 2.2 context (Stackmat, later WCA rules), 2.3 device layer, then the PC software layer and the communication technology choice. Assignment Bài 4 (topic, functional and non-functional requirements) is `chap1`. Bài 5 is a separate document covering 2.1 to 2.3. Bài 6 is sections 2.1 and 2.4 only, where 2.4 is the communication technology choice (Bluetooth LE). Homework submissions are built from chapter 2 alone, apart from the full report.
- Chapters 3 to 5 follow the lead's frame of 29-11-2026. Chapter 3 is the specification: core business, scope, overall architecture, contribution, management and pre-operation. Chapter 4 holds logic design, data design, simulation and the prototype. Chapter 5 is the technical documentation, written after the prototype loop.
- The course grades the reasoning: each technical choice states why and names at least one rejected alternative. Sensors are justified on five criteria: accuracy, durability, power, cost, operating environment.

## Domain rules

- Haitay is a practice timer and is not on the WCA Approved Timer List; never claim competition legality.
- Averages are csTimer-style: effective time is `t`, `t + 2000 ms` for +2, infinity for DNF; trim `ceil(5% * n)` from each end (1 for Ao5 and Ao12, 5 for Ao100); fewer than `n` solves is undefined; compute from stored milliseconds.
- State novelty as "not found in searched sources". Keep the evidence tags ([UNVERIFIED], [SNIPPET], [EST], [OWN CALC]) when quoting numbers from the prior-art report.

## Team decisions

These settle earlier conflicts between `chap1` and the prior-art report. Follow them; ask before changing one.

- Latency: the theoretical target is timing resolution under 0,001 s. Absolute delay is hard to measure without a complex reference, so a touch detection delay of 2 to 10 ms is accepted. Write both numbers and keep them distinct.
- Power: the minimum option. The device runs on USB-C 5 V from a charger or power bank, with no battery powering it, no 15 V rail, and no battery-level reporting. A CR2032 coin cell exists only to hold the DS3231 real-time clock.
- Arming: both pads touched continuously for 1.5 s.
- Ao100: computed on the device and on the PC. The device keeps more than 100 recent solves.
- Input: like Stackmat, arming and stopping need both hands on the pads, and timing starts when at least one hand lifts (WSSA StackMat Pro rule). Touch hysteresis and debounce must be handled well.
- Time: `unix_ts` comes from a DS3231 RTC. The PC sends `SET_TIME` at each connection to set and correct it; records made while the clock is unset carry a flag and are converted after the next `SET_TIME`.
- Hardware baseline in chapter 2: ESP32-S3-WROOM-1 N8 (STM32WB55 as the durability-first alternative, which also has a VBAT pin that would replace the DS3231). The group buys the N16 board, which has no PSRAM and the same -40 to 85 °C range, so the N8 reasoning holds; text naming the board actually built says N16 (lead, 02-12-2026). The rest of the baseline: the solve log in an internal-flash ring (12 KB, append-only, CRC, erase only fully acknowledged sectors while idle); FRAM FM24CL64B was dropped on 13-11-2026 because it is not sold locally. Quote only figures verified from primary sources.
- Identity: the device stores no user information, only sessions and relative-time data. Users exist on the PC, which attaches sessions to a user at sync; authentication there is optional. Do not claim the system needs no password or login.
- Scope: one device, one PC, local only, four use cases. Never introduce cloud, multi-device, or network sharing as built scope.

Decisions of 29-11-2026, approved by the group lead with `ledger/milestone-W48.md`:

- Extension direction: a club tournament for 10 to 200 people may be described only as an extension. After each solve a station sends its result through a message broker with low latency, and the PC audits and ranks the results, with no live timer stream (wording of the lead's slide, 30-11-2026; the earlier text said batch upload). It is evidenced by a few simulated instances plus one real unit, adds no use case or requirement, and never implies WCA legality.
- Requirements: exactly F1 to F8 and N1 to N8, defined in `chap1` and listed in the milestone packet. The two counts stay equal and at most 8 each. Each N states a number, a unit and a verification method. The N3 check drops the Bluetooth LE link 5 to 10 times during sync (lead's slide, 30-11-2026; the earlier text said 20 to 50).
- Usage forecast (the lead's figures): one solve may last up to 3,600 s, so timestamps use 64-bit arithmetic. A session lasts 210 minutes on a power bank. The mean cycle is 200 s per solve on a right-skewed distribution, which gives 63 solves per session and 315 over five sessions. The capacity of 512 unsynced solves and the 12 KB ring stay as they are. Present these numbers as a forecast.
- Purchase: the BOM quantities are a ceiling (already one more of each part since commit `f5a79ac`) and total 1,775,000 VND. The money ceiling is 2,000,000 VND. One working set, about 650,000 VND, is bought first.
- Alternatives: each risky slot keeps exactly one living alternative beside its happy path. The alternative shares the contract of the happy path, can be swapped in, and has at least an adapter ready when Checkpoint 2 asks for it. An adapter is one universal interface with a few helper utilities, shared by every backend in its slot, so a backend implements only its own input and output (lead, 02-12-2026): the `link` adapter frames LOG, computes the CRC and keeps the seq and ACK books, and the `pad` layer debounces and timestamps. Pad: copper foil on the ESP32-S3 touch channels is the happy path, with MPR121 as a rescue part inside that branch, and a flat push button is the alternative. The UC1 prototype is built on the flat button first, and the pad type is settled at gate SG3. Transport: Bluetooth LE is the happy path and Wi-Fi the alternative. The USB cable is no longer a fallback, and options marked unsuitable are dropped.
- Process: Agile-Stage-Gate. Gates SG1 to SG5 follow the course milestones and sprints last one week. Each member holds at most 10 work packages in total and 4 per week. Each package fits in 90 minutes of the owner's work with agents and coding tools; unattended machine time, such as the 210-minute session or the 24-hour run, is stated apart (lead's rule of 30-11-2026). Minh's eight packages buy first and check later: M1 to M4 only compare prices, order and file evidence, M5 tests the copper-foil pad on board 2, M6 checks sets 2 and 3, and M7 and M8 run acceptance and the pre-handover gate. Set 1 goes straight to Giang on M1's handover receipt and is powered up in G1 (lead, 02-12-2026).
- Citations: `natbib` with plain BibTeX, style `unsrtnat`, in `writing/refs/`. Every entry is fetched before it is cited and carries its access date in `note` and what was checked in a `verified` field.
- Git (lead's rule of 30-11-2026): one main branch plus four milestone branches, one per ten-day milestone, each named by its closing date. `30-11` is the first. Work lands on the current milestone branch, one idea per commit, with a single pull request per milestone in place of the per-feature GitHub flow. Merging a milestone into `main` waits for the lead. The deck in `presentation/` mirrors the Overleaf copy by hand until the Overleaf integration the lead plans for December 2026.
