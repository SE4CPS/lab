"""Render 1280x720 slide frames for the PyPI package videos.

Each slide is written out as several HTML frames (a reveal animation):
frame f shows every element whose reveal index is <= f, and hides the
rest with visibility:hidden so the layout never shifts between frames.

Style: releasetrain product look - dark #191919, UOP/releasetrain orange
#FF671D accent, dark #0a0a0a code panel, package footer (not a course
footer).
"""
import os, html, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "frames")

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
body { width:1280px; height:720px; background:#191919; color:#eee;
       font-family:'Segoe UI', Arial, sans-serif; overflow:hidden; }
.wrap { width:100%; height:100%; padding:52px 64px 78px;
        display:flex; flex-direction:column; }
h1 { font-size:56px; color:#fff; line-height:1.12; }
h2 { font-size:43px; color:#fff; margin-bottom:22px; line-height:1.2; }
.accent { color:#FF671D; }
.sub { font-size:26px; color:#aaa; }
.cols { display:flex; gap:34px; flex:1; align-items:center; min-height:0; }
.col { flex:1 1 0; min-width:0; }
.col.wide { flex:1.45 1 0; }
ul { list-style:none; }
li { font-size:28px; line-height:1.62; padding-left:28px; position:relative;
     margin-bottom:12px; color:#ddd; }
li:before { content:""; position:absolute; left:3px; top:0.62em;
            width:10px; height:10px; background:#FF671D; border-radius:3px; }
.code { background:#0a0a0a; border:1px solid #333; border-radius:10px;
        padding:18px 20px; font-family:Consolas, monospace; font-size:20px;
        line-height:1.5; white-space:pre; color:#d4d4d4; overflow:hidden; }
.code.sm { font-size:17px; line-height:1.45; }
.code .k { color:#569cd6; font-weight:bold; }
.code .s { color:#ce9178; }
.code .n { color:#b5cea8; }
.code .c { color:#6a9955; font-style:italic; }
.code .p { color:#808080; }
.code .o { color:#9cdcfe; }
.code .hl { color:#FF671D; font-weight:bold; }
.pill { display:inline-block; background:#2a2a2a; border:2px solid #FF671D;
        border-radius:10px; padding:7px 16px; font-size:24px;
        margin:6px 10px 6px 0; }
.foot { position:absolute; bottom:22px; left:64px; font-size:18px;
        color:#777; }
.tag { position:absolute; top:24px; right:64px; font-size:20px;
       color:#FF671D; font-weight:bold; }
.lbl { font-size:20px; color:#888; text-transform:uppercase;
       letter-spacing:1px; margin-bottom:9px; }
.rv { visibility:hidden; }
.big { font-size:36px; color:#fff; line-height:1.5; }
.ctr { text-align:center; margin:auto; }
"""


def _reveal_css(frame):
    """Make every reveal index <= frame visible."""
    sel = ",".join(f".rv{i}" for i in range(1, frame + 1))
    return f"{sel} {{ visibility:visible; }}" if sel else ""


def page(body, tag, foot, frame):
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
            + CSS + _reveal_css(frame) +
            f"</style></head><body><div class='wrap'>{body}</div>"
            f"<div class='tag'>{tag}</div>"
            f"<div class='foot'>{foot}</div></body></html>")


def _fit(lines, usable_px, ladder=(24, 23, 22, 21, 20, 19, 18, 17, 16, 15)):
    """Largest font size at which the longest line still fits the column.

    Consolas is ~0.60em wide per character; the same factor the repo's
    audit_svg_text.py uses for monospace.
    """
    longest = max((len(html.unescape(re.sub(r"<[^>]+>", "", ln)))
                   for ln in lines), default=0)
    for fs in ladder:
        if longest * fs * 0.60 <= usable_px:
            return fs
    return ladder[-1]


def _code_block(lines, usable_px, extra=""):
    """lines: list of raw HTML strings, already colour-marked."""
    fs = _fit(lines, usable_px)
    return (f"<div class='code {extra}' style='font-size:{fs}px;"
            f"line-height:1.5;'>" + "\n".join(lines) + "</div>")


def slide_html(sl, tag, foot, frame):
    """Render one slide at one reveal frame."""
    kind = sl.get("kind", "two")

    if kind == "title":
        pills = "".join(f"<span class='pill rv2'>{p}</span>"
                        for p in sl.get("pills", []))
        return page(
            f"<div class='ctr'>"
            f"<div class='sub rv1'>{sl['eyebrow']}</div>"
            f"<h1 class='rv1' style='margin:14px 0 8px;'>{sl['title']}</h1>"
            f"<div style='margin-top:22px;'>{pills}</div>"
            f"<div class='sub rv3' style='margin-top:26px;'>{sl['sub']}</div>"
            f"</div>", tag, foot, frame)

    if kind == "close":
        rows = "".join(
            f"<div class='big rv{i + 2}'>{r}</div>"
            for i, r in enumerate(sl["rows"]))
        return page(
            f"<div class='ctr'>"
            f"<h1 class='rv1' style='font-size:46px; margin-bottom:26px;'>"
            f"{sl['title']}</h1>{rows}</div>", tag, foot, frame)

    # two-column: bullets left, code/output right
    lis = "".join(f"<li class='rv{b[1]}'>{b[0]}</li>" for b in sl["left"])
    wide = sl.get("wide")
    # inner width 1152, gap 34; right column takes its flex share, less padding
    share = 1.45 / 2.45 if wide else 0.5
    usable = (1152 - 34) * share - 44
    right = ""
    for blk in sl["right"]:
        right += (f"<div class='lbl rv{blk['rv']}'>{blk['label']}</div>"
                  + "<div class='rv%d'>" % blk["rv"]
                  + _code_block(blk["lines"], usable, blk.get("cls", ""))
                  + "</div>")
        right += "<div style='height:14px;'></div>"
    wcls = " wide" if wide else ""
    return page(
        f"<h2 class='rv1'>{sl['title']}</h2><div class='cols'>"
        f"<div class='col'><ul>{lis}</ul></div>"
        f"<div class='col{wcls}'>{right}</div></div>", tag, foot, frame)


def max_frame(sl):
    """Highest reveal index used by this slide."""
    if sl.get("kind") == "title":
        return 3
    if sl.get("kind") == "close":
        return 1 + len(sl["rows"])
    idx = [1] + [b[1] for b in sl["left"]] + [b["rv"] for b in sl["right"]]
    return max(idx)


def write_package(pkg):
    """Write every frame of every slide for one package. Returns
    [(slide_no, n_frames), ...]."""
    d = os.path.join(OUT, pkg["key"])
    os.makedirs(d, exist_ok=True)
    tag = f"{pkg['name']} {pkg['version']}"
    foot = pkg["foot"]
    plan = []
    for i, sl in enumerate(pkg["slides"], 1):
        n = max_frame(sl)
        for f in range(1, n + 1):
            p = os.path.join(d, f"s{i:02d}_f{f}.html")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(slide_html(sl, tag, foot, f))
        plan.append((i, n))
    return plan


if __name__ == "__main__":
    from content import PKGS
    total = 0
    for pkg in PKGS:
        plan = write_package(pkg)
        n = sum(f for _, f in plan)
        total += n
        print(f"{pkg['key']:28s} {len(plan)} slides, {n} frames")
    print("total frames:", total)
