"""Check that the picture in each finished MP4 is the frame that belongs
there, not one drifted off its narration.

Rebuilds the intended timeline from the same padded-audio durations and
frame_times() the build used, then for every reveal frame grabs the real
picture at the middle of that frame's window and compares it to the PNG
that should be on screen. SSIM is reported by ffmpeg; 1.000 is identical.
"""
import os, subprocess, sys
import imageio_ffmpeg
from content import PKGS
from build_video import FRAMES, WORK, OUT, dur, frame_times

FF = imageio_ffmpeg.get_ffmpeg_exe()
TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify")
os.makedirs(TMP, exist_ok=True)


def ssim(a, b):
    r = subprocess.run([FF, "-i", a, "-i", b, "-lavfi", "ssim", "-f",
                        "null", "-"], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "All:" in line:
            return float(line.split("All:")[1].split()[0])
    return -1.0


def check(pkg):
    key = pkg["key"]
    mp4 = os.path.join(OUT, f"{key}.mp4")
    fd = os.path.join(FRAMES, key)
    wd = os.path.join(WORK, key)
    t, worst, bad = 0.0, 1.0, []
    for i, _ in enumerate(pkg["slides"], 1):
        d = dur(os.path.join(wd, f"a{i:02d}.m4a"))
        pngs = sorted(f for f in os.listdir(fd)
                      if f.startswith(f"s{i:02d}_") and f.endswith(".png"))
        for png, ft in zip(pngs, frame_times(len(pngs), d)):
            probe = t + ft / 2.0           # middle of this frame's window
            shot = os.path.join(TMP, "probe.png")
            subprocess.run([FF, "-y", "-i", mp4, "-ss", f"{probe:.3f}",
                            "-frames:v", "1", shot], capture_output=True)
            s = ssim(shot, os.path.join(fd, png))
            worst = min(worst, s)
            if s < 0.98:
                bad.append(f"    t={probe:6.2f}s expected {png} ssim={s:.3f}")
            t += ft
    print(f"{key:28s} probes ok, worst ssim {worst:.4f}"
          if not bad else f"{key:28s} MISMATCH")
    for b in bad:
        print(b)
    return not bad


if __name__ == "__main__":
    ok = all([check(p) for p in PKGS])
    sys.exit(0 if ok else 1)
