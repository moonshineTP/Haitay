"""Diff a JSON file of a git ref against a regenerated copy, leaf by leaf.

Usage, from Haitay/:
    python -I audit/checks/json_leaf_diff.py <ref> <path-in-repo> <regenerated-file> [...]
The path and the file come in pairs. Output is UTF-8 on stdout.
"""
import json
import subprocess
import sys


def walk(a, b, path=""):
    if type(a) is not type(b):
        yield path, a, b
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                yield f"{path}/{k}", a.get(k, "<absent>"), b.get(k, "<absent>")
            else:
                yield from walk(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list):
        if len(a) != len(b):
            yield f"{path}[len]", len(a), len(b)
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                yield from walk(x, y, f"{path}[{i}]")
    elif a != b:
        yield path, a, b


def main():
    ref, pairs = sys.argv[1], sys.argv[2:]
    out = sys.stdout.buffer
    for repo_path, regenerated in zip(pairs[0::2], pairs[1::2]):
        blob = subprocess.run(["git", "show", f"{ref}:{repo_path}"], capture_output=True, check=True).stdout
        pinned = json.loads(blob.decode("utf-8"))
        with open(regenerated, encoding="utf-8") as fh:
            fresh = json.load(fh)
        diffs = list(walk(pinned, fresh))
        out.write(f"{repo_path}: {len(diffs)} differing leaves between {ref} and the re-run\n".encode())
        for path, x, y in diffs[:15]:
            out.write(f"  {path}: pin={str(x)[:70]} | rerun={str(y)[:70]}\n".encode())


if __name__ == "__main__":
    main()
