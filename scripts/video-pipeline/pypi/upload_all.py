"""Create the Python Packages playlist, upload each video unlisted,
add it to the playlist and set its custom thumbnail.

Unlisted on purpose: making a video public is a separate human step
after review. Run with --dry-run to print the plan without calling the
API.
"""
import os, re, html, sys, json
import yt
from content import PKGS
from build_video import WORK, OUT, dur

HERE = os.path.dirname(os.path.abspath(__file__))
THUMBS = os.path.join(HERE, "thumbs")
STATE = os.path.join(HERE, "uploaded.json")

PLAYLIST_TITLE = "Python Packages"
PLAYLIST_DESC = (
    "Short walkthroughs of the Python packages published by SE4CPS and "
    "the releasetrain project. Each video shows a real run: the actual "
    "commands, the actual output, and a link to the package on PyPI.")

TITLES = {
    "releasetrain-inventory":
        "releasetrain-inventory: every installed app, and an SBOM, in one command",
    "releasetrain-sentiment":
        "releasetrain-sentiment: maintainer vs. community sentiment, scored",
    "releasetrain-triage-bench":
        "releasetrain-triage-bench: guardrail compliance for agentic update triage",
    "shell-ask":
        "shell-ask: plain English in, Linux command out, from a local model",
}

BLURB = {
    "releasetrain-inventory":
        "Scans the machine for installed software (not library packages) and "
        "prints name and version as a table, JSON, or a CycloneDX / SPDX "
        "software bill of materials. Standard library only: no dependencies, "
        "no API key, no configuration. Windows, macOS and Linux.",
    "releasetrain-sentiment":
        "Scores every comment in a software-update discussion separately and "
        "keeps the maintainer's replies apart from the community's, so "
        "sentiment divergence shows up instead of averaging away. Ships as a "
        "library and a command-line tool over the same functions.",
    "releasetrain-triage-bench":
        "A reproducible benchmark for agentic software-update triage. It does "
        "not grade the ranking against one hardcoded answer key, which would "
        "punish an agent for using judgment. It checks the pairwise guardrail "
        "constraints the pipeline was built with, and reports a violation "
        "rate per mode and per guardrail.",
    "shell-ask":
        "Turns a plain-English request into a shell command, shows it to you "
        "with an explanation, runs it only if you confirm, then interprets "
        "the output. Uses a local model through Ollama by default, so no API "
        "key is needed and nothing leaves the machine. Groq, OpenAI and "
        "Anthropic are one flag away.",
}

LINKS = {
    "releasetrain-inventory": [
        ("PyPI", "https://pypi.org/project/releasetrain-inventory/"),
        ("Source", "https://github.com/SE4CPS/releasetrain-inventory")],
    "releasetrain-sentiment": [
        ("PyPI", "https://pypi.org/project/releasetrain-sentiment/"),
        ("Source", "https://github.com/SE4CPS/releasetrain-sentiment")],
    "releasetrain-triage-bench": [
        ("PyPI", "https://pypi.org/project/releasetrain-triage-bench/"),
        ("Source", "https://github.com/SE4CPS/releasetrain-triage-bench")],
    "shell-ask": [
        ("PyPI", "https://pypi.org/project/shell-ask/"),
        ("Also published as", "https://pypi.org/project/se4cps-ask/"),
        ("Course", "https://se4cps.github.io/lab/comp-175/")],
}

TAGS = {
    "releasetrain-inventory": ["python", "sbom", "cyclonedx", "spdx",
                               "software inventory", "pypi", "releasetrain"],
    "releasetrain-sentiment": ["python", "sentiment analysis", "vader",
                               "reddit", "pypi", "releasetrain"],
    "releasetrain-triage-bench": ["python", "benchmark", "ai agents",
                                  "guardrails", "pypi", "releasetrain"],
    "shell-ask": ["python", "cli", "ollama", "llm", "linux", "pypi"],
}

CHAPTER = {
    "title": "Intro",
    "close": "Install it",
}


def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def chapters(pkg):
    """YouTube chapter list from the real per-slide narration lengths."""
    wd = os.path.join(WORK, pkg["key"])
    t, out = 0.0, []
    for i, sl in enumerate(pkg["slides"], 1):
        label = CHAPTER.get(sl.get("kind", "two")) or strip(sl["title"])
        out.append(f"{int(t // 60)}:{int(t % 60):02d} {label}")
        t += dur(os.path.join(wd, f"a{i:02d}.m4a"))
    return out


def description(pkg):
    key = pkg["key"]
    links = "\n".join(f"{n}: {u}" for n, u in LINKS[key])
    pipname = "shell-ask" if key == "shell-ask" else key
    return (f"{BLURB[key]}\n\n"
            f"Install:\n    pip install {pipname}\n\n"
            f"{links}\n\n"
            f"Chapters:\n" + "\n".join(chapters(pkg)) + "\n\n"
            f"Every command and every output in this video is from a real "
            f"run of the published package.\n\n"
            f"SE4CPS / releasetrain -- University of the Pacific")


def main():
    dry = "--dry-run" in sys.argv
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}

    pid = state.get("playlist")
    if not pid:
        for p, title, _ in yt.my_playlists():
            if title.strip().lower() == PLAYLIST_TITLE.lower():
                pid = p
                print(f"playlist exists: {PLAYLIST_TITLE} ({pid})")
                break
    if not pid:
        if dry:
            print(f"would create playlist: {PLAYLIST_TITLE}")
            pid = "<new>"
        else:
            pid = yt.create_playlist(PLAYLIST_TITLE, PLAYLIST_DESC)
            print(f"created playlist: {PLAYLIST_TITLE} ({pid})")
    state["playlist"] = pid

    for pkg in PKGS:
        key = pkg["key"]
        mp4 = os.path.join(OUT, f"{key}.mp4")
        png = os.path.join(THUMBS, f"{key}.png")
        desc = description(pkg)
        if dry:
            print("\n" + "=" * 70)
            print(TITLES[key], f"({len(TITLES[key])} chars)")
            print("-" * 70)
            print(desc)
            continue
        if key in state.get("videos", {}):
            print(f"already uploaded: {key} -> {state['videos'][key]}")
            continue
        vid = yt.upload(mp4, TITLES[key], desc, TAGS[key], privacy="unlisted")
        yt.add_to_playlist(pid, vid)
        yt.set_thumbnail(vid, png)
        state.setdefault("videos", {})[key] = vid
        json.dump(state, open(STATE, "w"), indent=1)
        print(f"{key}: https://youtu.be/{vid}  (unlisted, in playlist, "
              f"thumbnail set)")

    if not dry:
        json.dump(state, open(STATE, "w"), indent=1)
        print(f"\nplaylist: https://www.youtube.com/playlist?list={pid}")


if __name__ == "__main__":
    main()
