#!/usr/bin/env python3
"""Checks through the YouTube API which captions the courses in other languages have.

Usage: python scripts/check_captions.py [--all]
By default skips what was checked in the last 30 days; --all checks everything again.
Looks at the first video of each playlist not in Portuguese and updates `translation`:
- "legenda oficial": there are Portuguese captions made by a person (trackKind standard);
- "legenda automática": there are captions (human or automatic) in another language, which
  the YouTube player translates to Portuguese;
- "sem tradução": the video has no captions at all.
"dublado" and "versão brasileira" are never downgraded: the API does not report dubbed audio tracks.
Cost: 51 units per course (1 to find the video, 50 to list its captions).
"""

import json
import os
import pathlib
import sys
import time
import urllib.parse
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = os.environ.get("YOUTUBE_API_KEY", "")
KEEP = {"dublado", "versão brasileira"}


def call(resource, **params):
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/" + resource + "?" + urllib.parse.urlencode(params),
                                 headers={"X-Goog-Api-Key": KEY} if KEY else {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


today = time.strftime("%Y-%m-%d")
summary = {}
for path in sorted((ROOT / "catalog").rglob("*.yaml")):
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    playlist = d.get("youtube_playlist")
    if not playlist or d.get("language") in (None, "português") or d.get("translation") in KEEP:
        continue
    checked = d.get("translation_checked_at")
    if checked and "--all" not in sys.argv and (time.time() - time.mktime(time.strptime(checked, "%Y-%m-%d"))) < 30 * 86400:
        continue
    try:
        items = call("playlistItems", part="contentDetails", playlistId=playlist, maxResults=1).get("items", [])
        if not items:
            continue
        tracks = [c["snippet"] for c in call("captions", part="snippet", videoId=items[0]["contentDetails"]["videoId"]).get("items", [])]
    except urllib.error.HTTPError as e:
        if e.code == 403 and b"quota" in e.read():
            print("Daily quota used up; run again tomorrow to continue.")
            break
        continue
    if any(t["language"].lower().startswith("pt") and t["trackKind"] != "asr" for t in tracks):
        result = "legenda oficial"
    elif tracks:
        result = "legenda automática"
    else:
        result = "sem tradução"
    summary[result] = summary.get(result, 0) + 1
    new = {}
    for k, v in d.items():
        if k in ("translation", "translation_checked_at"):
            continue
        new[k] = v
        if k == "language":
            new["translation"] = result
            new["translation_checked_at"] = today
    path.write_text(yaml.safe_dump(new, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
print(summary)
