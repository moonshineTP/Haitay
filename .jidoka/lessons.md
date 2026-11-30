# Lessons

## 29-11-2026, gate G6

- BibTeX and bibtexu cannot open a .bib through the absolute path of this workspace (the folder name holds a non-ASCII character). Prevention: main.tex names the files ./refs/..., and writing/scripts/compile.sh copies them into build/refs/. Found by the Wave 0 exit check, before any builder depended on citations.
- Python code passed through the shell loses doubled backslashes, so a LaTeX command can turn into a control character (a backspace reached bai6.tex). Prevention: edit LaTeX with the Edit tool, or keep Python in a file under tmp/ with raw strings; the rule was already in writing/AGENTS.md.
- TZ=Asia/Ho_Chi_Minh prints UTC in Git Bash on this machine. Prevention: read the clock with a bare date call and check the offset says +0700.
- An instruction to a builder is not evidence. The humanizer clause of C9 was only instructed until a dedicated pass measured it before and after.
- A homework build that exits 0 can still print [?] for every citation. Count undefined citations in the log as well as the exit code.


## 30-11-2026, Checkpoint 1 deck on Overleaf

- The lead and a side chat typed in the Overleaf deck while patches ran. Every patch pair had to match its old line exactly once, so a pair that matched 0 or 2 times stopped the batch. The rule held twice: at 14:44 +07 the lead changed a skip, and earlier the lead retyped a role row. Prevention: keep the exact-once rule and re-read the editor before each batch.
- Overfull warnings saw none of the visible faults: use-case ellipses crossing the system boundary, and the clock legend sliding off the slide. Prevention: render every changed page and look at it.
- The side chat tuned spacing in a private copy (tmp/fork/cktrial.tex, built in tmp/forkbuild/) before writing Overleaf. Overleaf then received only final lines, and the lead never saw half-built frames.
- The first "yellow" Running clock coloured the pads, which mixed the touch channel with the clock-state channel. The lead meant the lamps. Prevention: presentation/AGENTS.md now fixes pad colour as touch only and lamp colour as clock state only.
- Messages between sessions arrived out of order: a superseded request landed after its correction was already live. Prevention: act on the Overleaf hash at the time of import, and treat message order as a hint.
- Commit 2214aad described an AGENTS.md edit that had failed, because the old line was copied from memory with a wrong hash. Commit 758c656 completed it. Prevention: compare git diff --cached --stat with the commit message before committing.
