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
