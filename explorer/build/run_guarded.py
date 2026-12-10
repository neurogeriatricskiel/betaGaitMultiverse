"""Run one script in a fresh process under the light-job memory rule (start >= 1.5 GB free, kill < 1.0 GB, whole tree)."""
import os, subprocess, sys, time
from datetime import datetime
from pathlib import Path
import psutil
START, FLOOR = 1.5, 1.0
WAIT_GB = float(os.environ.get("WAIT_GB", START))   # may wait for more than the start rule, never less
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paths import WORK  # noqa: E402

LOGD = Path(os.environ.get("LOGDIR", WORK / "logs"))
LOGD.mkdir(parents=True, exist_ok=True)
free = lambda: psutil.virtual_memory().available / 1e9
def tree(p):
    s = 0
    try: kids = p.children(recursive=True)
    except psutil.Error: kids = []
    for q in [p, *kids]:
        try: s += q.memory_info().rss
        except psutil.Error: pass
    return s / 1e9
def log(m):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {m}"
    with open(LOGD / "STATUS.txt", "a", encoding="utf-8") as f: f.write(line + "\n")
    print(line, flush=True)
script = sys.argv[1]
w = False
while free() < max(START, WAIT_GB):
    if not w: log(f"{script}: waiting for {START} GB free (now {free():.2f})"); w = True
    time.sleep(15)
log(f"{script}: start, free {free():.2f} GB")
t0 = time.time()
with open(LOGD / f"{Path(script).stem}.log", "w", encoding="utf-8") as lf:
    p = subprocess.Popen([sys.executable, str(HERE / script)], stdout=lf, stderr=subprocess.STDOUT,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
    pr = psutil.Process(p.pid); peak, low = 0.0, free()
    while p.poll() is None:
        peak = max(peak, tree(pr)); low = min(low, free())
        if low < FLOOR:
            for q in pr.children(recursive=True):
                try: q.kill()
                except psutil.Error: pass
            p.kill(); p.wait()
            log(f"{script}: KILLED after {time.time()-t0:.0f} s (free < {FLOOR} GB), peak {peak:.2f} GB"); sys.exit(9)
        time.sleep(0.3)
log(f"{script}: exit {p.returncode} in {time.time()-t0:.0f} s, peak RSS {peak:.2f} GB, lowest free {low:.2f} GB")
sys.exit(p.returncode)
