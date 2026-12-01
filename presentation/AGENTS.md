# presentation/

Defense slides and demo script, in Vietnamese. Slides derive from the report in `../writing/`; content absent from the report is added there first.

- The storyline reference is "Minimum end-to-end demo" in the prior-art report: solves with stats on the device, power cut during a write, BLE drop during sync, user switch with wipe after acknowledgement, dashboard on a seeded dataset, and timing-error plot.
- Keep a backup video and a dataset that works without the live device.

## One deck, two homes

The Checkpoint 1 deck is one text kept in two places. The group edits and presents it on Overleaf, in the project "IoT-Haitay-Presentation". The file `checkpoint1.tex` here is an exact copy of that text for the repository, so both homes show the same 18 pages.

- Each import commit names the Overleaf line count and SHA-256 that the copy matched byte for byte. The first import, on 30-11-2026, replaced the older 19-page repo lineage.
- Edit on Overleaf first, in place and one exact line at a time, only where the old line matches exactly once. Members type there during work sessions, so line-level edits keep their changes intact.
- After each Overleaf change, recompile there and look at the changed pages. Overfull warnings cover boxes only, so the eye catches TikZ overlaps and text near the slide edge.
- Bring changes back by re-reading the Overleaf text and comparing the whole-file hash before the copy is committed. Wording typed by a member on Overleaf wins.
- `stackmat` is a TikZ pic in the preamble with five arguments: left pad (0 free, 1 touched), right pad, lamp state (0 none, 1 red, 2 green, 3 both yellow), display digits, digit colour. The core-logic frame draws it once per state, with the time marks t_reg, t0 and t1 above the strip.
- Keep the two colour channels apart. Pad colour shows touch only, white when free and orange when touched. Lamp colour shows the clock state only: red while holding, green once the 1.5 s hold is met, yellow while timing.
- Tune spacing in a private copy built under `../tmp/` before writing Overleaf, so the group sees only finished frames there.
- The animated Wokwi frame ("Wokwi, một lượt giải (UC1)", eleven PNG frames in `figures/wokwi/`) lives in history at commit `569650f`, outside the presented deck.
