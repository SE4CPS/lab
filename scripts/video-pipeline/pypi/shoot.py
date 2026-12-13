"""Screenshot every slide frame with headless Edge, a few at a time.

Edge writes the PNG asynchronously, so each worker gets its own fresh
--user-data-dir and we wait for the file to appear and stop growing.
"""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
TMP = os.path.join(HERE, "edgetmp")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
WORKERS = 5


def shoot(job):
    i, src = job
    png = src[:-5] + ".png"
    if os.path.exists(png) and os.path.getsize(png) > 10000:
        return f"skip {os.path.basename(png)}"
    udd = os.path.join(TMP, f"u{i}_{int(time.time() * 1000) % 100000}")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu",
                    "--window-size=1280,720", "--hide-scrollbars",
                    "--virtual-time-budget=3000",
                    f"--user-data-dir={udd}",
                    f"--screenshot={png}", src],
                   capture_output=True, timeout=120)
    for _ in range(40):
        if os.path.exists(png) and os.path.getsize(png) > 5000:
            a = os.path.getsize(png)
            time.sleep(0.4)
            if os.path.getsize(png) == a:
                return f"ok   {os.path.basename(png)} {a}"
        time.sleep(0.5)
    return f"FAIL {os.path.basename(png)}"


def jobs(only=None):
    out = []
    for key in sorted(os.listdir(FRAMES)):
        if only and key != only:
            continue
        d = os.path.join(FRAMES, key)
        for f in sorted(os.listdir(d)):
            if f.endswith(".html"):
                out.append(os.path.join(d, f))
    return list(enumerate(out))


if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else None
    js = jobs(only)
    print(f"{len(js)} frames, {WORKERS} workers")
    bad = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for r in ex.map(shoot, js):
            if r.startswith("FAIL"):
                bad += 1
                print(r)
    print(f"done, {bad} failed")
