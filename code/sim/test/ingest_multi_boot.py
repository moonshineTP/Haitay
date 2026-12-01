"""Check that wokwi_ingest.py splits a log on boots and keeps the newest run after a gap.

Usage (from Haitay/):  python -I code/sim/test/ingest_multi_boot.py

Two findings from code/wokwi/RESULTS.md are covered. A Wokwi reset restarts seq at 1, so a
file holding two monitor dumps used to merge silently, with the later boot overwriting the
earlier one. A gap used to keep the oldest contiguous run and drop the newest, which is
backwards, because the newest solves are the ones a user just made.

Scratch files go to tmp/sim/ingest-check/; nothing here writes into the repository.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.path.join(HERE, ".."))   # code/sim, which holds the haitay package
ROOT = os.path.abspath(os.path.join(SIM, "..", ".."))
sys.path.insert(0, SIM)

from haitay import proto  # noqa: E402
import wokwi_ingest  # noqa: E402

WORK = os.path.join(ROOT, "tmp", "sim", "ingest-check")
FIXTURES = os.path.join(HERE, "fixtures")   # real Wokwi logs, kept after their runs retired
LOGS = {n: os.path.join(FIXTURES, name) for n, name in
        ((1, "20261113_run1.txt"), (2, "20261130_run2.txt"), (3, "20261130_run3.txt"))}
fails, ran = [], []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    ran.append(name)
    if not ok:
        fails.append(name)


def run_cli(path):
    """Run the ingest script the way a person would, and return its stdout lines."""
    r = subprocess.run([sys.executable, "-I", os.path.join(SIM, "wokwi_ingest.py"), path],
                       capture_output=True, text=True, cwd=ROOT)
    return r.stdout.splitlines(), r.returncode


def value(lines, prefix):
    for line in lines:
        if line.startswith(prefix):
            return line[len(prefix):].strip()
    return None


def write_log(name, body):
    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    return path


def rec_line(seq, time_ms, ts=1794557628, session=1, flags=0):
    return "REC " + proto.pack(seq, time_ms, ts, session, flags).hex()


BANNER = "# fw name=haitay-wokwi version=0.2.0 recfmt=1 device=HT-WOKWI"


def main():
    # ---- one boot per real log, nothing split by accident -------------------------
    for n, path in LOGS.items():
        boots, bad, parsed = wokwi_ingest.parse(path)
        with_recs = [b for b in boots if b["records"]]
        check(f"I1.{n} {os.path.basename(path)} parses as exactly one boot",
              len(with_recs) == 1 and bad == 0,
              f"{len(with_recs)} boot(s), {parsed} records, {bad} CRC failures")

    # ---- two dumps concatenated, the case a second demo run produces ---------------
    two = write_log("two_boots.txt",
                    open(LOGS[2], encoding="utf-8").read() + open(LOGS[3], encoding="utf-8").read())
    boots, bad, parsed = wokwi_ingest.parse(two)
    with_recs = [b for b in boots if b["records"]]
    check("I2 run 2 followed by run 3 parses as two boots", len(with_recs) == 2 and parsed == 8,
          f"{len(with_recs)} boots from {parsed} records")

    lines, rc = run_cli(two)
    rows = value(lines, "rows in SQLite:")
    check("I3 both boots reach SQLite instead of one overwriting the other",
          value(lines, "boots detected:") == "2" and rows == "2" and rc == 0,
          f"boots {value(lines, 'boots detected:')}, rows {rows}")
    check("I4 the two boots are ingested under distinct device ids",
          any("HT-WOKWI-b1" in l for l in lines) and any("HT-WOKWI-b2" in l for l in lines))

    # Every record of both runs must survive, not just the row count.
    singles = 0
    for n in (2, 3):
        one, rc1 = run_cli(LOGS[n])
        singles += int(value(one, "rows in SQLite:"))
    check("I5 the two boots together hold what the two runs hold apart",
          int(rows) == singles, f"{rows} rows merged against {singles} apart")

    # ---- a dump pasted without its banner, split on bytes alone --------------------
    bare = write_log("bare_records.txt", "\n".join([
        rec_line(1, 9500), rec_line(2, 10200),      # first boot
        rec_line(1, 7300), rec_line(2, 7800),       # second boot, same seqs, different bytes
    ]) + "\n")
    boots, bad, parsed = wokwi_ingest.parse(bare)
    check("I6 a banner-less dump still splits when a seq repeats with different bytes",
          len([b for b in boots if b["records"]]) == 2 and bad == 0,
          f"{len(boots)} boots from {parsed} records")

    # A resend during sync repeats a seq with identical bytes, and must not split.
    resend = write_log("resend.txt", BANNER + "\n" + "\n".join([
        rec_line(1, 9500), rec_line(2, 10200), rec_line(1, 9500), rec_line(2, 10200),
    ]) + "\n")
    boots, _, parsed = wokwi_ingest.parse(resend)
    one_boot = [b for b in boots if b["records"]]
    check("I7 a sync resend repeats a seq with identical bytes and stays one boot",
          len(one_boot) == 1 and len(one_boot[0]["records"]) == 2,
          f"{len(one_boot)} boot(s), {len(one_boot[0]['records'])} unique records of {parsed}")

    # ---- a gap keeps the newest run, not the oldest --------------------------------
    gapped = {s: (b"", None) for s in (1, 2, 5, 6, 7)}
    check("I8 newest_run keeps the run ending at max(seq)",
          wokwi_ingest.newest_run(gapped) == [5, 6, 7],
          f"kept {wokwi_ingest.newest_run(gapped)} of {sorted(gapped)}")

    holed = write_log("gap.txt", BANNER + "\n" + "\n".join([
        rec_line(1, 9500), rec_line(2, 10200),                       # an older run
        rec_line(5, 7300), rec_line(6, 7800), rec_line(7, 8100),     # what the user just did
    ]) + "\n")
    lines, rc = run_cli(holed)
    warn = value(lines, "warning:") or ""
    check("I9 the gap warning names the kept run and the dropped count",
          "gap before seq 5" in warn and "2 earlier" in warn and rc == 0, warn or "no warning")
    check("I10 the three newest solves reach SQLite, not the two oldest",
          value(lines, "rows in SQLite:") == "3", f"rows {value(lines, 'rows in SQLite:')}")

    print()
    print(f"{len(ran) - len(fails)}/{len(ran)} ingest checks pass")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
