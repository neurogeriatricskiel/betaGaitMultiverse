"""Overnight recompute driver (detached). One fresh process per subject x universe job, then group / summary /
explorer stages. Memory: start >= 3.0 GB free, kill < 2.5 GB (whole process tree). Resumable (done markers).
A job killed at the floor is retried once later in its dataset's queue; 3 consecutive kills stop the run.
Keeps the machine awake (SetThreadExecutionState) and releases it at the end.
STATUS.txt = summary block (top, rewritten after every job) + one line per job start / finish (newest at the bottom).
Usage: python run_recompute.py
"""
import ctypes
import json
import os
import pickle
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import psutil

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from paths import RC, ROOT  # noqa: E402
START_GB, FLOOR_GB = 3.0, 2.5
LOG = RC / "status_log.txt"
STATE = {"kills": 0, "consec_kills": 0, "ctrl_fail": 0, "failed": 0, "done": 0, "skipped_done": 0, "stop": None,
         "timing": [], "projection": "", "stage": "jobs", "t_start": time.time(), "durations": {"stepup": [], "jacobsen": []}}
TOTAL = {}


def free():
    return psutil.virtual_memory().available / 1e9


def awake(on=True):
    try:
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
    except Exception:
        pass


def log(m):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {m}\n")
    write_status()


def write_status():
    n_tot = sum(TOTAL.values())
    n_done = len(list((RC / "done").glob("*.done")))
    durs = STATE["durations"]
    eta = []
    for ds in ("stepup", "jacobsen"):
        left = TOTAL.get(ds, 0) - len(list((RC / "done").glob(f"{ds}_*.done")))
        if left > 0:
            d = durs[ds] or durs["stepup"]
            if d:
                eta.append(f"{ds} {left} jobs x {sum(d) / len(d):.0f} s = {left * sum(d) / len(d) / 3600:.1f} h")
    head = ["=" * 100, "SUMMARY (rewritten after every job)",
            f"  updated {datetime.now():%Y-%m-%d %H:%M:%S}; stage: {STATE['stage']}"]
    if STATE["stop"]:
        head.insert(1, f"  RUN STOPPED: {STATE['stop']}")
    head += [f"  jobs done {n_done} / {n_tot} (stepup {len(list((RC / 'done').glob('stepup_*.done')))}/{TOTAL.get('stepup', 0)}, "
             f"jacobsen {len(list((RC / 'done').glob('jacobsen_*.done')))}/{TOTAL.get('jacobsen', 0)}); kills {STATE['kills']}; "
             f"job controls failed {STATE['ctrl_fail']}; group controls failed {STATE.get('group_ctrl_fail', 0)}; "
             f"other failures {STATE['failed']}",
             f"  ETA (remaining jobs x mean runtime): {'; '.join(eta) or '-'}"]
    if STATE["projection"]:
        head += ["  STEP 1 timing / projection:", *[f"    {x}" for x in STATE["projection"].splitlines()]]
    head += ["=" * 100, ""]
    body = LOG.read_text(encoding="utf-8") if LOG.exists() else ""
    tmp = RC / "STATUS.tmp"
    tmp.write_text("\n".join(head) + "\n" + body, encoding="utf-8")
    os.replace(tmp, RC / "STATUS.txt")


def tree(p):
    try:
        kids = p.children(recursive=True)
    except psutil.Error:
        kids = []
    s = 0
    for q in [p, *kids]:
        try:
            s += q.memory_info().rss
        except psutil.Error:
            pass
    return s / 1e9


def run(tag, cmd, logname):
    waited = False
    while free() < START_GB:
        if not waited:
            log(f"{tag}: waiting for {START_GB} GB free (now {free():.2f} GB)")
            waited = True
        time.sleep(20)
    (RC / "logs").mkdir(exist_ok=True)
    log(f"{tag}: start, free {free():.2f} GB")
    t0 = time.time()
    with open(RC / "logs" / logname, "w", encoding="utf-8") as lf:
        p = subprocess.Popen(cmd, cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT,
                             env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8",
                                  "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"})
        pr = psutil.Process(p.pid)
        peak, low = 0.0, free()
        while p.poll() is None:
            peak = max(peak, tree(pr))
            low = min(low, free())
            if low < FLOOR_GB:
                for q in pr.children(recursive=True):
                    try:
                        q.kill()
                    except psutil.Error:
                        pass
                p.kill()
                p.wait()
                dt = time.time() - t0
                log(f"{tag}: KILLED after {dt:.0f} s (free < {FLOOR_GB} GB), peak RSS {peak:.2f} GB, lowest free {low:.2f} GB")
                return "killed", dt, peak, low
            time.sleep(0.3)
    dt = time.time() - t0
    rc = p.returncode
    state = "done" if rc == 0 else ("CONTROL FAILED" if rc == 3 else f"FAILED exit {rc}")
    log(f"{tag}: {state} in {dt:.0f} s, peak RSS {peak:.2f} GB, lowest free {low:.2f} GB")
    with open(RC / "units_runtime.tsv", "a", encoding="utf-8") as h:
        h.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{tag}\t{state}\t{dt:.0f}\t{peak:.3f}\t{low:.3f}\n")
    return ("done" if rc == 0 else ("control" if rc == 3 else "failed")), dt, peak, low


def index_maps():
    pk = pickle.load(open(ROOT / "results/multiverse/stepup/comet/results/multiverse_results.pkl", "rb"))
    st = sorted(pk["universe_1"]["subjects_ok"], key=lambda s: int(s[1:]))
    C = pd.read_csv(ROOT / "archive/participant_level/jacobsen/jacobsen_universe_subject_contrasts.tsv", sep="\t",
                    dtype={"subject": str})
    jc = sorted(C[C.in_speccurve_cohort].subject.unique())
    for ds, subs in (("stepup", st), ("jacobsen", jc)):
        (RC / ds).mkdir(parents=True, exist_ok=True)
        f = RC / ds / "index_map.json"
        if not f.exists():
            f.write_text(json.dumps({s: i + 1 for i, s in enumerate(subs)}, indent=1), encoding="utf-8")
    return st, jc


def job(ds, subj, u, imap):
    tag = f"{ds} i{imap[ds][subj]:02d} u{u:02d}"
    marker = RC / "done" / f"{ds}_i{imap[ds][subj]:02d}_u{u:02d}.done"
    if marker.exists():
        return "already"
    res, dt, peak, low = run(tag, [sys.executable, str(HERE.parent / "rc_job.py"), ds, subj, str(u)],
                             f"{ds}_i{imap[ds][subj]:02d}_u{u:02d}.log")
    if res == "killed":
        STATE["kills"] += 1
        STATE["consec_kills"] += 1
        if STATE["consec_kills"] >= 3:
            STATE["stop"] = f"stopped after 3 consecutive kills at the {FLOOR_GB} GB floor (last: {tag}); resumable"
            log(STATE["stop"])
        return "killed"
    STATE["consec_kills"] = 0
    if res == "done":
        marker.write_text("ok")
        STATE["done"] += 1
        STATE["durations"][ds].append(dt)
        STATE["timing"].append((ds, subj, u, dt, peak))
    elif res == "control":
        STATE["ctrl_fail"] += 1
        (RC / "done").joinpath(f"{ds}_i{imap[ds][subj]:02d}_u{u:02d}.controlfail").write_text("control failed")
    else:
        STATE["failed"] += 1
    return res


def group(ds, u=None):
    """Group arrays for universe u (fresh light process) once all its subject jobs are done."""
    if u is not None and len(list((RC / "done").glob(f"{ds}_i*_u{u:02d}.done"))) < TOTAL[ds] // 27:
        return
    args = [ds] + ([str(u)] if u is not None else [])
    res, *_ = run(f"group {ds}" + (f" u{u:02d}" if u else " all"), [sys.executable, str(HERE.parent / "rc_group.py"), *args],
                  f"group_{ds}" + (f"_u{u:02d}" if u else "_all") + ".log")
    if res == "control":
        STATE["group_ctrl_fail"] = STATE.get("group_ctrl_fail", 0) + 1


def run_queue(ds, queue, imap):
    retry = []
    last_u = {}
    for k, (subj, u) in enumerate(queue):
        last_u[u] = k
    for k, (subj, u) in enumerate(queue):
        if STATE["stop"]:
            return
        if job(ds, subj, u, imap) == "killed":
            retry.append((subj, u))
        if last_u[u] == k:
            group(ds, u)
    for subj, u in retry:
        if STATE["stop"]:
            return
        log(f"{ds} i{imap[ds][subj]:02d} u{u:02d}: retry (once) after an earlier kill")
        if job(ds, subj, u, imap) == "killed":
            log(f"{ds} i{imap[ds][subj]:02d} u{u:02d}: killed again; skipped")
        else:
            group(ds, u)


def projection(imap):
    rows = [t for t in STATE["timing"]]
    if not rows:
        return
    by = {}
    for ds, subj, u, dt, peak in rows:
        by.setdefault(ds, []).append((u, dt, peak))
    lines = []
    for ds, v in by.items():
        lines.append(f"{ds}: " + "; ".join(f"u{u:02d} {dt:.0f} s, peak {pk:.2f} GB" for u, dt, pk in v))
    st = [dt for _, dt, _ in by.get("stepup", [])]
    jc = [dt for _, dt, _ in by.get("jacobsen", [])]
    a = 405 * (sum(st) / len(st)) / 3600 if st else float("nan")
    b = 378 * (sum(jc) / len(jc)) / 3600 if jc else float("nan")
    STATE["total_h"] = a + b if st and jc else 0
    lines.append(f"projection (a) 405 treadmill jobs {a:.1f} h; (b) 378 overground jobs {b:.1f} h; total {a + b:.1f} h "
                 f"(+ about 20 s queue overhead per job)")
    lines.append("order: (a) fully, then (b) in subject order" + (" -- total > 12 h, (b) may not finish overnight" if a + b > 12 else ""))
    STATE["projection"] = "\n".join(lines)
    (RC / "STEP1_timing.txt").write_text(STATE["projection"] + "\n", encoding="utf-8")
    write_status()


def stage(name, script, *args):
    STATE["stage"] = name
    res, *_ = run(name, [sys.executable, str(HERE.parent / script), *args], f"{name}.log")
    return res


if __name__ == "__main__":
    awake(True)
    try:
        (RC / "done").mkdir(exist_ok=True)
        st, jc = index_maps()
        imap = {ds: json.loads((RC / ds / "index_map.json").read_text(encoding="utf-8")) for ds in ("stepup", "jacobsen")}
        U = list(range(1, 28))
        TOTAL.update(stepup=len(st) * 27, jacobsen=len(jc) * 27)
        log(f"driver start: {TOTAL['stepup']} treadmill + {TOTAL['jacobsen']} overground jobs; rule {START_GB} / {FLOOR_GB} GB")
        # STEP 1: timed tests (treadmill S7 u11 and u14 = 1 Hz / SD 3 / balanced; one overground job for its timing)
        STATE["stage"] = "STEP 1 timed test"
        step1 = [("stepup", "S7", 11), ("stepup", "S7", 14), ("jacobsen", jc[0], 11)]
        for ds, subj, u in step1:
            r = job(ds, subj, u, imap)
            if r == "control":
                STATE["stop"] = f"STEP 1 control failed ({ds} u{u:02d}); stopped as instructed"
                log(STATE["stop"])
                sys.exit(2)
        projection(imap)
        # STEP 2: treadmill, subject order; STEP 3: overground primary, subject order
        # STEP 2: treadmill universe by universe (group arrays written as each universe completes)
        STATE["stage"] = "STEP 2 treadmill jobs (universe order)"
        run_queue("stepup", [(s, u) for u in U for s in st], imap)
        if not STATE["stop"]:
            # STEP 3: overground; projected total > 12 h -> subject order (as instructed), else universe order
            subj_order = STATE.get("total_h", 0) > 12
            STATE["stage"] = "STEP 3 overground jobs (" + ("subject order" if subj_order else "universe order") + ")"
            q = [(s, u) for s in jc for u in U] if subj_order else [(s, u) for u in U for s in jc]
            run_queue("jacobsen", q, imap)
        # summaries, explorer (group arrays already written per universe; a final pass catches any left)
        if not STATE["stop"]:
            for ds in ("stepup", "jacobsen"):
                group(ds)
            stage("summary", "rc_summary.py")
            ok = json.loads((RC / "controls.json").read_text(encoding="utf-8")) if (RC / "controls.json").exists() else {}
            if ok.get("all_passed"):
                if stage("explorer_v2", "build_explorer.py") == "done":
                    stage("explorer_v2_checks", "check.py")
            else:
                log("STEP 5 skipped: not every control passed (see recompute/REPORT.md)")
        STATE["stage"] = "finished" if not STATE["stop"] else "stopped"
        log("driver end")
    finally:
        awake(False)
        write_status()
