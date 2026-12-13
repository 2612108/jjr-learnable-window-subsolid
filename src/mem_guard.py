"""Memory guard for the bài 15 jobs: stops them before the machine runs out of memory (it froze on 13/12/2026).
Reads /proc every 3 s in one small process (starts no other program except the queue). Touches ONLY jobs whose working directory
is ~/paper15 and whose command is one of the scripts below; never any other program.
  level 1: available RAM < 5 GB or swap used > 2.5 GB -> stop the CT preparation job
  level 2: available RAM < 2.5 GB or swap used > 3.2 GB (twice in a row) -> stop the queue and its training/detection job
After level 2 the queue is restarted (it resumes from last.pt) once > 12 GB has been available for 5 min; at most 2 restarts, then it stays off.
usage: python3 src/mem_guard.py [--dry]   (--dry: print what would be stopped, then exit)"""
import os, sys, time, signal, subprocess
H = os.path.expanduser("~/paper15"); LOG = f"{H}/logs/mem_guard.log"
PREP = ("src/prep_hu.py", "src/run_npy_lowmem.sh", "src/check_data.py"); GPU = ("src/queue1.sh", "src/train_yolo.py", "src/detect.py", "src/train_retina.py")


def jobs(names):
    out = []
    for p in os.listdir("/proc"):
        if not p.isdigit() or int(p) == os.getpid(): continue
        try:
            if os.readlink(f"/proc/{p}/cwd") not in (H, f"{H}/weights"): continue
            a = open(f"/proc/{p}/cmdline").read().split("\0")[:2]
            if len(a) == 2 and a[1] in names: out.append((int(p), a[1]))
        except OSError: pass
    return sorted(out, key=lambda x: not x[1].endswith(".sh"))  # queue shell first, so it starts nothing new


def mem():
    m = {l.split(":")[0]: int(l.split()[1]) / 2**20 for l in open("/proc/meminfo")}
    return m["MemAvailable"], m["SwapTotal"] - m["SwapFree"]


def say(t): open(LOG, "a").write(f"{time.strftime('%F %T')} {t}\n")


def stop(names, why):
    js = jobs(names)
    if not js: return False
    say(f"STOP {why}: {js}")
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for p, _ in js:
            try: os.kill(p, sig)
            except ProcessLookupError: pass
        time.sleep(4); js = jobs(names)
        if not js: break
    return True


if "--dry" in sys.argv: print("mem", mem(), "\nprep", jobs(PREP), "\ngpu", jobs(GPU)); sys.exit()
say(f"guard started, available/swap GB = {mem()}"); bad = 0; restarts = 0; ok_since = None; halted = False; n = 0
while True:
    a, s = mem()
    if a < 5 or s > 2.5: stop(PREP, f"level 1 (available {a:.1f}, swap {s:.1f} GB)")
    bad = bad + 1 if (a < 2.5 or s > 3.2) else 0
    if bad >= 2 and stop(GPU, f"level 2 (available {a:.1f}, swap {s:.1f} GB)"): halted = True; ok_since = None; bad = 0
    if halted and restarts < 2:
        ok_since = (ok_since or time.time()) if a > 12 else None
        if ok_since and time.time() - ok_since > 300 and not jobs(GPU):
            subprocess.Popen(["sh", "src/queue1.sh"], cwd=H, stdin=subprocess.DEVNULL, stdout=open(f"{H}/logs/queue1.out", "a"), stderr=subprocess.STDOUT, start_new_session=True)
            restarts += 1; halted = False; say(f"queue restarted ({restarts}/2)")
    n += 1
    if n % 200 == 0: say(f"ok available {a:.1f} GB, swap {s:.1f} GB")
    time.sleep(3)
