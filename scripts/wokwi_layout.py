"""Generate code/wokwi/diagram.json from measured part geometry, then check it.

Usage (from Haitay/):
    python -I scripts/wokwi_layout.py            check only; exit 1 on a problem or on drift
    python -I scripts/wokwi_layout.py --write    regenerate code/wokwi/diagram.json

The pin map is read from the `PIN_* = n` constants in code/wokwi/sketch.ino, so the
drawing always wires the GPIOs the firmware drives. Layout rationale: code/wokwi/LAYOUT.md.

Geometry sources (30-11-2026):
- board-esp32-s3-devkitc-1: wokwi-boards board.json (mm, x 3.7795 px/mm)
- pushbutton, pushbutton-6mm, ds1307, ili9341: wokwi-elements pinInfo
- breadboard holes: fitted from ~20 public diagrams with plugged parts
  x(col) = 14.9 + 9.6*col, rows a..j, rails tp/tn top, bp/bn bottom,
  rail hole k sits in column k + 2 + (k-1)//5 on the full board.
Every part rotates about its own centre (CSS default), which the fit confirms.
"""
import itertools, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKETCH = os.path.join(ROOT, "code", "wokwi", "sketch.ino")
DIAGRAM = os.path.join(ROOT, "code", "wokwi", "diagram.json")
DIAGRAM_REL = "code/wokwi/diagram.json"          # printed instead of the non-ASCII absolute path
MM = 3.7795

# ---------------------------------------------------------------- pin map from the firmware
def sketch_pins(path):
    """Return {"PAD_L": "4", ...} from every `PIN_NAME = n` constant in the sketch."""
    with open(path, encoding="utf-8") as f:
        found = re.findall(r"\bPIN_(\w+)\s*=\s*(\d+)", f.read())
    pins = {}
    for name, gpio in found:
        if pins.setdefault(name, gpio) != gpio:
            raise ValueError(f"PIN_{name} is defined twice with different GPIOs")
    return pins

PIN = sketch_pins(SKETCH)

# ---------------------------------------------------------------- breadboard
BB = dict(id="bb1", type="wokwi-breadboard", left=0.0, top=0.0, w=645.0, h=207.0)
ROW = dict(a=49.2, b=58.8, c=68.4, d=78.0, e=87.6, f=116.4, g=126.0, h=135.6, i=145.2, j=154.8)
RAIL = dict(tp=12.6, tn=22.2, bp=184.8, bn=194.4)

def hx(col):
    return BB["left"] + 14.9 + 9.6 * col

def rail_col(k):
    return k + 2 + (k - 1) // 5

def rail_k(col):
    for k in range(1, 51):
        if rail_col(k) == col:
            return k
    raise ValueError(f"no rail hole in column {col}")

def rail(r, col):
    """Return (pin name, (x, y)) for the rail hole of rail r in column col."""
    k = rail_k(col)
    return f"bb1:{r}.{k}", (hx(col), BB["top"] + RAIL[r])

# ---------------------------------------------------------------- ESP32-S3
ESP_W, ESP_H = 25.527 * MM, 70.057 * MM
J1 = ["3V3.1", "3V3.2", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3",
      "46", "9", "10", "11", "12", "13", "14", "5V", "GND.1"]
J3 = ["GND.2", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35",
      "0", "45", "48", "47", "21", "20", "19", "GND.3", "GND.4"]
ESP_PINS = {}
for n, name in enumerate(J1):
    ESP_PINS[name] = (1.343 * MM, (7.667 + 2.54 * n) * MM)
for n, name in enumerate(J3):
    ESP_PINS[name] = (24.19 * MM, (7.667 + 2.54 * n) * MM)

C0 = 9                          # breadboard column of 3V3.1 (J1 left end)
ESP_ROT = 270                   # J1 faces down onto row i, J3 onto row b

# ---------------------------------------------------------------- generic parts
PB = dict(w=67.28, h=45.35, label=12.0,
          pins={"1.l": (0, 13), "2.l": (0, 32), "1.r": (67, 13), "2.r": (67, 32)})
PB6 = dict(w=28.02, h=22.68, label=12.0,
           pins={"1.l": (0, 2.2), "2.l": (0, 21), "1.r": (28, 2.2), "2.r": (28, 21)})
ILI = dict(w=46.5 * MM, h=77.6 * MM, label=0.0,
           pins={n: (x, 287.2) for n, x in [("VCC", 48.3), ("GND", 57.9012), ("CS", 67.5024),
                 ("RST", 77.1036), ("D/C", 86.7048), ("MOSI", 96.306), ("SCK", 105.9072),
                 ("LED", 115.5084), ("MISO", 125.1096)]})
RTC = dict(w=25.8 * MM, h=22.212 * MM, label=0.0,
           pins={"GND": (9.5, 15), "5V": (9.5, 25), "SDA": (9.5, 34.5), "SCL": (9.5, 44), "SQW": (9.5, 54)})
ESPG = dict(w=ESP_W, h=ESP_H, label=0.0, pins=ESP_PINS)

def rot(px, py, r, w, h):
    cx, cy = w / 2, h / 2
    a = math.radians(r)
    dx, dy = px - cx, py - cy
    return cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)

def bbox(geo, left, top, r):
    """Visual box of a rotated element (label included below an unrotated button)."""
    w, h = geo["w"], geo["h"] + geo["label"]
    if r % 180 == 0:
        return (left, top, left + w, top + h)
    cx, cy = left + w / 2, top + h / 2
    return (cx - h / 2, cy - w / 2, cx + h / 2, cy + w / 2)

PARTS = []   # dicts with id, type, left, top, rotate, attrs, geo
def part(pid, ptype, geo, left, top, rotate=0, attrs=None):
    PARTS.append(dict(id=pid, type=ptype, geo=geo, left=round(left, 2), top=round(top, 2),
                      rotate=rotate, attrs=attrs or {}))

def pin(ref):
    pid, name = ref.split(":", 1)
    if pid == "bb1":
        r, rest = name.split(".")
        if r in RAIL:
            return (hx(rail_col(int(rest))), BB["top"] + RAIL[r])
        col, half_row = int(r[:-1]), rest
        return (hx(col), BB["top"] + ROW[half_row])
    p = next(q for q in PARTS if q["id"] == pid)
    g = p["geo"]
    x, y = g["pins"][name]
    if p["rotate"]:
        x, y = rot(x, y, p["rotate"], g["w"], g["h"])
    return (p["left"] + x, p["top"] + y)

# ---------------------------------------------------------------- placement
part("bb1", "wokwi-breadboard", dict(w=BB["w"], h=BB["h"], label=0, pins={}), BB["left"], BB["top"])

# ESP straddles the gap: J1 (all used GPIOs) in row i, J3 in row b.
x31, y31 = rot(*ESP_PINS["3V3.1"], ESP_ROT, ESP_W, ESP_H)
part("esp", "board-esp32-s3-devkitc-1", ESPG, hx(C0) - x31, BB["top"] + ROW["i"] - y31, ESP_ROT)
col_of = {name: C0 + n for n, name in enumerate(J1)}      # J1 and J3 share columns

# Display above the right half: VCC over tp, GND over tn, LED over tp.
D = 33                                                    # column of lcd1:VCC
PIN_Y = BB["top"] - 24.0                                  # module pin row, 24 px above the board
part("lcd1", "wokwi-ili9341", ILI, hx(D) - 48.3, PIN_Y - 287.2)

# RTC (DS3231 stand-in) right of the display, rotated so its pins face the board.
R = 51                                                    # column of rtc1:GND
gx, gy = rot(9.5, 15, 270, RTC["w"], RTC["h"])
part("rtc1", "wokwi-ds1307", RTC, hx(R) - gx, PIN_Y - gy, 270, {"initTime": "now"})

# Pads: Stackmat style, left and right of the board, same height.
PAD_TOP = 80.0
part("btn1", "wokwi-pushbutton", PB, BB["left"] - 110, PAD_TOP, 0,
     {"color": "green", "label": "PAD L", "key": "a"})
part("btn2", "wokwi-pushbutton", PB, BB["left"] + 690, PAD_TOP, 0,
     {"color": "green", "label": "PAD R", "key": "l"})

# Function buttons: one tidy row under the board, 6 mm parts as in the BOM.
BTN_TOP = 310.0
FX = [185.0, 275.0, 365.0]
part("btn3", "wokwi-pushbutton-6mm", PB6, FX[0], BTN_TOP, 0, {"color": "yellow", "label": "PENALTY", "key": "1"})
part("btn4", "wokwi-pushbutton-6mm", PB6, FX[1], BTN_TOP, 0, {"color": "blue", "label": "SESSION", "key": "2"})
part("btn5", "wokwi-pushbutton-6mm", PB6, FX[2], BTN_TOP, 0, {"color": "white", "label": "SYNC", "key": "3"})

# Presenter button alone in the bottom-right corner.
part("btn6", "wokwi-pushbutton", PB, BB["left"] + 690, 300.0, 0,
     {"color": "red", "label": "BOTH PADS", "key": "b"})

# ---------------------------------------------------------------- wiring
WIRES = []    # (src, dst, colour, waypoints between src and dst, net tag)
def wire(src, dst, colour, pts=(), net=None):
    WIRES.append(dict(src=src, dst=dst, colour=colour, pts=list(pts), net=net))

E = lambda n: f"esp:{n}"
X = lambda n: pin(E(n))[0]

# Power entry: one wire each, straight down onto the bottom rails.
wire(E("3V3.1"), rail("bp", col_of["3V3.1"])[0], "red", net="3V3")
wire(E("GND.1"), rail("bn", col_of["GND.1"])[0], "black", net="GND")
# Rails split between holes 25 and 26 on the full board: bridge all four.
for r, c in (("tp", "red"), ("tn", "black"), ("bp", "red"), ("bn", "black")):
    wire(f"bb1:{r}.25", f"bb1:{r}.26", c, net="3V3" if r.endswith("p") else "GND")
# Bottom rails feed the top rails at the right end.
wire(rail("bp", 59)[0], rail("tp", 59)[0], "red", net="3V3")
wire(rail("bn", 60)[0], rail("tn", 60)[0], "black", net="GND")

LANE0 = BB["top"] + BB["h"] + 11       # first lane under the board
def lane(n):
    return LANE0 + 8 * n

def bundle(pairs, first, colour):
    """Route (pin-map name, target) pairs as nested U-shapes under the board.

    The rightmost J1 source takes the shallowest lane, so a bundle is crossing-free
    exactly when the pin map orders its targets to match. Returns the next free lane.
    """
    ordered = sorted(pairs, key=lambda p: -X(PIN[p[0]]))
    for n, (name, dst) in enumerate(ordered, first):
        g = PIN[name]
        wire(E(g), dst, colour(dst), [(X(g), lane(n)), (pin(dst)[0], lane(n))], net=f"G{g}")
    return first + len(ordered)

# SPI to the display, then I2C to the RTC outside it.
nxt = bundle([("TFT_SCK", "lcd1:SCK"), ("TFT_MOSI", "lcd1:MOSI"), ("TFT_DC", "lcd1:D/C"),
              ("TFT_RST", "lcd1:RST"), ("TFT_CS", "lcd1:CS")], 0, lambda d: "orange")
nxt = bundle([("SDA", "rtc1:SDA"), ("SCL", "rtc1:SCL")], nxt,
             lambda d: "blue" if d.endswith("SDA") else "purple")
# Module power drops onto the top rails.
for ref, r, c in (("lcd1:VCC", "tp", "red"), ("lcd1:GND", "tn", "black"), ("lcd1:LED", "tp", "red"),
                  ("rtc1:5V", "tp", "red"), ("rtc1:GND", "tn", "black")):
    x, _ = pin(ref)
    col = round((x - BB["left"] - 14.9) / 9.6)
    wire(ref, rail(r, col)[0], c, net="3V3" if r == "tp" else "GND")

# BOTH: next lane, then down into its top-left pin.
bx, by = pin("btn6:1.l")
wire(E(PIN["BOTH"]), "btn6:1.l", "green", [(X(PIN["BOTH"]), lane(nxt)), (bx, lane(nxt))], net="G" + PIN["BOTH"])
gx2, gy2 = pin("btn6:2.r")
wire("btn6:2.r", rail("bn", 61)[0], "black", [(gx2 + 10, gy2), (gx2 + 10, BB["top"] + RAIL["bn"])], net="GND")

# Function buttons: a staircase, the same nesting rule with the last leg going down.
bundle([("SELECT", "btn3:1.r"), ("SESSION", "btn4:1.r"), ("SYNC", "btn5:1.r")], nxt + 1, lambda d: "yellow")
# Their grounds share one bus under the labels and climb to bn between PAD R and PENALTY.
BUS_Y = BTN_TOP + PB6["h"] + PB6["label"] + 9
BUS_COL = col_of["7"]                                      # free column next to GPIO 7
for pid in ("btn3", "btn4", "btn5"):
    x, y = pin(f"{pid}:2.l")
    wire(f"{pid}:2.l", rail("bn", BUS_COL)[0], "black",
         [(x - 8, y), (x - 8, BUS_Y), (hx(BUS_COL), BUS_Y)], net="GND")

# PAD L: lane under the board, out to the left, up into its bottom-right pin.
lx, ly = pin("btn1:2.r")
wire(E(PIN["PAD_L"]), "btn1:2.r", "green",
     [(X(PIN["PAD_L"]), lane(0)), (lx + 18, lane(0)), (lx + 18, ly)], net="G" + PIN["PAD_L"])
gx3, gy3 = pin("btn1:1.r")
wire("btn1:1.r", rail("tn", 3)[0], "black", [(hx(3), gy3)], net="GND")

# PAD R: the long cable around the bottom, up the right side.
DEEP = BUS_Y + 36
rx, ry = pin("btn2:2.r")
wire(E(PIN["PAD_R"]), "btn2:2.r", "green",
     [(X(PIN["PAD_R"]), DEEP), (rx + 43, DEEP), (rx + 43, ry)], net="G" + PIN["PAD_R"])
gx4, gy4 = pin("btn2:1.l")
wire("btn2:1.l", rail("tn", 61)[0], "black", [(hx(61), gy4)], net="GND")

# ---------------------------------------------------------------- emit
def moves(p0, pts):
    out, (cx, cy) = [], p0
    for (x, y) in pts:
        dx, dy = round(x - cx, 2), round(y - cy, 2)
        if abs(dx) > 0.05 and abs(dy) > 0.05:
            raise ValueError(f"diagonal waypoint {p0}->{(x, y)}")
        if abs(dy) > 0.05:
            out.append(f"v{dy:g}")
        elif abs(dx) > 0.05:
            out.append(f"h{dx:g}")
        cx, cy = x, y
    return out or ["v0"]

def emit():
    parts = []
    for p in PARTS:
        d = {"type": p["type"], "id": p["id"], "top": p["top"], "left": p["left"]}
        if p["rotate"]:
            d["rotate"] = p["rotate"]
        d["attrs"] = p["attrs"]
        parts.append(d)
    conns = [["esp:TX", "$serialMonitor:RX", "", []], ["esp:RX", "$serialMonitor:TX", "", []]]
    for w in WIRES:
        conns.append([w["src"], w["dst"], w["colour"], moves(pin(w["src"]), w["pts"])])
    for name in J1:
        conns.append([E(name), f"bb1:{col_of[name]}b.i", "", ["$bb"]])
    for n, name in enumerate(J3):
        conns.append([E(name), f"bb1:{C0 + n}t.b", "", ["$bb"]])
    lines = ['{', '  "version": 1,', '  "author": "Haitay",', '  "editor": "wokwi",', '  "parts": [']
    lines += [("    " + json.dumps(p, ensure_ascii=True) + ("," if i < len(parts) - 1 else "")) for i, p in enumerate(parts)]
    lines += ['  ],', '  "connections": [']
    lines += [("    " + json.dumps(c, ensure_ascii=True) + ("," if i < len(conns) - 1 else "")) for i, c in enumerate(conns)]
    lines += ['  ],', '  "dependencies": {}', '}', '']
    return "\n".join(lines)

# ---------------------------------------------------------------- checks
def polyline(w):
    return [pin(w["src"])] + w["pts"] + [pin(w["dst"])]

def segs(pl):
    return [(pl[i], pl[i + 1]) for i in range(len(pl) - 1)]

def cross(s, t):
    (a, b), (c, d) = s, t
    sv, tv = abs(a[0] - b[0]) < .5, abs(c[0] - d[0]) < .5
    if sv == tv:
        return False
    v, hz = (s, t) if sv else (t, s)
    x = v[0][0]; y0, y1 = sorted((v[0][1], v[1][1]))
    y = hz[0][1]; x0, x1 = sorted((hz[0][0], hz[1][0]))
    return x0 + .5 < x < x1 - .5 and y0 + .5 < y < y1 - .5

def overlap(s, t):
    (a, b), (c, d) = s, t
    for ax in (0, 1):
        o = 1 - ax
        if abs(a[o] - b[o]) < .5 and abs(c[o] - d[o]) < .5 and abs(a[o] - c[o]) < 2:
            lo1, hi1 = sorted((a[ax], b[ax])); lo2, hi2 = sorted((c[ax], d[ax]))
            if min(hi1, hi2) - max(lo1, lo2) > 1:
                return True
    return False

def check(text):
    """Print every check and return the number of problems found."""
    problems = 0
    def report(label, found):
        nonlocal problems
        problems += bool(found)
        print(f"{label}: {found or 'none'}")
    d = json.loads(text)
    ids = {p["id"] for p in d["parts"]}
    report("endpoints with unknown part id", [c for c in d["connections"] for e in c[:2]
                                              if not e.startswith("$") and e.split(":")[0] not in ids])
    gp = {}
    for c in d["connections"]:
        if c[3] == ["$bb"]:
            continue
        for e in c[:2]:
            if e.startswith("esp:") and e[4:].isdigit():
                gp.setdefault(e, []).append(c[1] if e == c[0] else c[0])
    print("GPIOs wired:", ", ".join(sorted((k[4:] for k in gp), key=int)))
    report("GPIO wired twice", {k: v for k, v in gp.items() if len(v) > 1})
    # PIN_LAMP drives rgb1, the WS2812 that belongs to the board model itself, so the diagram
    # carries no wire for it. The exemption is printed rather than silent, so a reader can see
    # the check was applied and not forgotten.
    ON_BOARD = {"LAMP"}
    print("sketch pins on the board itself:", ", ".join(sorted(ON_BOARD)) or "none")
    report("sketch pins left unwired",
           sorted(n for n, g in PIN.items() if E(g) not in gp and n not in ON_BOARD))
    boxes = {p["id"]: bbox(p["geo"], p["left"], p["top"], p["rotate"]) for p in PARTS}
    hits = []
    for a, b in itertools.combinations(boxes, 2):
        if "bb1" in (a, b) and "esp" in (a, b):
            continue
        A, B = boxes[a], boxes[b]
        if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]:
            hits.append((a, b))
    report("part overlaps", hits)
    allx = [v for b in boxes.values() for v in (b[0], b[2])]
    ally = [v for b in boxes.values() for v in (b[1], b[3])]
    for w in WIRES:
        for p in polyline(w):
            allx.append(p[0]); ally.append(p[1])
    X0, Y0, X1, Y1 = min(allx), min(ally), max(allx), max(ally)
    print(f"diagram extent x {X0:.0f}..{X1:.0f}  y {Y0:.0f}..{Y1:.0f}")
    report("parts in the top-left 200x120 overlay corner",
           [k for k, b in boxes.items() if b[0] < X0 + 200 and b[1] < Y0 + 120])
    xs, ov = [], []
    for w1, w2 in itertools.combinations(WIRES, 2):
        for s in segs(polyline(w1)):
            for t in segs(polyline(w2)):
                if cross(s, t):
                    xs.append((w1["src"], w1["dst"], w2["src"], w2["dst"]))
                if overlap(s, t) and w1["net"] != w2["net"]:
                    ov.append((w1["src"], w2["src"]))
    report("wire crossings", xs)
    report("collinear overlaps between different nets", ov)
    over = []
    for w in WIRES:
        ends = {w["src"].split(":")[0], w["dst"].split(":")[0]}
        for s in segs(polyline(w)):
            for k, b in boxes.items():
                if k == "esp":
                    b = (b[0], b[1], b[2], b[3] - 8)      # J1 pins sit in the bottom 8 px
                elif k == "bb1" or k in ends:
                    continue
                (x0, y0), (x1, y1) = s
                lo_x, hi_x = sorted((x0, x1)); lo_y, hi_y = sorted((y0, y1))
                if lo_x < b[2] - 1 and hi_x > b[0] + 1 and lo_y < b[3] - 1 and hi_y > b[1] + 1:
                    over.append((w["src"], w["dst"], k))
    report("wires over a foreign part", over)
    return problems

if __name__ == "__main__":
    text = emit()
    problems = check(text)
    if "--write" in sys.argv[1:]:
        with open(DIAGRAM, "w", encoding="ascii", newline="\n") as f:
            f.write(text)
        print("wrote", DIAGRAM_REL)
    else:
        with open(DIAGRAM, encoding="ascii") as f:
            drift = f.read() != text
        problems += drift
        print(f"{DIAGRAM_REL} matches the generator: {'no, run with --write' if drift else 'yes'}")
    sys.exit(1 if problems else 0)
