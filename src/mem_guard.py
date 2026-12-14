"""Memory guard for the bài 15 jobs: stops them before the machine runs out of memory (it froze on 13/12/2026).
Reads /proc every 3 s in one small process. Touches ONLY jobs whose working directory is ~/paper15 and whose script is listed
below; never any other program.
  level 1: available RAM < 5 GB, or swap used > 2.5 GB with available < 8 GB, or memory stall > 20% for 30 s -> stop the CT preparation job
  level 2: available RAM < 2.5 GB, or swap used > 3.2 GB with available < 5 GB (two readings in a row), or memory stall > 40% for 30 s with available < 6 GB
           -> stop the queue and its training/detection job
Memory stall = "full avg10" of /proc/pressure/memory, the direct sign of a machine about to freeze. Swap alone is not a danger sign:
on 13/12 18:56 the old rule (swap > 3.2 GB) stopped a healthy run with 11.8 GB available.
After level 2 the queue is restarted (it resumes from last.pt) once > 12 GB has been available for 5 min; at most 2 restarts, then it stays off.
usage: python3 src/mem_guard.py [--dry]   (--dry: print readings and matching jobs, then exit)"""
import os, sys, time, signal, subprocess
H = os.path.expanduser("~/paper15"); LOG = f"{H}/logs/mem_guard.log"
PREP = ("src/prep_hu.py", "src/run_npy_lowmem.sh", "src/check_data.py")
GPU = ("src/queue1.sh", "src/queue2.sh", "src/train_yolo.py", "src/detect.py", "src/train_retina.py")


def jobs(names):
    out = []
    for p in os.listdir("/proc"):
        if not p.isdigit() or int(p) == os.getpid(): continue
        try:
            if os.readlink(f"/proc/{p}/cwd") not in (H, f"{H}/weights"): continue
            a = open(f"/proc/{p}/cmdline").read().split("\0")
            if len(a) > 1 and a[1] in names: out.append((int(p), a[1]))
        except OSError: pass
    return sorted(out, key=lambda x: not x[1].endswith(".sh"))  # queue shell first, so it starts nothing new


def mem():
    m = {l.split(":")[0]: int(l.split()[1]) / 2**20 for l in open("/proc/meminfo")}
    return round(m["MemAvailable"], 1), round(m["SwapTotal"] - m["SwapFree"], 1)


def stall():
    return float(open("/proc/pressure/memory").read().split("full avg10=")[1].split()[0])


def say(t):
    with open(LOG, "a") as f: f.write(f"{time.strftime('%F %T')} {t}\n")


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


def main():
    say(f"guard started, available/swap GB = {mem()}"); bad = restarts = n = hot = warm = 0; ok_since = None; halted = False
    while True:
        a, s = mem(); p = stall(); st = f"(available {a}, swap {s} GB, stall {p}%)"
        warm = warm + 1 if p > 20 else 0  # a few seconds of stall at job start is normal
        if a < 5 or (s > 2.5 and a < 8) or warm >= 10: stop(PREP, f"level 1 {st}")
        bad = bad + 1 if (a < 2.5 or (s > 3.2 and a < 5)) else 0
        hot = hot + 1 if (p > 40 and a < 6) else 0  # 14/12: a disk-wide search gave 86% with 13 GB available, no danger
        if (bad >= 2 or hot >= 10) and stop(GPU, f"level 2 {st}"): halted = True; ok_since = None; bad = hot = 0
        if halted and restarts < 2:
            ok_since = (ok_since or time.time()) if a > 12 else None
            if ok_since and time.time() - ok_since > 300 and not jobs(GPU):
                subprocess.Popen(["sh", "src/queue2.sh"], cwd=H, stdin=subprocess.DEVNULL, stdout=open(f"{H}/logs/queue2.out", "a"),
                                 stderr=subprocess.STDOUT, start_new_session=True)
                restarts += 1; halted = False; say(f"queue restarted ({restarts}/2)")
        n += 1
        if n % 200 == 0: say(f"ok: available {a} GB, swap {s} GB, stall {p}%")
        time.sleep(3)


if __name__ == "__main__":
    if "--dry" in sys.argv: print("available/swap GB", mem(), "\nprep", jobs(PREP), "\ngpu", jobs(GPU))
    else: main()
