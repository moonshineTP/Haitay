"""Check a manifest of this folder against the bytes git stores, not the working tree.

Usage, from Haitay/:
    python -I audit/checks/verify_manifest.py <ref>
        manifest and files are both read from <ref>
    python -I audit/checks/verify_manifest.py <ref> --manifest audit/MANIFEST.sha256
        the working-tree manifest against the blobs of <ref>

Exit code 1 when a line fails. Git rewrites CRLF to LF on commit in this repository, so a
file hashed with CRLF fails here before anyone relies on the hand-over.
"""
import hashlib
import subprocess
import sys


def blob(ref, path):
    done = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True)
    return done.stdout if done.returncode == 0 else None


def main():
    ref = sys.argv[1]
    if "--manifest" in sys.argv:
        with open(sys.argv[sys.argv.index("--manifest") + 1], "rb") as fh:
            text = fh.read()
    else:
        text = blob(ref, "audit/MANIFEST.sha256")
        if text is None:
            print(f"{ref}: no audit/MANIFEST.sha256")
            sys.exit(1)
    rows = failed = 0
    for line in text.decode("utf-8").splitlines():
        if not line.strip():
            continue
        digest, path = line.split(None, 1)
        path = path.lstrip("*")
        data = blob(ref, path)
        rows += 1
        if data is None:
            state = "ABSENT"
        elif hashlib.sha256(data).hexdigest() == digest:
            state = "OK"
        else:
            state = "FAILED"
        if state != "OK":
            failed += 1
            print(f"{path}: {state}")
    print(f"{ref}: {rows - failed} of {rows} manifest lines match the committed bytes")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
