"""Compare SHA-256 prefixes read from Overleaf with the files of one or more git refs.

Usage, from Haitay/:
    python -I audit/checks/overleaf_compare.py audit/evidence/L6-overleaf-report.live.txt writing <ref> [<ref> ...]
Each line of the live file is `<path under the folder> <editor line count> <first 12 hex of SHA-256>`.
The hashes were taken in the Overleaf editor (CodeMirror document text, UTF-8, LF).
"""
import hashlib
import subprocess
import sys


def blob(ref, path):
    done = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True)
    return done.stdout if done.returncode == 0 else None


def main():
    live_file, folder, refs = sys.argv[1], sys.argv[2], sys.argv[3:]
    out = sys.stdout.buffer
    out.write(("file".ljust(36) + "overleaf".ljust(14) + "".join(r.ljust(22) for r in refs) + "\n").encode())
    tally = {r: 0 for r in refs}
    rows = 0
    with open(live_file, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            path, _lines, sha = line.split()
            rows += 1
            cells = []
            for ref in refs:
                data = blob(ref, f"{folder}/{path}")
                if data is None:
                    cells.append("absent")
                    continue
                local = hashlib.sha256(data).hexdigest()[:12]
                same = local == sha
                tally[ref] += same
                cells.append(("equal " if same else "DIFF  ") + local)
            out.write((path.ljust(36) + sha.ljust(14) + "".join(c.ljust(22) for c in cells) + "\n").encode())
    for ref in refs:
        out.write(f"{ref}: {tally[ref]} of {rows} files equal\n".encode())


if __name__ == "__main__":
    main()
