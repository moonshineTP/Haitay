# writing/

LaTeX documents in Vietnamese, sharing one `preamble.tex`:

- `main.tex`: the full report (`titlepage.tex`, `chapters/chapN.tex`). It includes chapters 1 to 5: `chap1` (project intro, requirements, glossary), `chap2` (system analysis), `chap3` (system specification), `chap4` (design and pre-implementation) and `chap5` (technical documentation). The bibliography closes the report.
- `bai5.tex`: the Bài 5 homework (submitted), a standalone PDF with `titlepage-bai5.tex` covering sections 2.1 to 2.3. It defines `\skipcomm` so `chap2.tex` leaves out section 2.4. Treat it as frozen.
- `bai6.tex`: the Bài 6 homework, only sections 2.1 and 2.4. It defines `\skipcontext` and `\skipdevice`, and `titlepage-bai.tex` takes `\hwnumber` and `\hwtitle`. Use `titlepage-bai.tex` for later homework. It ends with the same `\bibliographystyle` and `\bibliography` lines as `main.tex`, because chapter 2 now cites its sources; a later homework wrapper needs those two lines too.
- Chapter 2 alone is the unit submitted for homework, so keep it free of references to other chapters.
- `chapters/chap2.tex` only wraps the section files in `chapters/chap2/`: `general` (2.1), `context` (2.2), `device` (2.3), `comm` (2.4; it sets the section counter to 3 so it keeps its number when homework builds drop 2.2 and 2.3). Each section file must stand alone: do not `\ref` into another section file, since homework builds drop sections. Add later sections as new files and list them in `chap2.tex`.
- `chapters/chap3.tex` wraps the section files in `chapters/chap3/` the same way: `business` (3.1), `scope` (3.2), `architecture` (3.3), `contribution` (3.4), `management` (3.5) and `preop` (the pre-operation subsection of 3.5, which `management.tex` inputs). Unlike chapter 2, these files `\ref` each other, because no homework build drops them.

## Overleaf

The lead reviews the report in the Overleaf project "IoT-Haitay-Report". This folder is the source of truth, and Overleaf holds a copy of `main.tex`, `preamble.tex`, `titlepage.tex`, `chapters/`, `refs/` and `figures/` at the same paths.

- Sync through the editor's Upload dialog, one folder at a time, and accept Overwrite. Afterwards hash every text file in the editor against the local copy; the import of 30-11-2026 matched all 20 files.
- The free plan stops a compile after about 10 seconds. A full build here needs about 20, so the whole report cannot compile there.
- `main.tex` therefore loads `qa.tex` when that file exists. The Overleaf project keeps one, a copy of `overleaf/qa.tex`, holding `\includeonly{titlepage,chapters/chap1,chapters/chap2}`. Change that list on Overleaf to review other chapters. References into chapters left out print `??` there.
- Never put a `qa.tex` in this folder, or the local build turns partial too.

## Citations

- Citations use `natbib` (`numbers,sort&compress`) with BibTeX, style `unsrtnat`. Sources live in `refs/standards.bib` and `refs/hardware.bib`.
- Fetch each source before citing it. Every entry carries its access date in `note` and what was checked in a `verified` field.
- `scripts/compile.sh` copies the bib files into `build/refs/`, because BibTeX cannot open them through the non-ASCII absolute path (the folder `slide kỳ 7`). This is why `main.tex` names them `./refs/...`; keep the `./` prefix.

## Commands

Run from this folder:

```bash
bash scripts/compile.sh            # main.tex -> main.pdf; intermediates in build/, junk moved to .trash/
bash scripts/compile.sh bai5.tex   # standalone Bài 5 -> bai5.pdf
bash scripts/compile.sh bai6.tex   # standalone Bài 6 -> bai6.pdf
bash scripts/compile.sh --clean    # only sweep junk from source folders
```

An isolated check build of one chapter keeps the report intermediates untouched. Create `chapters/` and `refs/` inside the output folder first (copy the `.bib` files into `refs/` when the chapter cites sources), then run:

```bash
mkdir -p ../tmp/NAMEbuild/chapters ../tmp/NAMEbuild/refs
latexmk -pdf -jobname=NAME -outdir=../tmp/NAMEbuild -pretex='\includeonly{chapters/chapN}' -usepretex main.tex
```

`python -I ../scripts/build_report_pdf.py` renders `../reports/Haitay-prior-art.md` to the PDF beside it; the HTML and figure SVGs land in `renders/`.

## Conventions

- Match `chapters/chap1.tex`: `booktabs` tables with a `haitayblue` header row and `haitayblue!8` stripes, `tcolorbox` callouts, each section opening with a short lead paragraph.
- The Read tool rejects every PDF here as "password-protected", including `main.pdf` right after compiling. To inspect pages, render them: `pdftoppm -r 70 -f N -l M -png main.pdf renders/chk`, then read the PNGs and move them to `.trash/`.
- Run `viet-ai-humanizer` (`../../.claude/skills/`) over new Vietnamese prose, and keep sentences natural to Vietnamese word order rather than translated English. Use third-party images only under free licenses (CC0, public domain, CC BY) and credit the author in the caption.
- A new chapter takes effect only when its `\include` in `main.tex` is uncommented; add any package it needs to `preamble.tex`.
- Requirements text comes from `chap1`. The root `AGENTS.md` "Team decisions" override the prior-art report where they differ.
- Python snippets run through the shell lose doubled backslashes; write LaTeX strings in Python as raw strings (`r"\begin{document}"`).
