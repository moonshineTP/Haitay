"""Compile sketch.ino on the host and compare its output with the Python reference.

Usage (from Haitay/):  python -I code/sim/test/core-logic-check/check.py

Compiles code/wokwi/sketch.ino against the stubs in stub/, drives it through the same
sampleCb -> queue -> processSample path the firmware uses, and compares the records and
averages it emits with haitay.device and haitay.stats. Both display branches are built.
"""
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.path.join(HERE, "..", ".."))   # code/sim, which holds the haitay package
ROOT = os.path.abspath(os.path.join(SIM, "..", ".."))
sys.path.insert(0, SIM)

from haitay import proto, stats  # noqa: E402
from haitay.device import TimingCore, hand_trace  # noqa: E402

RTC_UNIX = 1794557628
N_TRACES = 40
fails, ran = [], []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")
    ran.append(name)
    if not ok:
        fails.append(name)


def build(branch=None, name="harness.exe", label="C1"):
    # mingw ld refuses an output path holding non-ASCII characters, and this repo sits under
    # "slide ky 7" with a diacritic, so compile from inside the folder with relative names only.
    cmd = ["g++", "-std=gnu++17", "-O1", "-Wall", "-Wno-unused-variable",
           "-I", "stub", "harness.cpp", "-o", name]
    if branch:
        cmd.insert(1, "-D" + branch)
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=HERE)
    warn = [l for l in r.stderr.splitlines() if l.strip()]
    check(f"{label} sketch.ino compiles on the host ({branch or 'default ILI9341'} branch)",
          r.returncode == 0, f"{len(warn)} diagnostic lines")
    for line in warn[:25]:
        print("    " + line)
    return os.path.join(HERE, name) if r.returncode == 0 else None


def make_traces(path):
    rng = random.Random(20261130)
    core = TimingCore(debounce=3)
    want = []
    with open(path, "w") as f:
        rows = []
        for _ in range(N_TRACES):
            left, right, true_ms = hand_trace(rng, rng.randint(4000, 15000))
            start, stop, _ = core.run(left, right)
            if start is None or stop is None:
                continue
            bits = "".join(str(l | (r << 1)) for l, r in zip(left, right))
            rows.append((len(bits), bits))
            want.append(stop - start)
        f.write(f"{len(rows)}\n")
        for n, bits in rows:
            f.write(f"{n}\n{bits}\n")
    return want


def main():
    exe = build()
    if not exe:
        return 1
    want = make_traces(os.path.join(HERE, "traces.txt"))
    # fopen fails on the non-ASCII repo path for the same reason ld did, so run from inside.
    out = subprocess.run([exe, "traces.txt"], capture_output=True, text=True, cwd=HERE).stdout
    lines = out.splitlines()

    phases, pattrs, cur = {}, {}, None
    for line in lines:
        if line.startswith("@@@ phase "):
            parts = line[len("@@@ phase "):].split()
            cur = parts[0]
            phases.setdefault(cur, [])
            pattrs[cur] = dict(p.split("=", 1) for p in parts[1:] if "=" in p)
        elif line.startswith("@@@ "):
            continue
        elif cur:
            phases[cur].append(line)
        else:
            phases.setdefault("boot", []).append(line)

    # --- boot banner --------------------------------------------------------
    boot = "\n".join(phases.get("boot", []))
    check("C2 boot banner carries every metadata line",
          all(k in boot for k in ("# fw name=", "# pins padL=4", "both=18", "# ring slots=512",
                                  "# clock source=", "# build autoplay=off", "both_button=on",
                                  "# crc selftest=29b1", "result=OK",
                                  "# display kind=ili9341 bus=spi cs=14 dc=12 rst=13 sck=10 mosi=11",
                                  "sda=9 scl=8 lamp=38")))
    check("C3 every non-record line starts with '# '",
          all(l.startswith("# ") for l in lines if l and not l.startswith(("REC ", "@@@ "))))

    def recs(phase):
        return [bytes.fromhex(m.group(1))
                for m in (re.match(r"^REC ([0-9a-f]{32})$", l) for l in phases.get(phase, [])) if m]

    # --- timing equivalence --------------------------------------------------
    got = recs("traces")
    parsed = [proto.unpack(r) for r in got]
    check("C4 one record per solve, every CRC valid",
          len(got) == len(want) and all(parsed), f"{len(got)} records, {len(want)} solves")
    if len(got) == len(want) and all(parsed):
        diff = [(i, p["time_ms"], w) for i, (p, w) in enumerate(zip(parsed, want), 1)
                if p["time_ms"] != w]
        check("C5 measured time equals TimingCore to the millisecond, all solves",
              not diff, f"{len(want)} solves, {len(diff)} mismatches" + (f" {diff[:3]}" if diff else ""))
        bad = [i for i, (r, p) in enumerate(zip(got, parsed), 1)
               if r != proto.pack(p["seq"], p["time_ms"], RTC_UNIX, 1, 0)]
        check("C6 record bytes equal proto.pack, seq and ts and flags included", not bad,
              f"{len(got)} records, {len(bad)} byte mismatches")

    # --- averages ------------------------------------------------------------
    ao = [re.match(r"^# ao n5=(\S+) n12=(\S+) n100=(\S+)$", l) for l in phases.get("traces", [])]
    ao = [m.groups() for m in ao if m]

    def fmt(ms):
        if ms is None:
            return "-"
        if ms == stats.DNF:
            return "DNF"
        cs = ms // 10
        s = cs // 100
        return f"{s // 60}:{s % 60:02d}.{cs % 100:02d}" if s >= 60 else f"{s}.{cs % 100:02d}"

    eff = []
    mism = []
    for i, p in enumerate(parsed):
        eff.append(stats.effective(p["time_ms"], p["flags"] & proto.PEN_MASK))
        if i < len(ao):
            exp = tuple(fmt(stats.average_of(eff, n)) for n in (5, 12, 100))
            if exp != ao[i]:
                mism.append((i + 1, exp, ao[i]))
    check("C7 on-device Ao5, Ao12 and Ao100 equal haitay.stats at every commit",
          not mism and len(ao) == len(parsed), f"{len(ao)} commits, {len(mism)} mismatches"
          + (f" {mism[:2]}" if mism else ""))

    # --- presenter button ------------------------------------------------------
    both = recs("both")
    bp = proto.unpack(both[0]) if both else None
    check("C8 GPIO 18 alone arms, starts and stops a 3000 ms solve",
          bp is not None and bp["time_ms"] == 3000,
          f"measured {bp['time_ms'] if bp else None} ms")

    # --- edit record -----------------------------------------------------------
    ed = recs("edit")
    ep = proto.unpack(ed[0]) if ed else None
    target = bp["seq"] if bp else 0
    check("C9 a later +2 appends an edit record and leaves the solve bytes alone",
          ep is not None and ep["flags"] == (proto.F_EDIT | proto.PEN_PLUS2)
          and ep["time_ms"] == target and bp["flags"] == 0,
          f"edit seq {ep['seq'] if ep else None} flags 0x{ep['flags']:02x} target {ep['time_ms']}"
          if ep else "no edit record")
    if ep:
        after = [m.groups() for m in
                 (re.match(r"^# ao n5=(\S+) n12=(\S+) n100=(\S+)$", l) for l in phases["edit"]) if m]
        eff2 = eff + [stats.effective(bp["time_ms"], 0)]
        eff2[-1] = stats.effective(bp["time_ms"], proto.PEN_PLUS2)
        exp = tuple(fmt(stats.average_of(eff2, n)) for n in (5, 12, 100))
        check("C10 the edit moves the on-device average the way haitay.stats does",
              bool(after) and after[-1] == exp, f"device {after[-1] if after else None}, python {exp}")

    # --- sync --------------------------------------------------------------------
    sync_recs = recs("sync")
    held = int(pattrs.get("ackhold", {}).get("unsynced", -1))
    done = [l for l in phases.get("sync", []) if l.startswith("# sync done")]
    check("C11 sync resends every unsynced record and frees nothing by itself",
          len(sync_recs) == len(got) + 2 and held == len(got) + 2
          and bool(done) and f"unsynced={held}" in done[0],
          f"{len(sync_recs)} resent, backlog still {held} after the dump")

    # The hard invariant of code/AGENTS.md: only the PC's ACK, strictly after its own commit,
    # may let the ring reuse a slot. These two checks are the reason the firmware no longer
    # treats printing as acknowledging.
    part = int(pattrs.get("ackpart", {}).get("unsynced", -1))
    allk = int(pattrs.get("ackall", {}).get("unsynced", -1))
    check("C19 one ACK frees exactly the records it names, and no more",
          held > 0 and part == held - 1,
          f"backlog {held} before, {part} after ACK 1")
    acks = [l for l in phases.get("ackpart", []) + phases.get("ackall", [])
            if l.startswith(("# ack ", "# refused kind=ack", "# refused kind=input"))]
    check("C20 a repeat ACK and a non-ACK line are refused; an over-range ACK means all of it",
          allk == 0
          and any("reason=not-newer" in l for l in acks)
          and any("reason=not-ack" in l for l in acks),
          f"backlog {allk} at the end, {len(acks)} ack lines")

    # --- the 35.8 minute rollover regression ------------------------------------
    late = recs("late")
    lp = proto.unpack(late[0]) if late else None
    check("C12 a solve at 60 min uptime still measures 5000 ms, not a stale-stamp 40 min",
          lp is not None and lp["time_ms"] == 5000,
          f"measured {lp['time_ms'] if lp else None} ms at 3600 s uptime")

    # --- a sync pressed mid-solve is refused --------------------------------------
    guard = phases.get("syncguard", [])
    refused = [l for l in guard if l.startswith("# refused kind=sync")]
    check("C13 a sync in READY or RUNNING is refused, naming the state",
          any("state=READY" in l for l in refused) and any("state=RUNNING" in l for l in refused)
          and len(refused) == 2, f"{len(refused)} refusals: "
          + ", ".join(l.split("state=")[-1] for l in refused))
    dumped = [l for l in guard if l.startswith("# sync done")]
    check("C14 the same press is allowed once the solve has stopped, and reports the drop count",
          len(dumped) == 1 and "sample_drops=0" in dumped[0],
          dumped[0][2:] if dumped else "no dump after the stop")
    check("C15 no 1 kHz sample was dropped across the whole run",
          any(l.startswith("@@@ done") and "drops=0" in l for l in lines),
          next((l[4:] for l in lines if l.startswith("@@@ done")), "no done line"))

    # --- the display branch must not perturb the timing core ----------------------
    oled_exe = build("DISPLAY_SSD1306", "harness_oled.exe", "C16")
    if oled_exe:
        alt = subprocess.run([oled_exe, "traces.txt"], capture_output=True, text=True,
                             cwd=HERE).stdout
        mine = [l for l in lines if l.startswith("REC ")]
        theirs = [l for l in alt.splitlines() if l.startswith("REC ")]
        check("C17 both display branches emit byte-identical records",
              mine == theirs and len(mine) > 40,
              f"{len(mine)} records on ILI9341, {len(theirs)} on SSD1306")
        check("C18 the SSD1306 branch still names itself in the banner",
              "# display kind=ssd1306 bus=i2c addr=0x3c" in alt)

    print()
    print(f"{len(ran) - len(fails)}/{len(ran)} host checks pass")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
