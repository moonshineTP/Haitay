"""Build the four figures of deck page 12 (frame 7c, "7. Kết quả mô phỏng").

Usage, from Haitay/:
    python -I scripts/slide_figs.py

Writes into presentation/figures/:
    sim_pad_signal.png    model: two pad levels, hysteresis band, arming window
    sim_timing_chain.png  model of one edge, plus the 400-run T1 timing error
    sim_solve_events.png  one solve traced by the core demo, plus event counts
    sim_longrun.png       60 min session: ring occupancy and power-bank draw
Inputs: the reference simulator in code/sim, run with fixed seeds, and the event traces
that code/sim/test/run_core_demo.py writes to tmp/sim/core_demo/. Scratch device state goes
to tmp/slide_figs/<run>/. Each PNG records run time, seed and firmware in its metadata.
"""
import glob
import json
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
from haitay.device import TimingCore, VirtualDevice  # noqa: E402
from haitay.pc import Link, PcService  # noqa: E402

SEED = 20261130
T1_SEED = 20261113  # run_scenarios.main seeds this rng, and t1_timing draws from it first
RUN = time.strftime("%Y%m%d-%H%M%S")
FIG = os.path.join(ROOT, "presentation", "figures")
WORK = os.path.join(ROOT, "tmp", "slide_figs", RUN)
TRACE_DIR = os.path.join(ROOT, "tmp", "sim", "core_demo")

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


def tag(ax, text, x=1.0, y=1.0):
    """Corner label that says whether a panel rests on a model or a simulator run."""
    ax.text(x, y, text, transform=ax.transAxes, ha="right", va="top", fontsize=8,
            fontweight="bold", color=MUTED, zorder=10,
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#9a9a9a", lw=0.6))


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
    ax.text(mid, T_ON + 0.02, "ngưỡng chạm " + vn(T_ON, 2), ha="center", va="bottom", fontsize=8, color=MUTED)
    ax.text(mid, T_OFF - 0.02, "ngưỡng nhả " + vn(T_OFF, 2), ha="center", va="top", fontsize=8, color=MUTED)
    ax.text(mid, (T_ON + T_OFF) / 2, "dải trễ", ha="center", va="center", fontsize=8, color=MUTED)

    ax.annotate("", (both / 1000, 1.04), (ready / 1000, 1.04),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text((both + ready) / 2000, 1.06, "giữ đủ 1,5 s: sẵn sàng", ha="center", va="bottom", fontsize=8)
    ax.annotate("nhấn nhẹ, vẫn\ntrong dải trễ", (1.50, 0.52), (0.85, 0.12), fontsize=8, va="bottom",
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.6, shrinkB=2))
    ax.axvline(start / 1000, color=INK, lw=0.7, zorder=2)
    ax.axvline(stop / 1000, color=INK, lw=0.7, zorder=2)
    ax.text(start / 1000 + 0.08, 1.06, "tay đầu nhấc: bắt đầu", ha="left", va="bottom", fontsize=8)
    ax.text(stop / 1000 - 0.08, 1.06, "đủ hai tay: dừng", ha="right", va="bottom", fontsize=8)
    ax.annotate("", (start / 1000, 0.13), (stop / 1000, 0.13),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.7, shrinkA=0, shrinkB=0))
    ax.text(mid, 0.15, f"lượt giải {vn((stop - start) / 1000, 3)} s", ha="center", va="bottom", fontsize=8)

    ax.set_xlim(0, n / 1000)
    ax.set_ylim(-0.08, 1.16)
    ax.set_yticks([0, T_OFF, T_ON, 1])
    ax.yaxis.set_major_formatter(vn_axis(1))
    ax.set_xlabel("Thời gian (s)")
    ax.set_ylabel("Mức chạm chuẩn hoá")
    ax.legend(loc="center", bbox_to_anchor=(mid, 0.84), bbox_transform=ax.transData, ncol=2,
              handlelength=1.4, columnspacing=1.2)
    tag(ax, "MÔ HÌNH")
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
    ax.text(6, lane["lvl"] + 0.88, "trễ chạm chấp nhận: 2 đến 10 ms", ha="center", va="center", fontsize=8)
    ax.set_title("Mục tiêu phân giải: dưới 0,001 s", loc="left", fontsize=9, pad=3)
    tt = np.linspace(-1.5, 12.5, 400)
    lv = np.where(tt < 0, 0.85, 0.85 * np.exp(-np.clip(tt, 0, None) / tau))
    ax.plot(tt, lane["lvl"] + 0.8 * lv, color=BLUE, lw=1.1)
    ax.plot([-1.5, 12.5], [lane["lvl"] + 0.8 * T_OFF] * 2, color=MUTED, lw=0.7, ls=(0, (4, 3)))
    ax.plot(d, lane["lvl"] + 0.8 * T_OFF, "o", ms=4, color=ORANGE, zorder=4)
    ax.text(d + 0.3, lane["lvl"] + 0.8 * T_OFF + 0.08, "qua ngưỡng nhả", fontsize=8, va="bottom")
    ax.axvline(0, color=INK, lw=0.7)

    # lane 2: 1 kHz samples; one chatter sample before the real edge
    ks = np.arange(-1, 13)
    val = (ks < d).astype(int)
    val[ks == 3] = 0
    ax.scatter(ks[val == 1], [lane["smp"]] * int(val.sum()), s=16, color=BLUE, zorder=3)
    ax.scatter(ks[val == 0], [lane["smp"]] * int((1 - val).sum()), s=16, facecolor="white",
               edgecolor=BLUE, lw=0.9, zorder=3)
    ax.text(3, lane["smp"] - 0.2, "dội", ha="center", va="top", fontsize=8, color=MUTED)
    ax.annotate("", (10, lane["smp"] + 0.25), (11, lane["smp"] + 0.25),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(10.5, lane["smp"] + 0.3, "1 ms", ha="center", va="bottom", fontsize=8)

    # lane 3: three stable samples confirm the edge at sample k0 + 2
    ax.add_patch(plt.Rectangle((k0 - 0.35, lane["deb"] - 0.17), 2.7, 0.34, fc=PALE, ec=BLUE, lw=0.8))
    ax.scatter([k0, k0 + 1, k0 + 2], [lane["deb"]] * 3, s=12, facecolor="white", edgecolor=BLUE, lw=0.9, zorder=3)
    ax.text(k0 + 2.6, lane["deb"], "3 mẫu ổn định: xác nhận", va="center", fontsize=8)

    # lane 4: the timestamp is back-dated to the first sample of the stable run
    ax.annotate("", (k0, lane["ts"]), (k0 + 2, lane["ts"]),
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text(k0 + 2.3, lane["ts"], f"ghi lùi về mẫu {k0}", va="center", fontsize=8)
    ax.plot([k0, k0], [lane["ts"], lane["smp"]], color=ORANGE, lw=0.6, ls=":")

    ax.set_yticks([lane["ts"], lane["deb"], lane["smp"], lane["lvl"] + 0.4])
    ax.set_yticklabels(["Mốc giờ", "Chống dội", "Mẫu 1 kHz", "Mức chạm"])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(-1.5, 12.5)
    ax.set_ylim(0.2, 4.15)
    ax.set_xlabel("Thời gian từ lúc tay rời pad (ms)")
    ax.spines["left"].set_visible(False)
    tag(ax, "MÔ HÌNH")

    # right panel: measured error of the 400-run T1 scenario as a density
    xs = np.linspace(-12, 12, 481)
    dens = gaussian_kde(e)(xs)
    bx.fill_between(xs, dens, color=PALE, lw=0)
    bx.plot(xs, dens, color=BLUE, lw=1.2)
    bx.plot(xs, np.clip(8 - np.abs(xs), 0, None) / 64, color=ORANGE, lw=1.0, ls=(0, (4, 2)))
    bx.text(4.2, 0.085, f"{len(e)} lượt", color=BLUE, fontsize=8, ha="left")
    bx.text(-4.6, 0.085, "hiệu\nhai trễ", color=ORANGE, fontsize=8, ha="right")
    for b in (-10, 10):
        bx.axvline(b, color=MUTED, lw=0.7, ls=":")
    bx.text(0, -0.006, f"σ = {vn(e.std(ddof=1), 2)} ms", ha="center", va="top", fontsize=8)
    bx.set_xlim(-12, 12)
    bx.set_ylim(-0.03, 0.2)
    bx.set_xticks([-10, 0, 10])
    bx.xaxis.set_major_formatter(vn_axis())
    bx.set_yticks([])
    bx.spines["left"].set_visible(False)
    bx.set_xlabel("Sai số (ms)")
    bx.set_title("T1: sai số trong ±10 ms", loc="left", fontsize=9, pad=3)
    tag(bx, "CHẠY MÔ PHỎNG")
    fig.tight_layout(pad=0.4, w_pad=1.0)
    save(fig, "sim_timing_chain.png", "model of one edge; T1 timing error of 400 seeded runs")


# ---------------------------------------------------------------- figure 4
T0 = 1_791_849_600  # same epoch as run_scenarios
I_MAX_MA = 365.0    # upper bound of the device current, chap3 preop table
USABLE = 0.58       # mAh at 5 V per mAh printed on the power bank, chap3 preop
BANK_MAH = 5000
SESSION_MIN = 210
# name, first minute, last minute, solves, median solve (ms). 18 solves in 60 min keep the
# forecast mean cycle of 200 s; the break between phases is the long right tail.
PHASES = (("3x3", 0, 22, 13, 22_000), ("4x4", 38, 60, 5, 80_000))
SYNC_MIN = (24, 60)


def session_mix(rng, sig=0.45):
    """Solve completions over 60 min: (t_s, solve_ms). Lognormal gaps, scaled to the phase."""
    out = []
    for _, a, b, count, solve_ms in PHASES:
        gaps = [rng.lognormvariate(0, sig) for _ in range(count + 1)]  # last gap runs to phase end
        t, scale = a * 60.0, (b - a) * 60.0 / sum(gaps)
        for g in gaps[:-1]:
            t += g * scale
            out.append((t, int(rng.lognormvariate(math.log(solve_ms), 0.15))))
    return out


def fig_longrun(rng):
    os.makedirs(WORK, exist_ok=True)
    dev = VirtualDevice(os.path.join(WORK, "longrun"), rtc_valid=True)
    dev.rtc_unix = T0
    pc = PcService(os.path.join(WORK, "longrun", "pc.sqlite"))
    user = pc.create_user("A")
    solves = session_mix(rng)
    steps = [(0.0, 0)]
    todo = sorted([(t, "solve", ms) for t, ms in solves] + [(m * 60.0, "sync", 0) for m in SYNC_MIN])
    for t, kind, ms in todo:
        dev.tick(int(t) - dev.uptime_s)
        if kind == "solve":
            dev.record_solve(ms)
        else:
            pc.sync(Link(dev), user, T0 + dev.uptime_s)
        steps.append((t, dev.read_state()["unsynced"]))
    n, peak = len(solves), max(u for _, u in steps)
    gaps = np.diff([0.0] + [t for t, _ in solves])
    skew = float(((gaps - gaps.mean()) ** 3).mean() / gaps.std() ** 3)
    print(f"fig4: {n} solves in 60 min, mean cycle {3600 / n:.0f} s, gap skewness {skew:.2f}, "
          f"peak unsynced {peak}, synced rows {pc.db.execute('SELECT COUNT(*) FROM solve').fetchone()[0]}")

    # broken time axis at one scale: the 60 min drawn, then the 210 min target
    lo, hi = (0, 63), (188, 214)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=SIZE, sharey=True, gridspec_kw={
        "width_ratios": [lo[1] - lo[0], hi[1] - hi[0]], "wspace": 0.05,
        "left": 0.095, "right": 0.875, "bottom": 0.17, "top": 0.97})
    ex, ex2 = ax.twinx(), ax2.twinx()
    e_top = 1500
    for e_ax in (ex, ex2):
        e_ax.set_ylim(0, e_top)
        e_ax.grid(False)
    ex.set_yticks([])
    ex2.spines["right"].set_visible(True)
    ex2.yaxis.set_major_formatter(vn_axis())
    ex2.set_ylabel("Đã rút từ sạc dự phòng (mAh)")
    ax2.spines["left"].set_visible(False)
    ax2.tick_params(axis="y", length=0)
    ax.set_xlim(*lo)
    ax2.set_xlim(*hi)
    ax2.set_xticks([SESSION_MIN])
    brk = dict(marker=[(-1, -1.6), (1, 1.6)], markersize=7, linestyle="none", color="#555555",
               mec="#555555", mew=0.8, clip_on=False)
    ax.plot([1], [0], transform=ax.transAxes, **brk)
    ax2.plot([0], [0], transform=ax2.transAxes, **brk)

    tm = [t / 60 for t, _ in steps] + [60]
    ax.step(tm, [u for _, u in steps] + [0], where="post", color=BLUE, lw=1.3, label="khe chưa đồng bộ")
    for m in SYNC_MIN:
        ax.plot(m, 0, marker="^", color=BLUE, ms=6, clip_on=False, zorder=5)
    ax.text(SYNC_MIN[0] + 0.8, 0.4, "đồng bộ", fontsize=8, color=BLUE, va="bottom")
    for name, a, b, *_ in PHASES:
        ax.text((a + b) / 2, 1.0, name, transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=8)
    ax.text(30, 1.0, "nghỉ", transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=8, color=MUTED)
    ax.text(PHASES[0][2] - 1, peak + 0.5, f"đỉnh {peak}/512 khe", fontsize=8, ha="right", va="bottom")

    tt = np.linspace(0, 60, 200)
    ex.plot(tt, I_MAX_MA * tt / 60, color=ORANGE, lw=1.5, label="điện lượng rút, cận trên 365 mA")
    for e_ax, (a, b) in ((ex, (60, lo[1])), (ex2, (hi[0], SESSION_MIN))):
        tp = np.linspace(a, b, 50)
        e_ax.plot(tp, I_MAX_MA * tp / 60, color=ORANGE, lw=1.2, ls=(0, (4, 3)))
    e210 = I_MAX_MA * SESSION_MIN / 60
    ex2.plot(SESSION_MIN, e210, "o", color=ORANGE, ms=4.5, zorder=5)
    ax2.axvline(SESSION_MIN, color=MUTED, lw=0.7, ls=":")
    ex2.text(SESSION_MIN - 1.2, e210 - 150, f"≈ {vn(round(e210, -1))} mAh\n"
             f"= {vn(100 * e210 / (BANK_MAH * USABLE))}% của\n{vn(BANK_MAH * USABLE)} mAh\ndùng được",
             ha="right", va="top", fontsize=8)

    ax.set_xlabel("Thời gian trong buổi tập (phút)", x=0.62)
    ax.set_ylabel("Khe chưa đồng bộ (trần 512)")
    ax.set_ylim(0, peak + 4)
    ax.set_yticks(range(0, peak + 4, 4))
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ex.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", bbox_to_anchor=(0.40, 0.74), fontsize=8, handlelength=1.6)
    tag(ax, "MÔ HÌNH")
    save(fig, "sim_longrun.png", "modeled solve mix and current; ring occupancy from VirtualDevice")


# ---------------------------------------------------------------- figure 3
LANES = ("Trạng thái", "Cạnh pad", "Ghi 16 B", "Tính Ao", "Màn hình", "Đồng bộ")
STATE_COLOR = {"IDLE": GRID, "ARMING": PALE, "READY": "#8db7ea", "RUNNING": BLUE, "STOPPED": "#f6c3ad"}


def load_trace(name):
    with open(os.path.join(TRACE_DIR, name), encoding="utf-8") as f:
        d = json.load(f)
    if d.get("schema") != "haitay.core_demo.v1":
        raise SystemExit(f"{name}: unexpected schema {d.get('schema')}")
    return d


def ecdf(ax, vals, **kw):
    x = np.sort(np.asarray(vals, dtype=float))
    y = np.arange(1, len(x) + 1) / len(x)
    ax.step(np.r_[x[0] - 1, x], np.r_[0, y], where="post", **kw)


def fig_solve_events():
    if not glob.glob(os.path.join(TRACE_DIR, "happy.json")):
        print("fig3: skipped, no happy.json in", os.path.relpath(TRACE_DIR, ROOT))
        return
    d = load_trace("happy.json")
    ev = d["events"]
    kinds = {}
    for e in ev:
        kinds.setdefault(e["kind"], []).append(e)
    sec = lambda e: e["t_ms"] / 1000  # noqa: E731
    st = kinds["state"]
    start = next(sec(e) for e in st if e["state_to"] == "RUNNING")
    stop = next(sec(e) for e in st if e["state_to"] == "STOPPED")
    sync = [sec(e) for e in ev if e["kind"] in ("sync-start", "ack", "sync-done")]
    seg_a, seg_b = (0.0, start + 1.0), (stop - 0.4, max(sync) + 0.2)
    y = {name: len(LANES) - 1 - i for i, name in enumerate(LANES)}

    fig = plt.figure(figsize=SIZE)
    outer = fig.add_gridspec(1, 2, width_ratios=[4.55, 1.75], wspace=0.22,
                             left=0.13, right=0.985, bottom=0.17, top=0.9)
    inner = outer[0].subgridspec(1, 2, width_ratios=[seg_a[1] - seg_a[0], seg_b[1] - seg_b[0]], wspace=0.04)
    ax = fig.add_subplot(inner[0])
    ax2 = fig.add_subplot(inner[1], sharey=ax)
    cx = fig.add_subplot(outer[1])

    # state lane: one bar per state, cut from the transitions TimingCore produced
    bounds = [(0.0, "IDLE")] + [(sec(e), e["state_to"]) for e in st] + [(seg_b[1], None)]
    for a_ax in (ax, ax2):
        for (t0, name), (t1, _) in zip(bounds, bounds[1:]):
            a_ax.barh(y["Trạng thái"], t1 - t0, left=t0, height=0.55, color=STATE_COLOR[name], lw=0)
        for e in kinds.get("edge", []):
            on = e["detail"].split(", ", 1)[0] == "on"
            a_ax.plot(sec(e), y["Cạnh pad"] + (0.14 if e["pad"] == "L" else -0.14), "^" if on else "v",
                      ms=5, color=BLUE if e["pad"] == "L" else ORANGE, zorder=4)
        for e in kinds.get("display", []):
            a_ax.plot([sec(e)] * 2, [y["Màn hình"] - 0.22, y["Màn hình"] + 0.22], color=MUTED, lw=0.9)
        for e in kinds.get("commit", []):
            a_ax.plot(sec(e), y["Ghi 16 B"], "s", ms=5, color=ORANGE, zorder=4)
        for e in kinds.get("stats", []):
            a_ax.plot(sec(e), y["Tính Ao"], "o", ms=5, color=BLUE, zorder=4)
        a_ax.barh(y["Đồng bộ"], max(sync) - min(sync), left=min(sync), height=0.4, color=PALE, ec=BLUE, lw=0.6)
        for e in kinds.get("ack", []):
            a_ax.plot(sec(e), y["Đồng bộ"], "D", ms=4, color=BLUE, zorder=4)
        for e in kinds.get("solve", []):  # the commit point: the measurement is final here
            a_ax.axvline(sec(e), color=ORANGE, lw=0.9, ls=(0, (3, 2)), zorder=3)
    arm = next(sec(e) for e in st if e["state_to"] == "ARMING")
    ready = next(sec(e) for e in st if e["state_to"] == "READY")
    ax.text((arm + ready) / 2, y["Trạng thái"], "ARMING", ha="center", va="center", fontsize=8)
    ax.text((ready + start) / 2, y["Trạng thái"] + 0.32, "READY", ha="center", va="bottom", fontsize=8)
    ax.text((start + seg_a[1]) / 2, y["Trạng thái"], "RUNNING", ha="center", va="center", fontsize=8, color="white")
    ax2.text(stop + 0.08, y["Trạng thái"], "STOPPED", ha="left", va="center", fontsize=8)
    ax2.text(stop - 0.05, len(LANES) - 0.35, f"điểm chốt, giải {vn(stop - start, 3)} s", ha="left",
             va="bottom", fontsize=8, color=ORANGE)
    ax.text(0.45, y["Cạnh pad"], "▲ chạm, ▼ nhả", fontsize=8, va="center", color=MUTED)
    if kinds.get("commit"):
        ax2.text(sec(kinds["commit"][0]) + 0.08, y["Ghi 16 B"], "bản ghi 16 B, CRC", va="center", fontsize=8)
    if kinds.get("stats"):
        lag = kinds["stats"][0]["t_ms"] - kinds["commit"][0]["t_ms"] if kinds.get("commit") else 0
        ax2.text(sec(kinds["stats"][0]) + 0.08, y["Tính Ao"], f"Ao5, Ao12 sau {lag} ms", va="center", fontsize=8)
    ax2.text(min(sync) - 0.06, y["Đồng bộ"], "ACK sau COMMIT", ha="right", va="center", fontsize=8)

    ax.set_xlim(*seg_a)
    ax2.set_xlim(*seg_b)
    ax.set_ylim(-0.6, len(LANES) - 0.35)
    ax.set_yticks([y[n] for n in LANES])
    ax.set_yticklabels(LANES)
    ax.tick_params(axis="y", length=0)
    ax2.tick_params(axis="y", length=0, labelleft=False)
    ax2.spines["left"].set_visible(False)
    for a_ax in (ax, ax2):
        a_ax.grid(axis="y", visible=False)
        a_ax.xaxis.set_major_formatter(vn_axis())
    brk = dict(marker=[(-1, -1.6), (1, 1.6)], markersize=7, linestyle="none", color="#555555",
               mec="#555555", mew=0.8, clip_on=False)
    ax.plot([1], [0], transform=ax.transAxes, **brk)
    ax2.plot([0], [0], transform=ax2.transAxes, **brk)
    fig.text((ax.get_position().x0 + ax2.get_position().x1) / 2, 0.03, "Thời gian từ đầu vết (s)",
             ha="center", va="bottom")
    tag(ax, "CHẠY MÔ PHỎNG", x=0.97, y=0.6)

    # right panel: events per solve over the replayed solves, as a step curve
    # total = edges + states + writes + stats + display; the core part excludes display redraws
    per = d["event_counts"]["per_solve"]
    full = [p["total"] for p in per]
    core_n = [p["total"] - p.get("display", 0) for p in per]
    ecdf(cx, core_n, color=ORANGE, lw=1.4)
    cx.text(min(core_n) + 2, 0.86, f"lõi: {vn(min(core_n))}" if len(set(core_n)) == 1 else "lõi",
            color=ORANGE, fontsize=8)
    if full != core_n:
        ecdf(cx, full, color=BLUE, lw=1.4)
        cx.text(min(full) - 2, 0.55, "kèm\nmàn hình", color=BLUE, fontsize=8, ha="right")
    cx.set_xlim(min(core_n) - 4, max(full) + 4)
    cx.set_ylim(0, 1.05)
    cx.set_yticks([0, 0.5, 1])
    cx.yaxis.set_major_formatter(vn_axis(1))
    cx.set_xlabel("Sự kiện mỗi lượt")
    cx.set_title(f"{len(per)} lượt, tỉ lệ tích luỹ", loc="left", fontsize=9, pad=3)
    print(f"fig3: {len(ev)} events, solve {stop - start:.3f} s, display {len(kinds.get('display', []))}, "
          f"core totals {sorted(set(core_n))}")
    save(fig, "sim_solve_events.png", "core_demo happy trace (TimingCore, VirtualDevice, PcService); "
         "display ticks modelled by core-logic")


def main():
    os.makedirs(FIG, exist_ok=True)
    nrng = np.random.default_rng(SEED)
    fig_pad_signal(nrng)
    fig_timing_chain()
    fig_solve_events()
    fig_longrun(random.Random(SEED))
    return 0


if __name__ == "__main__":
    sys.exit(main())
