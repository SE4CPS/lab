"""Upload an MP4 to the Dr. Berhe YouTube channel (unlisted by default)
and optionally add it to a playlist.

Credentials come from C:/Users/sberhe/.youtube.env (never committed).
If the access token is expired, refresh it first:

  curl -s https://oauth2.googleapis.com/token \
    -d client_id=$YT_CLIENT_ID -d client_secret=$YT_CLIENT_SECRET \
    -d refresh_token=$YT_REFRESH_TOKEN -d grant_type=refresh_token

Usage:
  python upload_video.py video.mp4 "Video Title" [playlistId]
"""
import json, os, sys, urllib.request

ENV = r"C:/Users/sberhe/.youtube.env"
for line in open(ENV, encoding="utf-8"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        os.environ.setdefault(k, v)

TOK = os.environ["YT_ACCESS_TOKEN"]
path, title = sys.argv[1], sys.argv[2]
playlist = sys.argv[3] if len(sys.argv) > 3 else None
size = os.path.getsize(path)

meta = {
    "snippet": {"title": title, "categoryId": "27",
                "description": "DATA-013: Introduction to SQL, "
                               "University of the Pacific."},
    "status": {"privacyStatus": "unlisted",
               "selfDeclaredMadeForKids": False},
}

req = urllib.request.Request(
    "https://www.googleapis.com/upload/youtube/v3/videos"
    "?part=snippet,status&uploadType=resumable",
    method="POST", data=json.dumps(meta).encode())
req.add_header("Authorization", "Bearer " + TOK)
req.add_header("Content-Type", "application/json")
req.add_header("X-Upload-Content-Length", str(size))
req.add_header("X-Upload-Content-Type", "video/mp4")
with urllib.request.urlopen(req) as r:
    upload_url = r.headers["Location"]

req = urllib.request.Request(upload_url, method="PUT",
                             data=open(path, "rb").read())
req.add_header("Authorization", "Bearer " + TOK)
req.add_header("Content-Type", "video/mp4")
with urllib.request.urlopen(req) as r:
    vid = json.load(r)["id"]
print("uploaded: https://youtu.be/" + vid)

if playlist:
    req = urllib.request.Request(
        "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet",
        method="POST",
        data=json.dumps({"snippet": {
            "playlistId": playlist,
            "resourceId": {"kind": "youtube#video",
                           "videoId": vid}}}).encode())
    req.add_header("Authorization", "Bearer " + TOK)
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as r:
        json.load(r)
    print("added to playlist", playlist)
