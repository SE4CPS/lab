# Lecture-video pipeline (slides + AI narration -> YouTube)

Turns a set of course-styled slides into a narrated MP4 and uploads it
to the Dr. Berhe YouTube channel (youtube.com/@berhesn). First used for
the DATA-013 course-project pilot (https://youtu.be/ANyYGAdIGro).

## Steps

1. `make_slides.py` - writes standalone 1280x720 HTML slides to
   `slides/`. Edit the `slides = [...]` list for new content. Style:
   dark background `#191919`, UOP orange `#FF671D` accent, course
   footer; content slides are two-column: **task/bullets left, answer
   SQL (or code) right** in a dark `#0a0a0a` code panel.
2. Screenshot each slide with headless Edge (fresh `--user-data-dir`
   per shot; PNGs can arrive 10-20 s late):
   `msedge --headless=new --window-size=1280,720 --hide-scrollbars
   --virtual-time-budget=4000 --user-data-dir=<fresh>
   --screenshot=slides/slideN.png slides/slideN.html`
3. `build_video.py` - edit the `NARR = [...]` list (one spoken
   paragraph per slide, lecturer phrasing, not bullet read-outs), then
   run it: edge-tts (`en-US-AndrewNeural`, rate -4%) narrates each
   slide, ffmpeg (bundled via `imageio-ffmpeg`) stitches image+audio
   segments into one MP4. Target ~15-20 s per slide, ~2 min per video.
4. `upload_video.py video.mp4 "Title" [playlistId]` - uploads
   **unlisted** for instructor review (make public only after
   approval). DATA-013 playlist id: `PLiIO-fbhaEQqO4Q6AXxN6JJHud3upS5sg`.

## Dependencies

`pip install edge-tts imageio-ffmpeg` (no admin needed). Note:
edge-tts sends the narration text to Microsoft's online TTS service -
course content only, never personal/private text.

## Credentials

YouTube OAuth lives in `C:/Users/sberhe/.youtube.env` (local only,
never committed). Access token expires hourly; the .env's comments
include the refresh curl.

## Variant: PyPI package videos (`pypi/`)

`pypi/` is the same pipeline, generalised: content is data, each slide
animates, and timing is exact. Built for the four PyPI package videos
(playlist "Python Packages", Dec 2026).

- `content.py` — all slides and narration as data, one dict per package.
  Every command/output string was captured from a real run of the
  published package in a throwaway venv.
- `render.py` — writes each slide as several HTML **reveal frames**
  (frame *f* shows everything with a reveal index <= *f*; the rest is
  `visibility:hidden`, so the layout never shifts). Also sizes each code
  panel to its own longest line, since hand-picked font sizes overflowed.
- `shoot.py` — screenshots every frame with headless Edge, 5 at a time.
- `build_video.py` — edge-tts narration per slide, then reveal frames cut
  against that narration (steps land across the first ~62%, the finished
  slide holds the rest).
- `verify_sync.py` — grabs the real picture at the middle of every frame's
  window and SSIM-compares it to the PNG that should be there. A correct
  frame scores >0.98; a drifted one scores ~0.6.
- `thumbs.py`, `yt.py`, `upload_all.py` — thumbnail per video, then
  playlist + unlisted upload + thumbnail set, resumable via `uploaded.json`.

### ffmpeg gotchas found the hard way (all three cost a rebuild)

1. **ffmpeg 9 removed `-vsync`** (`Unrecognized option 'vsync'`). Use
   `-fps_mode`, and note `-r` and a non-CFR `-fps_mode` are contradictory
   in ffmpeg 9: pass one or the other, not both.
2. **The concat demuxer's `duration` directive is not exact.** With
   non-integer values it quantises and loses time: 27 frames summing to
   120.369s produced a 117.97s video, drifting the picture ~2.4s behind
   the narration. Encode one short clip per frame with an exact
   `-loop 1 -i png -t <dur>` and concat those with `-c copy` instead.
3. **Do not repeat the last image in a concat list** when every entry
   already has its own `duration`: the repeat applies the previous
   duration a second time (measured: a 3x2.0s list came out at 7.97s with
   the repeat, 5.97s without). Repeating it once *per slide* adds a stale
   frame between every slide, which is how bug 2 first showed up.

Audio: concatenating the per-slide AAC files with `-c copy` produces
non-monotonic DTS at every join. Re-encode the concat.

### Privacy note

`releasetrain-inventory` scans the real machine, and its plain output
includes endpoint-security and vendor-agent versions, plus the hostname in
SBOM mode. The demo is therefore filtered (`--filter python`) and labelled
(`--machine demo-host`). Check what a tool actually prints before putting
its real output in a public video.
