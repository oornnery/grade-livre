#!/usr/bin/env python3
"""Lists the videos of each catalog playlist through the official API: title, duration and whether it embeds.

Usage:
  python scripts/map_videos.py                  # resources used in trails first, then the rest
  python scripts/map_videos.py --trails-only
  python scripts/map_videos.py --refresh <resource-id> ...

The key comes only from the environment (YOUTUBE_API_KEY) and goes in the X-Goog-Api-Key header, never in the URL.
Without the variable, calls go out without a key (useful when a proxy injects the credential).

Output: build/youtube/videos.json, outside git. The API terms allow keeping titles and durations for 30 days, so
older entries are dropped on every run; entries fetched in the last 7 days are kept unless --refresh.
Private and deleted videos are left out. build_data.py turns this file into dist/videos.json.

Quota: 1 unit per call. playlistItems lists 50 videos per call and videos.list gives 50 durations per call, so a
playlist of 200 videos costs 8 units; the whole catalog (~17,900 videos) about 900 to 1,000. When the daily quota
runs out, the script saves what it has and stops; the next run resumes from there.
"""

import datetime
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
OUT = ROOT / "build" / "youtube" / "videos.json"
API = "https://www.googleapis.com/youtube/v3/"
KEY = os.environ.get("YOUTUBE_API_KEY", "")
FRESH_DAYS, KEEP_DAYS = 7, 30
DURATION = re.compile(r"P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?$")
spent = 0


class QuotaExceeded(Exception):
    pass


def seconds(iso):
    """ISO 8601 duration (PT1H2M3S, P1DT2H, P0D) to seconds; 0 when it does not parse."""
    m = DURATION.match(iso or "")
    if not m:
        return 0
    w, d, h, mi, s = (int(x or 0) for x in m.groups())
    return (((w * 7 + d) * 24 + h) * 60 + mi) * 60 + s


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
            spent += 1
            body = e.read().decode(errors="replace")
            if "quotaExceeded" in body or "dailyLimitExceeded" in body:
                raise QuotaExceeded from None
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(2**attempt)
                continue
            raise RuntimeError(f"API error {e.code} in {resource}: {body[:300]}") from None
    raise RuntimeError(f"API error in {resource}")


def playlist_videos(playlist):
    """The public and unlisted videos of a playlist, in playlist order."""
    titles, token = {}, None
    while True:
        page = call(
            "playlistItems", part="contentDetails,snippet", playlistId=playlist, maxResults=50, **({"pageToken": token} if token else {})
        )
        for it in page.get("items", []):
            titles.setdefault(it["contentDetails"]["videoId"], it["snippet"]["title"])
        token = page.get("nextPageToken")
        if not token:
            break
    ids, details = list(titles), {}
    for i in range(0, len(ids), 50):
        for v in call("videos", part="contentDetails,status", id=",".join(ids[i : i + 50]), maxResults=50).get("items", []):
            details[v["id"]] = v
    # deleted videos are missing from videos.list; private ones come back with their status
    return [
        {"id": vid, "t": titles[vid], "s": seconds(v["contentDetails"].get("duration")), "e": v["status"].get("embeddable", True)}
        for vid in ids
        if (v := details.get(vid)) and v["status"].get("privacyStatus") in ("public", "unlisted")
    ]


def targets(only=(), trails_only=False):
    """[(resource_id, playlist)]: the resources used in trails first, in trail order, then the rest by id."""
    playlists = {}
    for path in (ROOT / "catalog").rglob("*.yaml"):
        r = yaml.safe_load(path.read_text(encoding="utf-8"))
        if r.get("youtube_playlist"):
            playlists[r["id"]] = r["youtube_playlist"]
    order = []
    for path in sorted((ROOT / "trails").glob("*.yaml")):
        for step in yaml.safe_load(path.read_text(encoding="utf-8")).get("steps", []):
            rid = step.get("resource")
            if rid in playlists and rid not in order:
                order.append(rid)
    if not trails_only:
        order += sorted(set(playlists) - set(order))
    return [(rid, playlists[rid]) for rid in order if not only or rid in only]


def load(today):
    """The previous output, without entries older than the 30 days the API terms allow."""
    if not OUT.exists():
        return {"generated_at": "", "resources": {}}
    data = json.loads(OUT.read_text(encoding="utf-8"))
    oldest = (today - datetime.timedelta(days=KEEP_DAYS)).isoformat()
    data["resources"] = {k: v for k, v in data["resources"].items() if v.get("fetched_at", "") >= oldest}
    return data


def save(data):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data["generated_at"] = datetime.date.today().isoformat()
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def run(todo, data, refresh=False, today=None):
    """Fetches each playlist not fetched recently and saves after each one. False when the quota ran out."""
    today = today or datetime.date.today()
    fresh = (today - datetime.timedelta(days=FRESH_DAYS)).isoformat()
    for rid, playlist in todo:
        old = data["resources"].get(rid)
        if old and not refresh and old.get("fetched_at", "") >= fresh:
            continue
        try:
            videos = playlist_videos(playlist)
        except QuotaExceeded:
            return False
        except RuntimeError as e:
            print(f"  {rid}: {e}")
            continue
        data["resources"][rid] = {"fetched_at": today.isoformat(), "videos": videos}
        save(data)
        print(f"  {rid}: {len(videos)} videos")
    return True


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    flags = {a for a in args if a.startswith("--")}
    todo = targets([a for a in args if not a.startswith("--")], "--trails-only" in flags)
    data = load(datetime.date.today())
    print(f"{len(todo)} playlists to check")
    finished = run(todo, data, "--refresh" in flags)
    save(data)
    if not finished:
        print("API daily quota used up; what was fetched is saved. Run again after it resets.")
    print(f"{len(data['resources'])} playlists in {OUT.name}. Quota used: {spent} units")
    return 0


if __name__ == "__main__":
    sys.exit(main())
