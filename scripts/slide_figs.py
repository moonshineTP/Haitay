"""Build the four figures of deck page 12 (frame 7c, "7. Kết quả mô phỏng").

Usage, from Haitay/:
    python -I scripts/slide_figs.py

Writes into presentation/figures/. The top row of the page is one solve, the bottom row
one practice session:
    sim_pad_signal.png    model: two pad levels, two thresholds, arming window
    sim_timing_chain.png  model of one edge, plus the 400-solve T1 timing error
    sim_solve_events.png  210 min session: records, syncs, user switch, flash sectors
    sim_longrun.png       same session: current per state and power-bank charge left
Inputs: the reference simulator in code/sim, run with fixed seeds. The sector layout of the
12 KB flash ring and the current per state are models; the simulator stores bytes in a flat
ring. Scratch device state goes to tmp/slide_figs/<run>/. Each PNG records run time, seed
and firmware in its metadata.
"""
import math
import os
import random
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
from scipy.stats import gaussian_kde  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SIM = os.path.join(ROOT, "code", "sim")
sys.path.insert(0, SIM)  # -I drops the script folder from sys.path, so add the simulator
sys.path.insert(0, os.path.join(SIM, "test"))  # the scenario suite lives under test/
import run_scenarios  # noqa: E402  main() is guarded; the import only defines functions
from haitay import proto  # noqa: E402
from haitay.device import PowerCut, TimingCore, VirtualDevice  # noqa: E402
from haitay.pc import Link, PcService  # noqa: E402

SEED = 20261130
T1_SEED = 20261113  # run_scenarios.main seeds this rng, and t1_timing draws from it first
RUN = time.strftime("%Y%m%d-%H%M%S")
FIG = os.path.join(ROOT, "presentation", "figures")
WORK = os.path.join(ROOT, "tmp", "slide_figs", RUN)

BLUE, ORANGE, PALE, GRID = "#2a78d6", "#eb6834", "#c5dbf4", "#e1e0d9"
INK, MUTED = "#2b2b2b", "#6e6e6e"
SIZE = (6.3, 2.6)
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5, "axes.axisbelow": True,
    "axes.edgecolor": "#555555", "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": "#555555", "ytick.color": "#555555", "legend.frameon": False,
})


def vn(x, nd=0):
    """Vietnamese number format: dot for thousands, comma for decimals."""
    s = f"{abs(x):,.{nd}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return ("−" if x < 0 and round(abs(x), nd) else "") + s


def vn_axis(nd=0):
    return FuncFormatter(lambda v, _: vn(v, nd))


def save(fig, name, note):
    path = os.path.join(FIG, name)
    fig.savefig(path, dpi=200, metadata={
        "Software": "scripts/slide_figs.py",
        "Description": f"{note}; run {RUN}; seed {SEED}; firmware 0.1.0-sim (reference simulator)"})
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT))


# ---------------------------------------------------------------- figure 1
T_ON, T_OFF = 0.60, 0.40  # touch and release thresholds of the normalised pad level


def first_order(target, tau_on, tau_off):
    """Pad level that follows its target with one time constant (ms) per direction."""
    x = np.zeros_like(target)
    a_on, a_off = 1 - math.exp(-1 / tau_on), 1 - math.exp(-1 / tau_off)
    for k in range(1, len(target)):
        a = a_on if target[k] > x[k - 1] else a_off
        x[k] = x[k - 1] + a * (target[k] - x[k - 1])
    return x


def hysteresis(x, on=T_ON, off=T_OFF):
    out, s = np.zeros(len(x), dtype=int), 0
    for k, v in enumerate(x):
        s = 1 if (s == 0 and v > on) else 0 if (s == 1 and v < off) else s
        out[k] = s
    return out


def fig_pad_signal(nrng):
    n = 8200
    t = np.arange(n)

    def target(land, lift, back, level):
        g = np.zeros(n)
        g[land:lift] = level[land:lift]
        g[back:] = level[back:]
        return g

    # left hand lands first and lifts first; a light press dips the right pad into the band
    lvl_l = 0.78 + 0.03 * np.sin(2 * np.pi * t / 1900)
    lvl_r = 0.90 + 0.02 * np.sin(2 * np.pi * t / 2300 + 1.0) - 0.38 * np.exp(-0.5 * ((t - 1520) / 90) ** 2)
    left = first_order(target(400, 2950, 7300, lvl_l), 6, 9) + nrng.normal(0, 0.02, n)
    right = first_order(target(700, 3030, 7050, lvl_r), 3, 5) + nrng.normal(0, 0.02, n)

    core = TimingCore(debounce=3)
    start, stop, events = core.run(list(hysteresis(left)), list(hysteresis(right)))
    both = max(e[0] for e in events if e[2] and e[0] < start)
    ready = both + TimingCore.ARM_MS
    single = core.run(list((left > T_ON).astype(int)), list((right > T_ON).astype(int)))[0]
    print(f"fig1: both {both} ms, ready {ready}, start {start}, stop {stop}, "
          f"solve {stop - start} ms; one threshold only: start={single}")

    s = t / 1000
    fig, ax = plt.subplots(figsize=SIZE)
    ax.axvspan(both / 1000, start / 1000, color=PALE, alpha=0.7, lw=0, zorder=0)
    ax.axhspan(T_OFF, T_ON, color=GRID, alpha=0.7, lw=0, zorder=0)
    for y in (T_ON, T_OFF):
        ax.axhline(y, color=MUTED, lw=0.7, ls=(0, (4, 3)), zorder=1)
    ax.plot(s, left, color=BLUE, lw=0.8, label="pad trái", zorder=3)
    ax.plot(s, right, color=ORANGE, lw=0.8, label="pad phải", zorder=3)

    mid = (start + stop) / 2000
    ax.text(mid, T_ON + 0.02, f"trên {vn(T_ON, 2)}: tính là chạm", ha="center", va="bottom", fontsize=8, color=MUTED)
    ax.text(mid, T_OFF - 0.02, f"dưới {vn(T_OFF, 2)}: tính là nhả", ha="center", va="top", fontsize=8, color=MUTED)
    ax.text(mid, (T_ON + T_OFF) / 2, "ở giữa: giữ trạng thái trước", ha="center", va="center", fontsize=8,
            color=MUTED)

    ax.annotate("", (both / 1000, 1.04), (ready / 1000, 1.04),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text((both + ready) / 2000, 1.06, "giữ hai tay 1,5 s: sẵn sàng", ha="center", va="bottom", fontsize=8)
    ax.annotate("nhấn nhẹ, chưa xuống\n0,40 nên vẫn là chạm", (1.50, 0.52), (0.78, 0.12), fontsize=8,
                va="bottom", arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.6, shrinkB=2))
    ax.axvline(start / 1000, color=INK, lw=0.7, zorder=2)
    ax.axvline(stop / 1000, color=INK, lw=0.7, zorder=2)
    ax.text(start / 1000 + 0.08, 1.06, "nhấc tay: bắt đầu tính", ha="left", va="bottom", fontsize=8)
    ax.text(stop / 1000 - 0.08, 1.06, "đặt hai tay: dừng", ha="right", va="bottom", fontsize=8)
    ax.annotate("", (start / 1000, 0.13), (stop / 1000, 0.13),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text(mid, 0.15, f"thời gian giải {vn((stop - start) / 1000, 3)} s", ha="center", va="bottom", fontsize=8)

    ax.set_xlim(0, n / 1000)
    ax.set_ylim(-0.08, 1.16)
    ax.set_yticks([0, T_OFF, T_ON, 1])
    ax.yaxis.set_major_formatter(vn_axis(1))
    ax.set_xlabel("Thời gian (s)")
    ax.set_ylabel("Tín hiệu chạm (chuẩn hoá)")
    ax.legend(loc="center", bbox_to_anchor=(mid, 0.84), bbox_transform=ax.transData, ncol=2,
              handlelength=1.4, columnspacing=1.2)
    fig.tight_layout(pad=0.4)
    save(fig, "sim_pad_signal.png", "model: first-order pad level, noise, hysteresis; TimingCore marks")


# ---------------------------------------------------------------- figure 2
def fig_timing_chain():
    errs = run_scenarios.t1_timing(random.Random(T1_SEED))
    e = np.array(errs, dtype=float)
    print(f"fig2: n={len(e)} mean={e.mean():.2f} sd={e.std(ddof=1):.2f} min={e.min():.0f} max={e.max():.0f}")

    fig, (ax, bx) = plt.subplots(1, 2, figsize=SIZE, gridspec_kw={"width_ratios": [2.25, 1]})
    d, k0 = 4.3, 5  # example sensing delay (ms) and the first released sample
    tau = d / math.log(0.85 / T_OFF)
    lane = {"lvl": 3.0, "smp": 2.15, "deb": 1.35, "ts": 0.55}

    # lane 1: the pad level falls through the release threshold after the hand leaves
    ax.add_patch(plt.Rectangle((2, lane["lvl"] - 0.12), 8, 1.05, color=PALE, lw=0, zorder=0))
    ax.text(6, lane["lvl"] + 0.88, "trễ cảm biến cho phép: 2 đến 10 ms", ha="center", va="center", fontsize=8)
    ax.set_title("Độ phân giải mục tiêu: dưới 0,001 s", loc="left", fontsize=9, pad=3)
    tt = np.linspace(-1.5, 12.5, 400)
    lv = np.where(tt < 0, 0.85, 0.85 * np.exp(-np.clip(tt, 0, None) / tau))
    ax.plot(tt, lane["lvl"] + 0.8 * lv, color=BLUE, lw=1.1)
    ax.plot([-1.5, 12.5], [lane["lvl"] + 0.8 * T_OFF] * 2, color=MUTED, lw=0.7, ls=(0, (4, 3)))
    ax.plot(d, lane["lvl"] + 0.8 * T_OFF, "o", ms=4, color=ORANGE, zorder=4)
    ax.text(d + 0.3, lane["lvl"] + 0.8 * T_OFF + 0.08, "xuống dưới ngưỡng nhả", fontsize=8, va="bottom")
    ax.axvline(0, color=INK, lw=0.7)

    # lane 2: 1 kHz samples; one chatter sample before the real edge
    ks = np.arange(-1, 13)
    val = (ks < d).astype(int)
    val[ks == 3] = 0
    ax.scatter(ks[val == 1], [lane["smp"]] * int(val.sum()), s=16, color=BLUE, zorder=3)
    ax.scatter(ks[val == 0], [lane["smp"]] * int((1 - val).sum()), s=16, facecolor="white",
               edgecolor=BLUE, lw=0.9, zorder=3)
    ax.text(3, lane["smp"] - 0.2, "nhiễu", ha="center", va="top", fontsize=8, color=MUTED)
    ax.annotate("", (10, lane["smp"] + 0.25), (11, lane["smp"] + 0.25),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(10.5, lane["smp"] + 0.3, "1 ms", ha="center", va="bottom", fontsize=8)

    # lane 3: three stable samples confirm the edge at sample k0 + 2
    ax.add_patch(plt.Rectangle((k0 - 0.35, lane["deb"] - 0.17), 2.7, 0.34, fc=PALE, ec=BLUE, lw=0.8))
    ax.scatter([k0, k0 + 1, k0 + 2], [lane["deb"]] * 3, s=12, facecolor="white", edgecolor=BLUE, lw=0.9, zorder=3)
    ax.text(k0 + 2.6, lane["deb"], "đủ 3 mẫu như nhau:\nxác nhận đã nhả", va="center", fontsize=8)

    # lane 4: the timestamp is back-dated to the first sample of the stable run
    ax.annotate("", (k0, lane["ts"]), (k0 + 2, lane["ts"]),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text(k0 + 2.3, lane["ts"], f"mốc giờ lấy ở mẫu {k0},\nkhông chờ tới mẫu {k0 + 2}", va="center",
            fontsize=8)
    ax.plot([k0, k0], [lane["ts"], lane["smp"]], color=ORANGE, lw=0.6, ls=":")

    ax.set_yticks([lane["ts"], lane["deb"], lane["smp"], lane["lvl"] + 0.4])
    ax.set_yticklabels(["Mốc giờ", "Chống dội", "Lấy mẫu 1 kHz", "Tín hiệu pad"])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(-1.5, 12.5)
    ax.set_ylim(0.2, 4.15)
    ax.set_xlabel("Thời gian từ lúc tay rời pad (ms)")
    ax.spines["left"].set_visible(False)

    # right panel: measured error of the 400-run T1 scenario as a density
    xs = np.linspace(-12, 12, 481)
    dens = gaussian_kde(e)(xs)
    bx.fill_between(xs, dens, color=PALE, lw=0)
    bx.plot(xs, dens, color=BLUE, lw=1.2)
    bx.plot(xs, np.clip(8 - np.abs(xs), 0, None) / 64, color=ORANGE, lw=1.0, ls=(0, (4, 2)))
    bx.text(4.2, 0.085, "đo được", color=BLUE, fontsize=8, ha="left")
    bx.text(-4.6, 0.085, "lý\nthuyết", color=ORANGE, fontsize=8, ha="right")
    for b in (-10, 10):
        bx.axvline(b, color=MUTED, lw=0.7, ls=":")
    bx.text(9.6, 0.185, "giới\nhạn", ha="right", va="top", fontsize=8, color=MUTED)
    bx.text(0, -0.006, f"độ lệch chuẩn {vn(e.std(ddof=1), 2)} ms", ha="center", va="top", fontsize=8)
    bx.set_xlim(-12, 12)
    bx.set_ylim(-0.03, 0.2)
    bx.set_xticks([-10, 0, 10])
    bx.xaxis.set_major_formatter(vn_axis())
    bx.set_yticks([])
    bx.spines["left"].set_visible(False)
    bx.set_xlabel("Giờ đo trừ giờ thật (ms)")
    bx.set_title(f"{len(e)} lần giải giả lập", loc="left", fontsize=9, pad=3)
    fig.tight_layout(pad=0.4, w_pad=1.0)
    save(fig, "sim_timing_chain.png", "model of one edge; T1 timing error of 400 seeded runs")


# ---------------------------------------------------------------- one practice session
# Figures 3 and 4 read the same run: a 210 min session on the reference device and PC.
T0 = 1_791_849_600  # same epoch as run_scenarios
SESSION_MIN = 210
PRIOR = 245  # synced records already on the device from earlier sessions
SECTOR_SLOTS, N_SECTORS = 256, 3  # 12 KB flash ring: three 4 KB sectors of 16-byte records
# user, first minute, last minute, solves, median solve time (ms)
PLAYERS = (("A", 2, 95, 34, 21_000), ("B", 110, 205, 29, 24_000))
EDITS = (("A", 5, proto.PEN_PLUS2), ("A", 24, proto.PEN_DNF), ("B", 11, proto.PEN_PLUS2))
SYNC_A_MIN, SWITCH_MIN, SYNC_END_MIN = 50, 104, 207
BANK_OFF = (98, 102)  # the power bank cuts out at idle until the cuber presses its button
CABLE_PULL_MIN = 160  # the cable comes out while one record is being written
# current per device state (mA), from the chap3 preop table; 3.3 V currents taken at 5 V
I_PRACTICE = 107.9 + 80 + 0.2  # ESP32-S3 at 240 MHz, TFT with backlight, DS3231
I_IDLE = 22.0 + 45.1 + 0.2     # ESP32-S3 at 80 MHz, backlight, DS3231
I_BLE, SYNC_S = 176.0, 2       # radio on top of the rest while a sync runs
I_MAX_MA = 365.0
AUTO_OFF = (30, 90)            # Anker: below this draw a power bank may switch its output off
BANK_MAH, USABLE = 5000, 0.58  # printed capacity at 3.6 V; mAh at 5 V per printed mAh


class SectorMap:
    """Model of the 12 KB flash ring: which sector holds each record, and each erase."""

    def __init__(self):
        self.seqs = [set() for _ in range(N_SECTORS)]
        self.log, self.erases = [], []

    @staticmethod
    def sector(seq):
        return (seq - 1) % (SECTOR_SLOTS * N_SECTORS) // SECTOR_SLOTS

    def write(self, seq):
        self.seqs[self.sector(seq)].add(seq)

    def erase_acked(self, t, head, last_ack, wipe=False):
        """Erase sectors whose records the PC acknowledged; the head sector only on a wipe."""
        for s, held in enumerate(self.seqs):
            if held and max(held) <= last_ack and (wipe or s != self.sector(head)):
                held.clear()
                self.erases.append((t, s, wipe))

    def snapshot(self, t, last_ack):
        for s, held in enumerate(self.seqs):
            state = "empty" if not held else "acked" if max(held) <= last_ack else "pending"
            self.log.append((t, s, state))


def run_session(rng):
    work = os.path.join(WORK, "session")
    dev = VirtualDevice(work, rtc_valid=True)
    pc = PcService(os.path.join(work, "pc.sqlite"))
    users = {name: pc.create_user(name) for name, *_ in PLAYERS}
    sm = SectorMap()
    dev.rtc_unix, dev.session = T0 - 86_400, 7
    for _ in range(PRIOR):
        sm.write(dev.record_solve(int(rng.lognormvariate(math.log(22_000), 0.15))))
    pc.sync(Link(dev), users["A"], T0 - 86_400)
    dev.new_session()
    dev.rtc_unix, dev.uptime_s = T0, 0

    events = []
    for name, a, b, count, solve_ms in PLAYERS:
        gaps = [rng.lognormvariate(0, 0.45) for _ in range(count + 1)]
        t, scale = float(a), (b - a) / sum(gaps)
        for i, g in enumerate(gaps[:-1]):
            t += g * scale
            events.append([t, "solve", name, i, int(rng.lognormvariate(math.log(solve_ms), 0.15))])
    cut = min((e for e in events if e[2] == "B"), key=lambda e: abs(e[0] - CABLE_PULL_MIN))
    cut[1] = "cut"
    for name, i, pen in EDITS:
        t = next(e[0] for e in events if e[2] == name and e[3] == i)
        events.append([t + 0.4, "edit", name, i, pen])
    events += [[SYNC_A_MIN, "sync", "A"], [SWITCH_MIN, "switch", "A"], [SYNC_END_MIN, "sync", "B"],
               [BANK_OFF[0], "off"], [BANK_OFF[1], "boot"], [cut[0] + 1, "boot"]]
    events.sort(key=lambda e: e[0])

    out = {"solves": [], "edits": [], "lost": [], "syncs": [], "off": [], "checks": [],
           "erases": sm.erases, "sector_log": sm.log, "sessions": [(0.0, dev.session)]}
    seq_of, boot_t, pending = {}, 0.0, None
    sm.snapshot(0.0, dev.last_ack)
    for t, kind, *arg in events:
        dev.uptime_s = int((t - boot_t) * 60)
        if kind == "solve":
            seq_of[tuple(arg[:2])] = seq = dev.record_solve(arg[2])
            sm.write(seq)
            out["solves"].append(t)
        elif kind == "edit":
            sm.write(dev.edit(seq_of[tuple(arg[:2])], penalty=arg[2]))
            out["edits"].append((t, arg[2]))
        elif kind in ("cut", "off"):
            pending = (t, {s: dict(r) for s, r in dev.records.items()}, dev.head + 1 if kind == "cut" else None)
            if kind == "cut":
                try:
                    dev.record_solve(arg[2], cut_after=7)  # 7 of 16 bytes land, then the supply drops
                except PowerCut:
                    out["lost"].append(t)
        elif kind == "boot":
            dev = VirtualDevice(work, rtc_valid=True)  # reboot scans the ring; the DS3231 kept the time
            dev.rtc_unix, boot_t = T0 + int(t * 60), t
            t_off, before, attempted = pending
            intact = all(dev.records.get(s) == r for s, r in before.items())
            out["checks"].append((t_off, t, intact, attempted is None or attempted not in dev.records))
            out["off"].append((t_off, t))
        else:  # sync, or sync then wipe for the user switch
            sent = dev.head - dev.last_ack
            pc.sync(Link(dev), users[arg[0]], T0 + int(t * 60))
            out["syncs"].append((t, sent))
            if kind == "switch":
                out["wipe_ok"] = dev.write_control(proto.cmd(proto.CMD_WIPE)) == "OK"
                out["sessions"].append((t, dev.session))
            sm.erase_acked(t, dev.head, dev.last_ack, wipe=kind == "switch")
        sm.snapshot(t, dev.last_ack)

    per_user = dict(pc.db.execute("SELECT x.user_id, COUNT(*) FROM solve s JOIN session x "
                                  "ON s.session_id = x.session_id GROUP BY x.user_id").fetchall())
    out["per_user"] = {name: per_user.get(uid, 0) for name, uid in users.items()}
    out["unsynced_end"] = dev.head - dev.last_ack
    print(f"session: {len(out['solves'])} solves kept, {len(out['lost'])} lost to the cable pull, "
          f"{len(out['edits'])} edits, syncs {[(round(t), n) for t, n in out['syncs']]}, "
          f"erases {[(round(t), s, w) for t, s, w in out['erases']]}, wipe ok {out.get('wipe_ok')}, "
          f"reboot checks {out['checks']}, PC rows per user {out['per_user']}, "
          f"unsynced at end {out['unsynced_end']}")
    return out


# ---------------------------------------------------------------- figure 3
SECTOR_COLOR = {"pending": "#f6c3ad", "acked": PALE, "empty": "#f3f2ee"}
SECTOR_LABEL = {"pending": "chưa ACK", "acked": "PC đã ACK", "empty": "trống"}


def fig_session_log(sc):
    lanes = ["Phiên", "Bản ghi 16 B", "Đồng bộ", "Sector 0", "Sector 1", "Sector 2"]
    y = {name: len(lanes) - 1 - i for i, name in enumerate(lanes)}
    fig, ax = plt.subplots(figsize=SIZE)
    for a, b in sc["off"]:
        ax.axvspan(a, max(b, a + 1.2), color="#cfcfcf", alpha=0.7, lw=0, zorder=0)
        ax.text((a + b) / 2, len(lanes) - 0.45, "mất điện", ha="center", va="bottom", fontsize=8, color=MUTED)

    ends = [t for t, _ in sc["sessions"][1:]] + [SESSION_MIN]
    for (t0, sid), t1, (name, *_) in zip(sc["sessions"], ends, PLAYERS):
        ax.barh(y["Phiên"], t1 - t0, left=t0, height=0.55, color="#ecebe6", ec="white", lw=1.5)
        ax.text(t0 + 3, y["Phiên"], f"phiên {sid}, PC gán cho người {name}", va="center", fontsize=8)

    yr = y["Bản ghi 16 B"]
    ax.vlines(sc["solves"], yr - 0.22, yr + 0.22, color=BLUE, lw=0.8)
    for t, pen in sc["edits"]:
        ax.vlines(t, yr - 0.22, yr + 0.22, color=ORANGE, lw=1.4)
        ax.text(t, yr + 0.27, "+2" if pen == proto.PEN_PLUS2 else "DNF", ha="center", va="bottom",
                fontsize=8, color=ORANGE)
    for t in sc["lost"]:
        ax.plot(t, yr, "x", color=INK, ms=5, mew=1.2, zorder=4)
        ax.text(t + 2, yr - 0.3, "ghi dở bị loại", va="top", fontsize=8)

    for t, sent in sc["syncs"]:
        ax.plot(t, y["Đồng bộ"], "^", color=BLUE, ms=6, zorder=4)
        last = t > SESSION_MIN - 20
        ax.text(t - 2 if last else t + 2, y["Đồng bộ"], f"gửi {sent}", va="center", fontsize=8,
                ha="right" if last else "left")

    for s in range(N_SECTORS):
        rows = [(t, st) for t, ss, st in sc["sector_log"] if ss == s]
        segs = []
        for t, st in rows:
            if not segs or segs[-1][1] != st:
                segs.append([t, st])
        for (t0, st), t1 in zip(segs, [r[0] for r in segs[1:]] + [SESSION_MIN]):
            ax.barh(y[f"Sector {s}"], t1 - t0, left=t0, height=0.55, color=SECTOR_COLOR[st], lw=0)
    for t, s, wipe in sc["erases"]:
        ax.plot(t, y[f"Sector {s}"], "x", color=INK, ms=5, mew=1.2, zorder=4)
        ax.text(t + 2, y[f"Sector {s}"], "xoá khi đổi người" if wipe else "xoá khi rảnh",
                va="center", fontsize=8)

    ax.set_yticks([y[n] for n in lanes])
    ax.set_yticklabels(lanes)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, SESSION_MIN)
    ax.set_ylim(-0.5, len(lanes) - 0.05)
    ax.set_xlabel("Thời gian trong buổi tập (phút)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=SECTOR_COLOR[k]) for k in SECTOR_LABEL]
    ax.legend(handles, list(SECTOR_LABEL.values()), loc="lower right", bbox_to_anchor=(1.0, 0.99), ncol=3,
              fontsize=8, handlelength=1.0, columnspacing=1.0, borderaxespad=0)
    fig.tight_layout(pad=0.4)
    save(fig, "sim_solve_events.png", "one 210 min session on VirtualDevice and PcService; "
         "sector layout of the 12 KB flash ring modelled")


# ---------------------------------------------------------------- figure 4
def fig_session_power(sc):
    t = np.arange(0, SESSION_MIN, 0.02)
    cur = np.full_like(t, I_IDLE)
    for _, a, b, *_ in PLAYERS:
        cur[(t >= a) & (t < b)] = I_PRACTICE
    for a, b in sc["off"]:
        cur[(t >= a) & (t < b)] = 0.0
    used = np.cumsum(cur) * 0.02 / 60
    for ts, _ in sc["syncs"]:
        used[t >= ts] += I_BLE * SYNC_S / 3600
    usable = BANK_MAH * USABLE
    left, bound = usable - used, usable - I_MAX_MA * t / 60
    end_model, end_bound = usable - used[-1], usable - I_MAX_MA * SESSION_MIN / 60
    print(f"fig4: used {used[-1]:.0f} mAh, left {end_model:.0f} ({100 * end_model / usable:.0f}%), "
          f"bound left {end_bound:.0f} ({100 * end_bound / usable:.0f}%)")

    fig, (ax, bx) = plt.subplots(2, 1, figsize=SIZE, sharex=True, gridspec_kw={
        "height_ratios": [1, 1.15], "hspace": 0.12, "left": 0.1, "right": 0.985, "bottom": 0.16, "top": 0.97})
    ax.axhspan(*AUTO_OFF, color="#f6c3ad", alpha=0.6, lw=0, zorder=0)
    ax.text(4, sum(AUTO_OFF) / 2, "dưới 90 mA: sạc có thể tự ngắt", va="center", fontsize=8, color=ORANGE)
    ax.axhline(I_MAX_MA, color=ORANGE, lw=0.9, ls=(0, (4, 3)))
    ax.text(1, I_MAX_MA + 8, "cận trên 365 mA", va="bottom", fontsize=8, color=ORANGE)
    ax.plot(t, cur, color=BLUE, lw=1.2, drawstyle="steps-post")
    for ts, _ in sc["syncs"]:
        i = min(int(ts / 0.02), len(cur) - 1)
        ax.vlines(ts, cur[i], cur[i] + I_BLE, color=BLUE, lw=1.0)
    ax.text(sc["syncs"][0][0] + 2, I_PRACTICE + I_BLE - 10, "đồng bộ BLE", va="top", fontsize=8, color=BLUE)
    ax.annotate("sạc tự ngắt", (BANK_OFF[0] + 2, 4), (114, 300), fontsize=8, va="center",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.6, shrinkA=1))
    ax.annotate("rút cáp", (sc["off"][-1][0] + 0.5, 4), (168, 300), fontsize=8, va="center",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.6, shrinkA=1))
    ax.set_ylim(0, 420)
    ax.set_yticks([0, 200, 400])
    ax.set_ylabel("Dòng (mA)")

    bx.plot(t, left, color=BLUE, lw=1.5)
    bx.plot(t, bound, color=ORANGE, lw=1.1, ls=(0, (4, 3)))
    bx.text(SESSION_MIN - 1, end_model - 90, f"còn {vn(end_model)} mAh ({vn(100 * end_model / usable)}%)",
            ha="right", va="top", fontsize=8, color=BLUE)
    bx.text(SESSION_MIN - 1, end_bound - 60, f"cận trên: còn {vn(end_bound)} mAh ({vn(100 * end_bound / usable)}%)",
            ha="right", va="top", fontsize=8, color=ORANGE)
    bx.text(2, 1260, f"đầu buổi {vn(usable)} mAh dùng được ở 5 V\n(vỏ ghi {vn(BANK_MAH)} mAh ở 3,6 V)",
            va="bottom", fontsize=8)
    bx.set_ylim(1200, 3100)
    bx.set_yticks([1500, 2000, 2500, 3000])
    bx.yaxis.set_major_formatter(vn_axis())
    bx.set_ylabel("Sạc còn (mAh)")
    bx.set_xlim(0, SESSION_MIN)
    bx.set_xlabel("Thời gian trong buổi tập (phút)")
    fig.align_ylabels([ax, bx])
    save(fig, "sim_longrun.png", "same session: current per state from the chap3 preop table; "
         "power bank 5,000 mAh at 0.58 usable")


def main():
    os.makedirs(FIG, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    fig_pad_signal(np.random.default_rng(SEED))
    fig_timing_chain()
    sc = run_session(random.Random(SEED))
    fig_session_log(sc)
    fig_session_power(sc)
    return 0


if __name__ == "__main__":
    sys.exit(main())
