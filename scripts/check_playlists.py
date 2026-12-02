#!/usr/bin/env python3
"""Checks through the official API that every playlist in the catalog exists and is public.

Usage: python scripts/check_playlists.py
- A playlist that is gone or private: the resource becomes `verified: false`.
- A playlist that is found: build/youtube/playlists.json gets its channel and video count,
  which build_data.py uses. This API data never enters the repository.
Cost: 1 quota unit per 50 playlists.
"""

import json
import os
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY = os.environ.get("YOUTUBE_API_KEY", "")


def batch(ids):
    url = "https://www.googleapis.com/youtube/v3/playlists?" + urllib.parse.urlencode(
        {"part": "snippet,contentDetails,status", "id": ",".join(ids), "maxResults": 50})
    req = urllib.request.Request(url, headers={"X-Goog-Api-Key": KEY} if KEY else {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("items", [])


def save(path, data):
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")


files = {}
for path in (ROOT / "catalog").rglob("*.yaml"):
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    if d.get("youtube_playlist"):
        files.setdefault(d["youtube_playlist"], []).append((path, d))
ids = list(files)
found = {}
for i in range(0, len(ids), 50):
    try:
        items = batch(ids[i:i + 50])
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        sys.exit("API daily quota used up; run again after it resets." if "quota" in body.lower() else f"API error {e.code}: {body[:200]}")
    for p in items:
        if p["status"]["privacyStatus"] in ("public", "unlisted"):
            found[p["id"]] = {"channel": p["snippet"]["channelTitle"], "channel_id": p["snippet"]["channelId"],
                              "videos": p["contentDetails"]["itemCount"]}
changed = 0
for pid, entries in files.items():
    for path, d in entries:
        ok = pid in found and found[pid]["videos"] > 0
        third_party = re.search(r"terceiros|não oficial|recópia|espelho|reupload|não identific", d.get("note", "").lower())
        if ok and not d.get("institution"):
            d["institution"] = found[pid]["channel"]
            save(path, d)
        if ok and not d.get("verified") and not third_party:
            d["verified"] = True
            note = re.sub(r"\s*URL exata não apareceu nos resultados de busca[^.]*\.?", "", d.pop("note", "")).strip()
            if note:
                d["note"] = note
            save(path, d)
            changed += 1
        elif d.get("verified") != ok and not ok:
            d["verified"] = False
            d["note"] = (d.pop("note", "") + " Playlist não encontrada ou vazia na conferência pela API.").strip()
            save(path, d)
            changed += 1
out = ROOT / "build" / "youtube"
out.mkdir(parents=True, exist_ok=True)
(out / "playlists.json").write_text(json.dumps({"checked_at": time.strftime("%Y-%m-%d"), "playlists": found}, ensure_ascii=False, indent=1),
                                    encoding="utf-8")
print(f"{len(ids)} playlists in the catalog, {len(found)} found, {len(ids) - len(found)} missing, {changed} with a changed check")
