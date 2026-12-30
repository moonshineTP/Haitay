"""Run every integration check in the Haitay repository.

Usage (from Haitay/):  python Code/verify.py

The script checks the pieces that make the project run as one system:
web dashboard and single-file bundle, cloud schema, firmware host tests and
prebuilt flasher bundle, the Python simulator, Wokwi host checks and the
report figures refreshed by the simulation.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
FAILS = []


def run(name, cmd, cwd=ROOT, timeout=300, expect=None, check=None):
    try:
        r = subprocess.run(cmd, cwd=str(cwd), env=ENV, capture_output=True,
                           timeout=timeout)
    except Exception as exc:
        FAILS.append(name)
        print(f"[FAIL] {name}: {exc}")
        return None
    out = (r.stdout + r.stderr).decode("utf-8", errors="replace")
    ok = r.returncode == 0
    if expect and expect not in out:
        ok = False
    if check:
        try:
            ok = ok and bool(check(out))
        except Exception:
            ok = False
    if ok:
        tail = out.strip().splitlines()[-1] if out.strip() else "ok"
        print(f"[PASS] {name}: {tail[:160]}")
    else:
        FAILS.append(name)
        print(f"[FAIL] {name} (exit {r.returncode})")
        for line in out.strip().splitlines()[-12:]:
            print("    " + line)
    return out


def guarded(name, fn):
    try:
        fn()
    except Exception as exc:
        FAILS.append(name)
        print(f"[FAIL] {name}: {exc}")


def check_web_bundle_size():
    p = ROOT / "Code" / "web" / "web-xem-thu.html"
    if p.stat().st_size < 50000:
        raise AssertionError("generated HTML is unexpectedly small")
    print(f"[PASS] web single-file output: {p.stat().st_size} bytes")


def check_web_assets():
    web = ROOT / "Code" / "web"
    html = (web / "index.html").read_text(encoding="utf-8")
    refs = re.findall(r'(?:src|href)="([^"]+)"', html)
    missing = [x for x in refs if not x.startswith("http") and not (web / x).exists()]
    if missing:
        raise AssertionError(f"missing local refs: {missing}")
    manifest = web / "fw" / "manifest.json"
    if not manifest.exists():
        raise AssertionError("fw/manifest.json missing")
    print(f"[PASS] web assets: {len(refs)} references resolved, fw manifest present")


def check_firmware_bundle():
    web = ROOT / "Code" / "web"
    manifest = json.loads((web / "fw" / "manifest.json").read_text(encoding="utf-8"))
    config = (ROOT / "Code" / "firmware" / "haitay" / "config.h").read_text(encoding="utf-8")
    version = re.search(r'#define\s+FW_VERSION\s+"([^"]+)"', config).group(1)
    if manifest.get("version") != version:
        raise AssertionError(f"manifest {manifest.get('version')} != firmware {version}")
    for build in manifest.get("builds", []):
        for part in build.get("parts", []):
            p = web / "fw" / part["path"]
            if not p.exists() or p.stat().st_size == 0:
                raise AssertionError(f"missing firmware part {part['path']}")
    print(f"[PASS] firmware bundle: version {version}, all manifest parts present")


def check_cloud_schema():
    schema = (ROOT / "Code" / "cloud" / "schema.sql").read_text(encoding="utf-8")
    store = (ROOT / "Code" / "web" / "store.js").read_text(encoding="utf-8")
    for table in ("topics", "sessions", "solves"):
        if f"create table if not exists {table}" not in schema:
            raise AssertionError(f"schema misses table {table}")
        if f'from("{table}")' not in store:
            raise AssertionError(f"store.js does not use table {table}")
    for token in ("import_sessions", "penalty", "deleted", "first_seq", "device_id"):
        if token not in schema:
            raise AssertionError(f"schema misses {token}")
    if 'rpc("import_sessions"' not in store:
        raise AssertionError("store.js does not call import_sessions")
    print("[PASS] cloud schema: tables, penalty column and import_sessions match web")


def main():
    if not (ROOT / "Code" / "web" / "index.html").exists():
        print("Run this script from the Haitay repository.")
        return 2

    # Web dashboard, single-file preview and built assets.
    run("web cross-audit", ["node", "Code/web/test/cross_audit.js"],
        expect="14/14 cross-boundary QA checks pass")
    run("web single-file bundle", [PY, "-I", "Code/web/gom-mot-file.py"],
        expect="web-xem-thu.html")
    guarded("web single-file output", check_web_bundle_size)
    guarded("web assets", check_web_assets)
    guarded("cloud schema", check_cloud_schema)
    guarded("firmware bundle", check_firmware_bundle)

    # Firmware logic test compiled on the host (keep the exe name relative: non-ASCII path).
    fw_dir = ROOT / "Code" / "firmware" / "test"
    exe = fw_dir / "verify_fw_test.exe"
    try:
        run("firmware host test compile",
            ["g++", "-std=c++17", "-O2", "-o", exe.name, "test.cpp"], cwd=fw_dir)
        if exe.exists():
            run("firmware host test run", [str(exe)], cwd=fw_dir,
                expect="TẤT CẢ ĐẠT")
    finally:
        if exe.exists():
            exe.unlink()

    # Simulator, Wokwi host harness and report figures.
    run("sim serial ingest", [PY, "-I", "Code/sim/test/ingest_multi_boot.py"],
        expect="12/12 ingest checks pass")
    run("sim Wokwi core-logic check",
        [PY, "-I", "Code/sim/test/core-logic-check/check.py"],
        expect="20/20 host checks pass")
    run("sim scenarios", [PY, "-I", "Code/sim/test/run_scenarios.py"],
        expect="17/17 passed")
    run("sim ablations", [PY, "-I", "Code/sim/test/run_ablations.py"],
        expect="A6 no RTC")
    run("sim core demo", [PY, "-I", "Code/sim/test/run_core_demo.py", "--path", "all"],
        expect="7/7 cases pass")
    for fig in ("sim_rolling.png", "sim_timing.png"):
        p = ROOT / "Presentation" / "Report" / "figures" / fig
        if not p.exists():
            FAILS.append(f"report figure {fig}")
            print(f"[FAIL] report figure missing: {p}")

    if FAILS:
        print(f"\n{len(FAILS)} check(s) failed: {', '.join(FAILS)}")
        return 1
    print("\nALL INTEGRATION CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
