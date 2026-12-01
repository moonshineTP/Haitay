"""Feed Wokwi serial output (REC lines) into the PC simulation.

Usage (from the iot folder):  python -I Haitay/code/sim/wokwi_ingest.py <serial.txt>

Each valid record is written raw into a fresh virtual device's FRAM slot, the device boots,
and the real PcService.sync pulls the records into SQLite. The report ends with Ao5, Ao12
and Ao100 recomputed on the PC from the database.

A Wokwi reset restarts seq at 1, because the ring lives in RAM there rather than in flash.
So a file holding two monitor dumps carries seq 1 twice for two different solves. The parser
therefore splits the log into boots and ingests each under its own device id, which keeps the
PC's (device_id, seq) key unique and both runs intact. See code/wokwi/SERIAL-FORMAT.md.
"""
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

from haitay import proto, stats  # noqa: E402
from haitay.device import Fram, Nvs, VirtualDevice  # noqa: E402
from haitay.pc import Link, PcService  # noqa: E402

REC_LINE = re.compile(r"^REC ([0-9a-fA-F]{32})\s*$")
# Every run opens with the firmware banner. The second form is the wording of run 1, 13-11-2026.
BANNER = re.compile(r"^# (?:fw name=haitay-wokwi|Haitay Wokwi sim)")


def fmt(ms):
    if ms is None:
        return "undefined"
    return "DNF" if ms == stats.DNF else f"{ms / 1000:.2f} s"


def newest_run(by_seq):
    """The contiguous seq run ending at max(seq).

    A hole stalls the PC's resume logic, so only one run can be ingested. Keep the newest,
    because the solves a user just made are the ones they came to see.
    """
    seqs, s = [], max(by_seq)
    while s in by_seq:
        seqs.append(s)
        s -= 1
    return seqs[::-1]


def parse(path):
    """Return (boots, crc_failures, parsed line count).

    A boot is {"banner": str or None, "records": {seq: (raw, rec)}}. A new boot starts at a
    firmware banner, and also at a repeated seq whose bytes differ, which is what a log pasted
    as bare REC lines looks like when it spans a reset. A repeated seq with identical bytes is
    the ordinary resend a sync produces, so it collapses into one record.
    """
    boots, bad, parsed = [], 0, 0
    cur = None
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if BANNER.match(line):
                cur = {"banner": line, "records": {}}
                boots.append(cur)
                continue
            m = REC_LINE.match(line)
            if not m:
                continue
            parsed += 1
            raw = bytes.fromhex(m.group(1))
            rec = proto.unpack(raw)
            if rec is None:
                bad += 1
                continue
            if cur is None:  # records before any banner: a dump that lost its header
                cur = {"banner": None, "records": {}}
                boots.append(cur)
            held = cur["records"].get(rec["seq"])
            if held is not None and held[0] != raw:  # same seq, different bytes: another boot
                cur = {"banner": None, "records": {}}
                boots.append(cur)
            cur["records"][rec["seq"]] = (raw, rec)
    return boots, bad, parsed


def ingest_boot(pc, user, by_seq, work, device_id, now):
    """Replay one boot through a fresh virtual device. Returns (sync report, seqs, dropped)."""
    seqs = newest_run(by_seq)
    dropped = len(by_seq) - len(seqs)
    seqs = seqs[-VirtualDevice.SLOTS:]  # a ring only holds the newest SLOTS records

    os.makedirs(work, exist_ok=True)
    fram = Fram(os.path.join(work, "fram.bin"))
    for s in seqs:
        fram.write(((s - 1) % VirtualDevice.SLOTS) * proto.REC_SIZE, by_seq[s][0])
    Nvs(os.path.join(work, "nvs.json")).set("last_ack", seqs[0] - 1)  # earlier seqs count as synced
    dev = VirtualDevice(work, device_id=device_id, rtc_valid=False)  # boot() scans the ring
    # boot_id of the sketch is 1, equal to the fresh device's, so unset timestamps convert exactly
    # when the device clock stands at the newest record's uptime.
    dev.uptime_s = max(by_seq[s][1]["ts"] & 0xFFFFF for s in seqs)
    return pc.sync(Link(dev), user, now), seqs, dropped


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    boots, bad, parsed = parse(argv[1])
    with_recs = [b for b in boots if b["records"]]
    print(f"records parsed: {parsed}")
    print(f"CRC failures: {bad}")
    print(f"boots detected: {len(with_recs)}")
    if not with_recs:
        return 1
    if len(boots) > len(with_recs):
        print(f"note: {len(boots) - len(with_recs)} boot banner(s) carried no record")
    if len(with_recs) > 1:
        print("note: seq restarts at 1 on every Wokwi reset, so each boot is ingested under its "
              "own device id and no run overwrites another")

    # The pid keeps two runs in the same second from sharing a work dir and a database.
    stamp = f"{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}"
    work = os.path.join(ROOT, "tmp", "sim", "wokwi-" + stamp)
    os.makedirs(work, exist_ok=True)
    pc = PcService(os.path.join(work, "pc.sqlite"))
    user = pc.create_user("wokwi")
    now = int(time.time())

    for i, boot in enumerate(with_recs, 1):
        single = len(with_recs) == 1
        device_id = "HT-WOKWI" if single else f"HT-WOKWI-b{i}"
        where = work if single else os.path.join(work, f"boot{i}")
        rep, seqs, dropped = ingest_boot(pc, user, boot["records"], where, device_id, now)
        if dropped:
            print(f"warning: gap before seq {seqs[0]}, {dropped} earlier record(s) skipped")
        label = "sync" if single else f"boot {i} ({device_id}) seq {seqs[0]}-{seqs[-1]}: sync"
        print(f"{label}: new {rep['new']}, dup {rep['dup']}, bad frames {rep['frames_bad']}, "
              f"acked {rep['acked']}")

    rows = pc.db.execute("SELECT COUNT(*) FROM solve").fetchone()[0]
    times = [stats.effective(t, p) for _, t, p, _ in pc.solves(user)]
    print(f"rows in SQLite: {rows}")
    print(f"Ao5: {fmt(stats.average_of(times, 5))}")
    print(f"Ao12: {fmt(stats.average_of(times, 12))}")
    print(f"Ao100: {fmt(stats.average_of(times, 100))}")
    print("database: " + os.path.relpath(os.path.join(work, "pc.sqlite"), ROOT))  # ASCII-safe on cp1252
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
