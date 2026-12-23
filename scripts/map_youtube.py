#!/usr/bin/env python3
"""Maps YouTube channels and playlists through the official API and lists candidates for curation.

Usage:
  YOUTUBE_API_KEY=... python scripts/map_youtube.py            # every channel in the catalog
  YOUTUBE_API_KEY=... python scripts/map_youtube.py @stanfordonline @cs50

The key comes only from the environment and goes in the X-Goog-Api-Key header, never in the URL.
Without the variable, calls go out without a key (useful when a proxy injects the credential).

Output goes to build/youtube/channels/<channel id>.json (outside git). Titles and descriptions from the API may not be kept
for more than 30 days, so they never enter the repository: curators pick playlists and write the YAML
with their own data (playlist id, area, level, note).

Quota: 1 unit per call; a 200-video playlist costs 4 units. The free quota is 10,000 units a day.
This script never uses search.list (100 units).
"""

import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "youtube" / "channels"
API = "https://www.googleapis.com/youtube/v3/"
KEY = os.environ.get("YOUTUBE_API_KEY", "")
MIN_VIDEOS = 6  # smaller playlists are rarely complete courses
spent = 0


def call(resource, **params):
    global spent
    url = API + resource + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"X-Goog-Api-Key": KEY} if KEY else {})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                spent += 1
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:300]
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(2**attempt)
                continue
            sys.exit(f"API error {e.code} in {resource}: {body}")
        except urllib.error.URLError as e:
            if attempt < 3:
                time.sleep(2**attempt)
                continue
            sys.exit(f"Network error in {resource}: {e.reason}")


def paginate(resource, **params):
    token = None
    while True:
        data = call(resource, maxResults=50, **({"pageToken": token} if token else {}), **params)
        yield from data.get("items", [])
        token = data.get("nextPageToken")
        if not token:
            break


def channel_id(ref):
    """Accepts @handle, a channel URL (/@x, /c/x, /user/x, /channel/UC...) or a UC... id."""
    m = re.search(r"(UC[\w-]{22})", ref)
    if m:
        return m.group(1)
    m = re.search(r"@([\w.-]+)", ref)
    if m:
        items = call("channels", part="id", forHandle="@" + m.group(1)).get("items", [])
        return items[0]["id"] if items else None
    m = re.search(r"/(?:c|user)/([^/?#]+)", ref)
    if m:
        items = call("channels", part="id", forUsername=m.group(1)).get("items", [])
        if items:
            return items[0]["id"]
        items = call("channels", part="id", forHandle="@" + m.group(1)).get("items", [])
        return items[0]["id"] if items else None
    return None


def map_channel(ref, known):
    cid = channel_id(ref)
    if not cid:
        print(f"  channel not found: {ref}")
        return None
    items = call("channels", part="snippet,statistics", id=cid).get("items", [])
    if not items:  # deleted or suspended
        print(f"  channel gone: {ref} ({cid})")
        return None
    info = items[0]
    playlists = []
    for p in paginate("playlists", part="snippet,contentDetails,status", channelId=cid):
        n = p["contentDetails"]["itemCount"]
        if n < MIN_VIDEOS or p["status"]["privacyStatus"] != "public":
            continue
        playlists.append(
            {
                "youtube_playlist": p["id"],
                "title": p["snippet"]["title"],
                "videos": n,
                "published": p["snippet"]["publishedAt"][:10],
                "in_catalog": p["id"] in known,
            }
        )
    playlists.sort(key=lambda x: (x["in_catalog"], -x["videos"]))
    return {
        "channel": info["snippet"]["title"],
        "channel_id": cid,
        "ref": ref,
        "subscribers": info["statistics"].get("subscriberCount"),
        "videos": info["statistics"].get("videoCount"),
        "playlists": playlists,
        "checked_at": time.strftime("%Y-%m-%d"),
    }


def main():
    resources = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in (ROOT / "catalog").rglob("*.yaml")]
    known = {r["youtube_playlist"] for r in resources if r.get("youtube_playlist")}
    refs = sys.argv[1:] or sorted({r["url"] for r in resources if r.get("type") == "canal" and "youtube.com" in r.get("url", "")})
    OUT.mkdir(parents=True, exist_ok=True)
    for ref in refs:
        print(f"Mapping {ref}")
        result = map_channel(ref, known)
        if result:
            (OUT / f"{result['channel_id']}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
            new = sum(not p["in_catalog"] for p in result["playlists"])
            print(f"  {len(result['playlists'])} playlists with {MIN_VIDEOS}+ videos, {new} not in the catalog")
    print(f"Quota used: about {spent} units")


if __name__ == "__main__":
    main()
