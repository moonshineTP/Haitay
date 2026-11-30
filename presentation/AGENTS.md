# presentation/

Defense slides and demo script, in Vietnamese. Slides derive from the report in `../writing/`; content absent from the report is added there first.

- The storyline reference is "Minimum end-to-end demo" in the prior-art report: solves with stats on the device, power cut during a write, BLE drop during sync, user switch with wipe after acknowledgement, dashboard on a seeded dataset, and timing-error plot.
- Keep a backup video and a dataset that works without the live device.

## Two deck lineages

The Checkpoint 1 deck lives in two places that differ. The Overleaf project "IoT-Haitay-Presentation" is the copy the group edits and presents, 18 pages on 30-11-2026. The file `checkpoint1.tex` here is the repo lineage, 19 pages. Since 30-11-2026 both carry the locked content: F1 to F8 in the use-case frame, N1 to N8, the purchase ceiling with the planned purchase, Wi-Fi as the transport alternative, and the 10, 9, 8, 9 work-package split.

- Edit the Overleaf copy in place, one exact line at a time, and only where the old line matches exactly once. Members type there during work sessions, so line-level edits keep their changes intact.
- After each Overleaf change, recompile there and look at the changed pages. Overfull warnings cover boxes only, so the eye catches TikZ overlaps and text near the slide edge.
- Wording typed by a member on Overleaf wins over the repo wording until the two are merged. On 30-11-2026 the lead typed "bàn giao QA" in the roles row and "nộp theo broker" in the extension line.
- At reconciliation, import the Overleaf source into this folder once and keep a single lineage from then on.
