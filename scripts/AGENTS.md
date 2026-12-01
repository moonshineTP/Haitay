# scripts/

Project-level helper scripts: flashing, seeding the demo dataset, measurement rigs, log analysis. Also holds the prior-art report build: `build_report_pdf.py` (markdown to PDF) and `report_charts.py` (its four figures). `build_md_pdf.py` renders any other markdown file, such as the milestone packet in `../ledger/`, to a PDF beside it, reusing the same stylesheet. `wokwi_layout.py` rebuilds and checks `code/wokwi/diagram.json` from measured geometry and the pin map in `sketch.ino`. LaTeX compile tooling stays in `../writing/scripts/`.

- Each script states its usage in a header comment and writes outputs outside this folder.
- Generated measurement data and plots feed the report's validation chapter; record the run date and device firmware version beside them.
