"""Replay the Haitay core logic with no hardware, one case at a time.

Usage (from Haitay/):
    python -I code/sim/test/run_core_demo.py --list
    python -I code/sim/test/run_core_demo.py --path happy
    python -I code/sim/test/run_core_demo.py --path alt --case short-touch
    python -I code/sim/test/run_core_demo.py --path all

Every decision comes from the modules under haitay/. TimingCore owns debounce, back-dating,
the arming hold and the start and stop instants; VirtualDevice owns the ring, the 16-byte CRC
records and the edit path; PcService owns SQLite and the rule that an ACK follows a COMMIT.
This script only labels their output. The two spans it derives, ARMING and READY, come from
TimingCore.ARM_MS and the edge list TimingCore returns, never from a second state machine.

Each case prints an ASCII timeline with one verdict line and writes a JSON trace to
Haitay/tmp/sim/core_demo/<case>.json. The slide figures read those files, so the schema
documented in SCHEMA below stays fixed.
"""
import argparse
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.abspath(os.path.join(HERE, ".."))   # code/sim, which holds the haitay package
ROOT = os.path.abspath(os.path.join(SIM, "..", ".."))
sys.path.insert(0, SIM)

from haitay import proto, stats  # noqa: E402
from haitay.device import LogFull, PowerCut, TimingCore, VirtualDevice, hand_trace  # noqa: E402
from haitay.pc import Link, PcService  # noqa: E402

SCHEMA = "haitay.core_demo.v1"
OUT = os.path.join(ROOT, "tmp", "sim", "core_demo")
WORK = os.path.join(OUT, "work", f"{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}")
T0 = 1_791_849_600  # 2026-10-13 00:00 UTC, the epoch the seeded dataset starts from
SEED = 20261130
DRAW_MS = 250  # the firmware redraws the panel at most this often, and skips it when unchanged

CASES = {
    "happy": "One nominal solve from arming through commit to sync",
    "short-touch": "A two-hand touch released before 1.5 s, so nothing arms",
    "plus2": "A +2 decided after the solve was already stored",
    "dnf": "A DNF decided after the solve was already stored",
    "log-full": "Solve 513 refused while 512 records wait for the PC",
    "power-cut": "Supply cut in the middle of a write, then a reboot",
    "ble-drop": "The link drops mid sync, with no loss and no duplicate",
}
ALT = [c for c in CASES if c != "happy"]


# ---- trace plumbing ------------------------------------------------------------
class Clock:
    """Synthetic millisecond clock for the cases that carry no 1 kHz pad trace."""

    def __init__(self, step=100):
        self.t, self.step = 0, step

    def tick(self, times=1):
        self.t += self.step * times
        return self.t


class Trace:
    def __init__(self, case, path, title, params):
        self.case, self.path, self.title, self.params = case, path, title, params
        self.events, self.extra = [], {}
        self.verdict = {"ok": False, "text": "not reached"}

    def add(self, t_ms, kind, detail, state_from=None, state_to=None, pad=None):
        """detail always starts with one lowercase token, then ', ' and an English fragment."""
        self.events.append({"t_ms": int(t_ms), "kind": kind, "state_from": state_from,
                            "state_to": state_to, "pad": pad, "detail": detail})

    def state(self, t_ms, a, b, detail):
        self.add(t_ms, "state", detail, state_from=a, state_to=b)

    def settle(self, ok, text):
        self.verdict = {"ok": bool(ok), "text": text}

    def sort(self):
        self.events.sort(key=lambda e: e["t_ms"])  # stable, so same-ms order survives

    def write(self):
        os.makedirs(OUT, exist_ok=True)
        doc = {"schema": SCHEMA, "case": self.case, "path": self.path, "title": self.title,
               "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S+07"),
               "params": self.params, "verdict": self.verdict}
        doc.update(self.extra)
        doc["events"] = self.events
        path = os.path.join(OUT, self.case + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        return path


def render(tr, path, with_display=False):
    """Print the timeline. Panel redraws are summarised by default, because at 4 Hz they
    outnumber the rows that carry the argument by about three to one."""
    hidden = 0 if with_display else sum(1 for e in tr.events if e["kind"] == "display")
    print()
    print(f"Haitay core demo: {tr.case}")
    print(tr.title)
    print()
    print(f"{'t (ms)':>9}  {'kind':<11} {'transition':<19} {'pad':<4} detail")
    print(f"{'-' * 9}  {'-' * 11} {'-' * 19} {'-' * 4} {'-' * 40}")
    summarised = False
    for e in tr.events:
        if hidden and e["kind"] == "display":
            if not summarised:
                summarised = True
                print(f"{'-':>9}  {'display':<11} {'-':<19} {'-':<4} {hidden} redraws at "
                      f"{1000 // DRAW_MS} Hz hidden, pass --with-display to list them")
            continue
        move = f"{e['state_from']}->{e['state_to']}" if e["state_to"] else "-"
        print(f"{e['t_ms']:>9}  {e['kind']:<11} {move:<19} {(e['pad'] or '-'):<4} {e['detail']}")
    print()
    print(f"VERDICT {'pass' if tr.verdict['ok'] else 'FAIL'}  {tr.verdict['text']}")
    print(f"trace   {os.path.relpath(path, ROOT)}")
    return tr.verdict["ok"]


# ---- shared helpers ------------------------------------------------------------
def fmt(ms):
    if ms is None:
        return "undefined"
    return "DNF" if ms == stats.DNF else f"{ms / 1000:.2f} s"


def fresh(tag, **kw):
    work = os.path.join(WORK, tag)
    dev = VirtualDevice(work, device_id="HT-DEMO", **kw)
    pc = PcService(os.path.join(work, "pc.sqlite"))
    return work, dev, pc, pc.create_user("demo")


def rec_hex(dev, seq):
    return proto.pack(**dev.records[seq]).hex()


def rec_crc(dev, seq):
    return int.from_bytes(proto.pack(**dev.records[seq])[14:16], "little")


def draw_ticks(changes, running=None):
    """Panel instants the firmware would actually repaint, as two rules that both apply.

    sketch.ino calls drawOled() on every 250 ms tick, then returns early when its signature is
    unchanged, so the 1 KB I2C frame is the cost worth counting. The signature carries the
    running clock, which means every tick repaints while a solve runs. Outside RUNNING the
    screen is static, so only the first tick after a change repaints it.
    """
    ticks = {((int(t) + DRAW_MS - 1) // DRAW_MS) * DRAW_MS for t in changes}
    if running:
        begin, end = running
        t = ((int(begin) + DRAW_MS - 1) // DRAW_MS) * DRAW_MS
        while t <= end:
            ticks.add(t)
            t += DRAW_MS
    return sorted(ticks)


def rows(pc):
    return pc.db.execute("SELECT COUNT(*) FROM solve").fetchone()[0]


# ---- the happy path ------------------------------------------------------------
def case_happy():
    rng = random.Random(SEED)
    core = TimingCore(debounce=3)
    want_ms, prior = 8730, 11
    left, right, true_ms = hand_trace(rng, want_ms)
    start, stop, edges = core.run(left, right)
    measured = stop - start

    tr = Trace("happy", "happy", CASES["happy"],
               {"seed": SEED, "timebase": "pad-samples at 1 kHz, ms since the trace began",
                "true_solve_ms": true_ms, "debounce": core.debounce, "arm_ms": TimingCore.ARM_MS,
                "prior_solves": prior, "sense_delay_ms": [2, 10]})

    tr.add(0, "note", f"setup, {prior} earlier solves already sit in the ring so Ao5 and Ao12 "
                      "are defined when this one lands")
    tr.add(0, "note", "idle, both pads read open and the clock holds a real date from the PC")

    ons = [(t, p) for t, p, lvl in edges if lvl]
    offs = [(t, p) for t, p, lvl in edges if not lvl]
    arm_at = max(t for t, p in ons if t < start)
    ready_at = arm_at + TimingCore.ARM_MS

    for t, p in sorted(ons):
        when = "before arming" if t < start else "to stop the solve"
        tr.add(t, "edge", f"on, confirmed at sample {t + core.debounce - 1} and back-dated "
                          f"{core.debounce - 1} ms, {when}", pad="LR"[p])
    for t, p in sorted(offs):
        tr.add(t, "edge", f"off, confirmed at sample {t + core.debounce - 1} and back-dated "
                          f"{core.debounce - 1} ms", pad="LR"[p])

    tr.state(arm_at, "IDLE", "ARMING", "both-pads-on, the second hand landed and the hold began")
    tr.state(ready_at, "ARMING", "READY",
             f"held-1500ms, the hold reached the {TimingCore.ARM_MS} ms of TimingCore.ARM_MS")
    tr.state(start, "READY", "RUNNING", "first-pad-off, timing starts as the first hand lifts")
    tr.state(stop, "RUNNING", "STOPPED", "both-pads-on, timing ends as the second hand lands")

    work, dev, pc, user = fresh("happy", rtc_valid=True)
    dev.rtc_unix = T0
    for t in (9820, 10410, 9360, 10050, 9740, 10230, 9580, 9970, 10360, 9690, 10120)[:prior]:
        dev.record_solve(t)
    seq = dev.record_solve(measured)
    tr.add(stop, "solve", f"measured, {measured} ms against a true {true_ms} ms, "
                          f"error {measured - true_ms:+d} ms")
    tr.add(stop, "commit", f"solve, seq {seq} appended at the stop with CRC "
                           f"0x{rec_crc(dev, seq):04x}, REC {rec_hex(dev, seq)}")
    tr.add(stop + 1, "stats", f"ao, device Ao5 {fmt(dev.stats()['ao5'])} and "
                              f"Ao12 {fmt(dev.stats()['ao12'])} over {len(dev.view())} solves")

    for t in draw_ticks([0, arm_at, ready_at, start, stop], running=(start, stop)):
        why = ("the running clock advanced, so this tick repaints"
               if start <= t <= stop else "the first tick after a change repaints")
        tr.add(t, "display", f"redraw, {why}")

    press = stop + 2000
    unsynced = dev.head - dev.last_ack
    tr.add(press, "sync-start", f"press, the presenter asks for a sync with {unsynced} "
                                "records the PC has never acknowledged")
    rep = pc.sync(Link(dev), user, T0 + 60)
    tr.add(press + 40, "ack", f"commit, the PC wrote {rep['new']} rows and acknowledged "
                              f"seq {rep['acked']} only after the transaction committed")
    tr.add(press + 80, "sync-done", f"clear, {rep['frames_ok']} frames carried the log with "
                                    f"{rep['dup']} duplicates and {rep['frames_bad']} bad frames")

    n_rows = rows(pc)
    ok = (abs(measured - true_ms) <= 10 and n_rows == dev.head == prior + 1
          and dev.last_ack == dev.head)
    tr.settle(ok, f"the solve measured {measured} ms against a true {true_ms} ms, "
                  f"{measured - true_ms:+d} ms inside the 10 ms budget; seq {seq} committed at "
                  f"the stop and {n_rows} rows now sit in SQLite with nothing unsynced")

    counts = event_counts(rng, core)
    tr.extra["event_counts"] = counts
    tr.sort()
    return tr


def event_counts(rng, core, n=100):
    """Events per solve over n fresh hand traces, for the second panel of the slide figure.

    Pad edges and the state machine contribute a fixed count per solve, so the spread comes
    from the panel: a longer solve advances the running clock over more 250 ms ticks.
    """
    per = []
    for _ in range(n):
        left, right, _ = hand_trace(rng, rng.randint(6000, 14000))
        start, stop, edges = core.run(left, right)
        if start is None or stop is None:
            continue
        first_on = min(t for t, p, lvl in edges if lvl)
        arm_at = max(t for t, p, lvl in edges if lvl and t < start)
        draws = len(draw_ticks([0, arm_at, arm_at + TimingCore.ARM_MS, start, stop],
                               running=(start, stop)))
        row = {"edges": len(edges), "states": 4, "writes": 1, "stats": 1, "display": draws,
               "span_ms": stop - first_on, "solve_ms": stop - start}
        row["total"] = row["edges"] + row["states"] + row["writes"] + row["stats"] + row["display"]
        per.append(row)
    return {"n_solves": len(per), "per_solve": per,
            "note": "edges counted by TimingCore; states, writes and stats are fixed per solve; "
                    "display follows the firmware redraw rule, so total grows with solve_ms"}


# ---- alternatives --------------------------------------------------------------
def case_short_touch():
    core = TimingCore(debounce=3)
    hold, on_at = 800, 100
    left = [0] * on_at + [1] * hold + [0] * 2000
    start, stop, edges = core.run(left, list(left))
    off_at = on_at + hold

    tr = Trace("short-touch", "alt", CASES["short-touch"],
               {"timebase": "pad-samples at 1 kHz, ms since the trace began",
                "hold_ms": hold, "arm_ms": TimingCore.ARM_MS, "debounce": core.debounce})
    tr.add(0, "note", "idle, a cuber rests both hands on the pads and lifts them again too soon")
    for p in (0, 1):
        tr.add(on_at, "edge", f"on, confirmed at sample {on_at + core.debounce - 1} and "
                              f"back-dated {core.debounce - 1} ms", pad="LR"[p])
    tr.state(on_at, "IDLE", "ARMING", "both-pads-on, the hold starts and the panel shows HOLD")
    for p in (0, 1):
        tr.add(off_at, "edge", f"off, confirmed at sample {off_at + core.debounce - 1} and "
                               f"back-dated {core.debounce - 1} ms", pad="LR"[p])
    tr.state(off_at, "ARMING", "IDLE",
             f"released-before-1500ms, {hold} ms is short of the {TimingCore.ARM_MS} ms hold")
    for t in draw_ticks([0, on_at, off_at]):
        tr.add(t, "display", "redraw, the first tick after a change repaints; HOLD is static, "
                             "so the ticks in between cost no I2C traffic")

    work, dev, pc, user = fresh("short-touch", rtc_valid=True)
    tr.add(off_at + 1, "stats", f"ao, the ring still holds {dev.head} records and every "
                                "average stays undefined")

    ok = start is None and stop is None and dev.head == 0 and rows(pc) == 0
    tr.settle(ok, f"a {hold} ms two-hand touch never reached READY because the rule asks for "
                  f"{TimingCore.ARM_MS} ms, so no solve started and the log gained nothing")
    tr.sort()
    return tr


def penalty_case(name, pen, label):
    clock = Clock(100)
    times = [9500, 10200, 8900, 9800, 10100]
    work, dev, pc, user = fresh(name, rtc_valid=True)
    dev.rtc_unix = T0

    tr = Trace(name, "alt", CASES[name],
               {"timebase": "synthetic, 100 ms per step", "solves_ms": times,
                "penalty": label, "target_seq": len(times)})
    tr.add(clock.tick(0), "note", "setup, five solves are already stored, each committed at "
                                  "its own stop")
    for i, t in enumerate(times, 1):
        seq = dev.record_solve(t)
        tr.add(clock.tick(), "commit", f"solve, seq {seq} holds {t} ms with CRC "
                                       f"0x{rec_crc(dev, seq):04x}")
    before = dev.stats()["ao5"]
    tr.add(clock.tick(), "stats", f"ao, Ao5 reads {fmt(before)} while every solve counts clean")

    tr.add(clock.tick(), "sync-start", f"press, {dev.head - dev.last_ack} records go to the PC")
    rep = pc.sync(Link(dev), user, T0 + 60)
    tr.add(clock.tick(), "sync-done", f"clear, the PC stored {rep['new']} rows and "
                                      f"acknowledged seq {rep['acked']}")

    target = len(times)
    original = dev.records[target]["flags"] & proto.PEN_MASK
    tr.add(clock.tick(), "note", f"judge, the cuber marks solve {target} as {label} after the "
                                 "record already left the timing path")
    eseq = dev.edit(target, penalty=pen)
    tr.add(clock.tick(), "edit", f"append, seq {eseq} points at solve {target} with flags "
                                 f"0x{dev.records[eseq]['flags']:02x}, REC {rec_hex(dev, eseq)}")
    after = dev.stats()["ao5"]
    tr.add(clock.tick(), "stats", f"ao, Ao5 moves to {fmt(after)} once the edit applies")
    tr.add(clock.tick(), "note", f"trim, a {label} pushes solve {target} to the slow end of the "
                                 "window, where Ao5 trims it away, so +2 and DNF land on the "
                                 "same average here while the stored flags stay different")

    tr.add(clock.tick(), "sync-start", "press, the edit record follows the solve to the PC")
    rep2 = pc.sync(Link(dev), user, T0 + 120)
    tr.add(clock.tick(), "sync-done", f"clear, {rep2['new']} edit applied on the PC side")

    pc_pen = pc.db.execute("SELECT penalty FROM solve WHERE seq=?", (target,)).fetchone()[0]
    still = dev.records[target]["flags"] & proto.PEN_MASK
    ok = pc_pen == pen and dev.view()[target]["penalty"] == pen and still == original == 0
    tr.settle(ok, f"solve {target} reached the log clean at its stop, then seq {eseq} carried the "
                  f"{label} as a separate 16-byte edit; the original bytes never changed, and "
                  f"device and PC both read {label} with Ao5 moving {fmt(before)} to {fmt(after)}")
    return tr


def case_plus2():
    return penalty_case("plus2", proto.PEN_PLUS2, "+2")


def case_dnf():
    return penalty_case("dnf", proto.PEN_DNF, "DNF")


def case_log_full():
    rng = random.Random(SEED)
    clock = Clock(100)
    work, dev, pc, user = fresh("log-full", rtc_valid=True)
    dev.rtc_unix = T0
    cap = VirtualDevice.SLOTS

    tr = Trace("log-full", "alt", CASES["log-full"],
               {"timebase": "synthetic, 100 ms per step", "slots": cap,
                "bytes": cap * proto.REC_SIZE, "seed": SEED})
    tr.add(clock.tick(0), "note", f"setup, the ring holds {cap} slots of {proto.REC_SIZE} bytes "
                                  f"and refuses to overwrite anything the PC has not acknowledged")
    for _ in range(cap):
        dev.record_solve(rng.randint(15000, 30000))
    tr.add(clock.tick(), "commit", f"solve, seq {dev.head} fills the last free slot, "
                                   f"{dev.head - dev.last_ack} records unsynced")

    try:
        dev.record_solve(20000)
        refused = False
    except LogFull as exc:
        refused = True
        tr.add(clock.tick(), "refused", f"log-full, solve {exc.args[0]} found slot "
                                        f"{(exc.args[0] - 1) % cap} still holding an unsynced "
                                        "record, so the firmware keeps it in RAM")
    tr.add(clock.tick(), "note", "explain, dropping the oldest record would lose data the PC "
                                 "has never seen, so refusing is the safe answer")

    tr.add(clock.tick(), "sync-start", f"press, {dev.head - dev.last_ack} records go to the PC")
    rep = pc.sync(Link(dev), user, T0 + 60)
    tr.add(clock.tick(), "sync-done", f"clear, the PC stored {rep['new']} rows and acknowledged "
                                      f"seq {rep['acked']}, which frees every slot")

    seq = dev.record_solve(20000)
    tr.add(clock.tick(), "commit", f"solve, seq {seq} lands in slot {(seq - 1) % cap} now that "
                                   "the record it replaces is acknowledged")

    ok = refused and seq == cap + 1 and rows(pc) == cap and dev.head == cap + 1
    tr.settle(ok, f"solve {cap + 1} was refused while {cap} records waited, the sync moved all "
                  f"{rows(pc)} of them into SQLite, and the same solve then committed as "
                  f"seq {seq} with no record lost")
    return tr


def case_power_cut():
    rng = random.Random(SEED)
    clock = Clock(100)
    work, dev, pc, user = fresh("power-cut", rtc_valid=True)
    dev.rtc_unix = T0

    tr = Trace("power-cut", "alt", CASES["power-cut"],
               {"timebase": "synthetic, 100 ms per step", "cut_after_bytes": 9,
                "rec_size": proto.REC_SIZE, "seed": SEED})
    tr.add(clock.tick(0), "note", "setup, the log is append-only, so a torn write can only "
                                  "damage the record being written")
    for _ in range(4):
        dev.record_solve(rng.randint(15000, 30000))
    tr.add(clock.tick(), "commit", f"solve, seq {dev.head} stored, four solves now in the ring")
    rep = pc.sync(Link(dev), user, T0 + 60)
    tr.add(clock.tick(), "sync-done", f"clear, the PC acknowledged seq {rep['acked']}")
    for _ in range(3):
        dev.record_solve(rng.randint(15000, 30000))
    tr.add(clock.tick(), "commit", f"solve, seq {dev.head} stored, three records now sit "
                                   "unsynced behind the acknowledged ones")

    committed = {s: dict(r) for s, r in dev.records.items()}
    attempted, cut = dev.head + 1, 9
    try:
        dev.record_solve(12345, cut_after=cut)
        cut_hit = False
    except PowerCut as exc:
        cut_hit = True
        tr.add(clock.tick(), "power-cut", f"torn, the supply dropped at byte {cut} of "
                                          f"{proto.REC_SIZE} while seq {attempted} was landing, "
                                          f"address {exc.args[0]}")

    dev2 = VirtualDevice(work, device_id="HT-DEMO", rtc_valid=True)
    tr.add(clock.tick(), "reboot", f"scan, the board rebooted as boot {dev2.boot_id} and rebuilt "
                                   f"its state from the ring with head {dev2.head}")
    lost = [s for s, r in committed.items() if dev2.records.get(s) != r]
    phantom = attempted in dev2.records
    tr.add(clock.tick(), "note", f"check, the CRC over the first 14 bytes rejects the half "
                                 f"written slot, so seq {attempted} never becomes readable")
    tr.add(clock.tick(), "stats", f"ao, {len(dev2.records)} records survived and Ao5 reads "
                                  f"{fmt(dev2.stats()['ao5'])}")

    ok = cut_hit and not lost and not phantom and dev2.head == len(committed)
    tr.settle(ok, f"the cut landed at byte {cut} of a {proto.REC_SIZE} byte record; after the "
                  f"reboot all {len(committed)} committed records read back byte for byte and "
                  f"the torn seq {attempted} is absent, so nothing committed was lost")
    return tr


def case_ble_drop():
    rng = random.Random(SEED)
    clock = Clock(100)
    work, dev, pc, user = fresh("ble-drop", rtc_valid=True)
    dev.rtc_unix = T0
    n = 200

    tr = Trace("ble-drop", "alt", CASES["ble-drop"],
               {"timebase": "synthetic, 100 ms per step", "solves": n, "drop_after_frames": 7,
                "lose_ack_index": 10, "mtu": dev.mtu,
                "records_per_frame": proto.records_per_frame(dev.mtu), "seed": SEED})
    tr.add(clock.tick(0), "note", "setup, the device deletes nothing until the PC acknowledges "
                                  "it, and the PC deduplicates by sequence number")
    for _ in range(n):
        dev.record_solve(rng.randint(15000, 30000))
    tr.add(clock.tick(), "commit", f"solve, seq {dev.head} stored, {dev.head} records wait "
                                   "for the first sync")

    link = Link(dev, drop_after=7, lose_ack=10)
    attempts = 0
    for attempts in range(1, 6):
        before_ack = dev.last_ack
        tr.add(clock.tick(), "sync-start", f"attempt, pass {attempts} resumes from seq "
                                           f"{before_ack + 1} because that is the last ACK "
                                           "the device heard")
        armed_drop, armed_ack = link.drop_after is not None, link.lose_ack is not None
        rep = pc.sync(link, user, T0 + 60 * attempts, max_attempts=1)
        if rep["drops"] and armed_drop and link.drop_after is None:
            tr.add(clock.tick(), "link-drop", f"frame-drop, the radio link died after "
                                              f"{rep['frames_ok']} good frames on this pass")
        elif rep["drops"] and armed_ack and link.lose_ack is None:
            tr.add(clock.tick(), "link-drop", "lost-ack, the PC committed its rows but the "
                                              "device never heard the acknowledgement, so it "
                                              "will resend that frame")
        if rep["acked"]:
            tr.add(clock.tick(), "ack", f"commit, the PC wrote {rep['new']} new rows, skipped "
                                        f"{rep['dup']} it already had, and acknowledged seq "
                                        f"{rep['acked']}")
        if dev.last_ack == dev.head:
            tr.add(clock.tick(), "sync-done", f"clear, every one of the {dev.head} records is "
                                              "acknowledged and the ring is free to reuse")
            break

    seqs = [r[0] for r in pc.db.execute("SELECT seq FROM solve ORDER BY seq")]
    dupes = len(seqs) - len(set(seqs))
    ok = seqs == list(range(1, n + 1)) and dev.last_ack == n and dupes == 0
    tr.settle(ok, f"the link dropped once and one ACK was lost, yet {attempts} passes carried "
                  f"seq 1 to {n} into SQLite with {dupes} duplicates; resuming from the last "
                  "ACK replays a frame the PC already holds and it is discarded by sequence")
    return tr


RUNNERS = {"happy": case_happy, "short-touch": case_short_touch, "plus2": case_plus2,
           "dnf": case_dnf, "log-full": case_log_full, "power-cut": case_power_cut,
           "ble-drop": case_ble_drop}


# ---- command line --------------------------------------------------------------
def show_list():
    print("Haitay core demo cases, replayed from code/sim/haitay without any hardware.")
    print()
    print(f"  {'path':<7} {'case':<13} description")
    print(f"  {'-' * 7} {'-' * 13} {'-' * 56}")
    print(f"  {'happy':<7} {'happy':<13} {CASES['happy']}")
    for c in ALT:
        print(f"  {'alt':<7} {c:<13} {CASES[c]}")
    print()
    print("  python -I code/sim/test/run_core_demo.py --path happy")
    print("  python -I code/sim/test/run_core_demo.py --path alt --case short-touch")
    print("  python -I code/sim/test/run_core_demo.py --path all")
    print()
    print("  --with-display  list every panel redraw instead of one summary line; the table")
    print("                  hides them by default because at 4 Hz they bury the solve")
    print()
    print(f"  traces land in {os.path.relpath(OUT, ROOT)}/<case>.json, schema {SCHEMA}")
    print("  the JSON always holds every redraw, whatever the table shows")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(add_help=True, description=__doc__.splitlines()[0])
    ap.add_argument("--list", action="store_true", help="list the paths and cases")
    ap.add_argument("--path", choices=["happy", "alt", "all"], help="which path to replay")
    ap.add_argument("--case", choices=sorted(CASES), help="one alternative case by name")
    ap.add_argument("--with-display", action="store_true",
                    help="list every panel redraw instead of one summary line")
    args = ap.parse_args(argv[1:])

    if args.list or (not args.path and not args.case):
        return show_list()

    if args.case and args.path in (None, "alt"):
        wanted = [args.case]
    elif args.path == "happy":
        wanted = ["happy"]
    elif args.path == "alt":
        wanted = ALT
    else:
        wanted = ["happy"] + ALT

    os.makedirs(WORK, exist_ok=True)
    good = 0
    for name in wanted:
        tr = RUNNERS[name]()
        good += render(tr, tr.write(), args.with_display)
    print()
    print(f"{good}/{len(wanted)} cases pass")
    return 0 if good == len(wanted) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
