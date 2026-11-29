# Lessons

## 29-11-2026, gate G6

- BibTeX and bibtexu cannot open a .bib through the absolute path of this workspace (the folder name holds a non-ASCII character). Prevention: main.tex names the files ./refs/..., and writing/scripts/compile.sh copies them into build/refs/. Found by the Wave 0 exit check, before any builder depended on citations.
- Python code passed through the shell loses doubled backslashes, so a LaTeX command can turn into a control character (a backspace reached bai6.tex). Prevention: edit LaTeX with the Edit tool, or keep Python in a file under tmp/ with raw strings; the rule was already in writing/AGENTS.md.
- TZ=Asia/Ho_Chi_Minh prints UTC in Git Bash on this machine. Prevention: read the clock with a bare date call and check the offset says +0700.
- An instruction to a builder is not evidence. The humanizer clause of C9 was only instructed until a dedicated pass measured it before and after.
- A homework build that exits 0 can still print [?] for every citation. Count undefined citations in the log as well as the exit code.

