"""One 1280x720 thumbnail per package, in that video's own visual style.

Big enough to read at tile size: the package name is the whole left
column, with the one command underneath it and a short promise strip.
"""
import os
from content import PKGS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "thumbs")
os.makedirs(OUT, exist_ok=True)

HOOK = {
    "releasetrain-inventory": ("Every app<br>on the box.", "SBOM in one command"),
    "releasetrain-sentiment": ("Maintainer vs.<br>community.", "Sentiment divergence, scored"),
    "releasetrain-triage-bench": ("Grade the agent,<br>not the guess.", "Guardrail compliance, measured"),
    "shell-ask": ("English in,<br>command out.", "Local model. Confirm before it runs."),
}

TPL = """<!DOCTYPE html><html><head><meta charset='utf-8'><style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1280px; height:720px; background:#191919; color:#eee;
  font-family:'Segoe UI', Arial, sans-serif; overflow:hidden; }}
.bar {{ position:absolute; top:0; left:0; width:100%; height:12px;
  background:#FF671D; }}
.wrap {{ padding:70px 70px 0; height:100%; display:flex;
  flex-direction:column; }}
.eyebrow {{ font-size:30px; color:#FF671D; font-weight:bold;
  letter-spacing:2px; text-transform:uppercase; }}
h1 {{ font-size:92px; line-height:1.08; color:#fff; margin:18px 0 0;
  font-weight:bold; }}
.promise {{ font-size:34px; color:#bbb; margin-top:22px; }}
.cmd {{ margin-top:auto; margin-bottom:64px; background:#0a0a0a;
  border:2px solid #FF671D; border-radius:12px; padding:20px 28px;
  font-family:Consolas, monospace; font-size:36px; color:#d4d4d4;
  display:inline-block; align-self:flex-start; }}
.cmd .d {{ color:#777; }}
.cmd .k {{ color:#569cd6; font-weight:bold; }}
.py {{ position:absolute; right:64px; bottom:56px; font-size:26px;
  color:#666; }}
</style></head><body><div class='bar'></div><div class='wrap'>
<div class='eyebrow'>Python package</div>
<h1>{hook}</h1>
<div class='promise'>{promise}</div>
<div class='cmd'><span class='d'>$</span> <span class='k'>pip install</span> {pipname}</div>
</div><div class='py'>pypi.org &middot; SE4CPS</div></body></html>"""


def write():
    out = []
    for p in PKGS:
        hook, promise = HOOK[p["key"]]
        pipname = p["key"]
        html = TPL.format(hook=hook, promise=promise, pipname=pipname)
        f = os.path.join(OUT, p["key"] + ".html")
        open(f, "w", encoding="utf-8").write(html)
        out.append(f)
    return out


if __name__ == "__main__":
    import shoot
    from concurrent.futures import ThreadPoolExecutor
    files = write()
    os.makedirs(shoot.TMP, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for r in ex.map(shoot.shoot, list(enumerate(files))):
            print(r)
