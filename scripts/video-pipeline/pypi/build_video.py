"""Narrate each slide with edge-tts, then cut the slide's reveal frames
against that narration and stitch everything into one MP4.

Timing rule: a slide's reveal steps land across the first ~62% of its
narration, then the finished slide holds for the rest, so the complete
code panel is on screen while it is being talked about.

Usage:  python build_video.py [package-key ...]
"""
import asyncio, os, subprocess, sys
import edge_tts, imageio_ffmpeg
from content import PKGS

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
AUDIO = os.path.join(HERE, "audio")
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "out")
FF = imageio_ffmpeg.get_ffmpeg_exe()
VOICE = "en-US-AndrewNeural"
RATE = "+0%"
TAIL = 0.8          # silence after each slide's narration
STEP_MAX = 4.0      # longest a single reveal step may hold
HOLD_MIN = 2.2      # shortest the finished slide may hold

for d in (AUDIO, WORK, OUT):
    os.makedirs(d, exist_ok=True)


def run(cmd):
    """Run ffmpeg and fail loudly: a swallowed error here produces no
    output file and a confusing traceback much later."""
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        tail = "\n".join(r.stderr.strip().splitlines()[-6:])
        raise SystemExit(f"ffmpeg failed ({r.returncode}):\n{tail}")
    return r


def dur(path):
    r = subprocess.run([FF, "-i", path, "-f", "null", "-"],
                       capture_output=True, text=True)
    last = 0.0
    for line in r.stderr.splitlines():
        if "time=" in line:
            t = line.split("time=")[1].split(" ")[0]
            h, m, s = t.split(":")
            last = int(h) * 3600 + int(m) * 60 + float(s)
    return last


async def narrate(pkg):
    d = os.path.join(AUDIO, pkg["key"])
    os.makedirs(d, exist_ok=True)
    for i, text in enumerate(pkg["narr"], 1):
        out = os.path.join(d, f"n{i:02d}.mp3")
        if os.path.exists(out) and os.path.getsize(out) > 2000:
            continue
        # The TTS service drops connections under rapid sequential use
        # (close code 1006), so retry with backoff rather than failing
        # the whole build on one transient refusal.
        for attempt in range(6):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(out)
                break
            except Exception as e:
                if attempt == 5:
                    raise
                wait = 3 * (attempt + 1)
                print(f"    tts {i} retry {attempt + 1} in {wait}s ({type(e).__name__})")
                await asyncio.sleep(wait)
        await asyncio.sleep(1.5)
    return d


def frame_times(n_frames, slide_dur):
    """Seconds each reveal frame is held, summing to slide_dur."""
    if n_frames == 1:
        return [slide_dur]
    step = min(STEP_MAX, slide_dur * 0.62 / (n_frames - 1))
    hold = slide_dur - step * (n_frames - 1)
    if hold < HOLD_MIN:                      # squeeze the steps instead
        step = max(0.6, (slide_dur - HOLD_MIN) / (n_frames - 1))
        hold = slide_dur - step * (n_frames - 1)
    return [step] * (n_frames - 1) + [hold]


def build(pkg):
    key = pkg["key"]
    ad = asyncio.run(narrate(pkg))
    fd = os.path.join(FRAMES, key)
    wd = os.path.join(WORK, key)
    os.makedirs(wd, exist_ok=True)

    vlist, alist, total = [], [], 0.0
    for i, _ in enumerate(pkg["slides"], 1):
        mp3 = os.path.join(ad, f"n{i:02d}.mp3")
        pad = os.path.join(wd, f"a{i:02d}.m4a")
        run([FF, "-y", "-i", mp3, "-af", f"apad=pad_dur={TAIL}",
             "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", pad])
        d = dur(pad)
        total += d

        pngs = sorted(f for f in os.listdir(fd)
                      if f.startswith(f"s{i:02d}_") and f.endswith(".png"))
        if not pngs:
            raise SystemExit(f"no PNGs for {key} slide {i}")
        times = frame_times(len(pngs), d)
        # One short clip per reveal frame, with an exact -t. The concat
        # demuxer's own `duration` directive is not exact for non-integer
        # values: it quantises each one and lost 2.4s over 27 frames here,
        # which drifts the picture behind the narration.
        for j, (png, t) in enumerate(zip(pngs, times), 1):
            seg = os.path.join(wd, f"v{i:02d}_{j}.mp4")
            run([FF, "-y", "-loop", "1", "-i", os.path.join(fd, png),
                 "-t", f"{t:.3f}", "-vf", "format=yuv420p,scale=1280:720",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                 "-tune", "stillimage", "-r", "30", seg])
            vlist.append(f"file '{seg.replace(chr(92), '/')}'")
        alist.append(f"file '{pad.replace(chr(92), '/')}'")
        print(f"  slide {i}: {d:5.1f}s  {len(pngs)} frames "
              f"({'/'.join(f'{t:.1f}' for t in times)})")

    vtxt = os.path.join(wd, "v.txt")
    atxt = os.path.join(wd, "a.txt")
    open(vtxt, "w", encoding="utf-8").write("\n".join(vlist))
    open(atxt, "w", encoding="utf-8").write("\n".join(alist))

    vmp4 = os.path.join(wd, "video.mp4")
    am4a = os.path.join(wd, "audio.m4a")
    # The per-frame clips already share codec and parameters, so the
    # concat is a stream copy and keeps each clip's exact length.
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", vtxt,
         "-c", "copy", vmp4])
    # Re-encode rather than copy: concatenating the per-slide AAC files
    # with -c copy produces non-monotonic DTS at every join.
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", atxt,
         "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", am4a])

    final = os.path.join(OUT, f"{key}.mp4")
    run([FF, "-y", "-i", vmp4, "-i", am4a, "-c:v", "copy",
         "-c:a", "aac", "-b:a", "160k", "-shortest", final])
    got = dur(final)
    print(f"{key}: narration {total:.1f}s -> {final} "
          f"({got:.1f}s = {int(got // 60)}:{int(got % 60):02d}, "
          f"{os.path.getsize(final):,} bytes)")
    return final


if __name__ == "__main__":
    want = sys.argv[1:]
    for pkg in PKGS:
        if want and pkg["key"] not in want:
            continue
        print("==", pkg["key"])
        build(pkg)
