"""YouTube helpers for the PyPI package videos.

Credentials come from C:/Users/sberhe/.youtube.env and are never printed.
Uploads are unlisted; making a video public is a separate, human step.
"""
import json, os, urllib.request, urllib.error

ENV = r"C:/Users/sberhe/.youtube.env"
API = "https://www.googleapis.com/youtube/v3"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3"
_tok = None


def _env():
    d = {}
    for line in open(ENV, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            d[k] = v
    return d


def token():
    """Fresh access token. The stored one expires hourly, so always
    refresh rather than trusting what is on disk."""
    global _tok
    if _tok:
        return _tok
    e = _env()
    body = urllib.parse.urlencode({
        "client_id": e["YT_CLIENT_ID"],
        "client_secret": e["YT_CLIENT_SECRET"],
        "refresh_token": e["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token"}).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token",
                                 data=body, method="POST")
    with urllib.request.urlopen(req) as r:
        _tok = json.load(r)["access_token"]
    return _tok


def call(url, method="GET", data=None, ctype="application/json", raw=None):
    body = raw if raw is not None else (
        json.dumps(data).encode() if data is not None else None)
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", "Bearer " + token())
    if body is not None:
        req.add_header("Content-Type", ctype)
    try:
        with urllib.request.urlopen(req) as r:
            txt = r.read().decode()
            return json.loads(txt) if txt.strip() else {}, r.headers
    except urllib.error.HTTPError as ex:
        detail = ex.read().decode()[:600]
        raise SystemExit(f"YouTube API {ex.code} on {method} "
                         f"{url.split('?')[0]}:\n{detail}")


def my_playlists():
    out, page = [], None
    while True:
        u = (f"{API}/playlists?part=snippet,status&mine=true"
             f"&maxResults=50") + (f"&pageToken={page}" if page else "")
        d, _ = call(u)
        out += [(i["id"], i["snippet"]["title"],
                 i["status"]["privacyStatus"]) for i in d.get("items", [])]
        page = d.get("nextPageToken")
        if not page:
            return out


def create_playlist(title, description, privacy="unlisted"):
    d, _ = call(f"{API}/playlists?part=snippet,status", "POST", {
        "snippet": {"title": title, "description": description},
        "status": {"privacyStatus": privacy}})
    return d["id"]


def upload(path, title, description, tags, privacy="unlisted"):
    size = os.path.getsize(path)
    meta = {"snippet": {"title": title, "description": description,
                        "tags": tags, "categoryId": "28"},
            "status": {"privacyStatus": privacy,
                       "selfDeclaredMadeForKids": False}}
    req = urllib.request.Request(
        f"{UPLOAD}/videos?part=snippet,status&uploadType=resumable",
        method="POST", data=json.dumps(meta).encode())
    req.add_header("Authorization", "Bearer " + token())
    req.add_header("Content-Type", "application/json")
    req.add_header("X-Upload-Content-Length", str(size))
    req.add_header("X-Upload-Content-Type", "video/mp4")
    with urllib.request.urlopen(req) as r:
        where = r.headers["Location"]
    put = urllib.request.Request(where, method="PUT",
                                 data=open(path, "rb").read())
    put.add_header("Authorization", "Bearer " + token())
    put.add_header("Content-Type", "video/mp4")
    with urllib.request.urlopen(put) as r:
        return json.load(r)["id"]


def add_to_playlist(playlist_id, video_id):
    call(f"{API}/playlistItems?part=snippet", "POST",
         {"snippet": {"playlistId": playlist_id,
                      "resourceId": {"kind": "youtube#video",
                                     "videoId": video_id}}})


def set_thumbnail(video_id, png):
    call(f"{UPLOAD}/thumbnails/set?videoId={video_id}", "POST",
         ctype="image/png", raw=open(png, "rb").read())


import urllib.parse  # noqa: E402  (used by token())
