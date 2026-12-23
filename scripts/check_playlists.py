#!/usr/bin/env python3
"""Checks through the official API that every playlist in the catalog exists and is public.

Usage: python scripts/check_playlists.py
- A playlist that is gone, private or empty: the resource becomes `verified: false` and its `curation_note` says so;
  the line is removed when the playlist is found again.
- A playlist that is found: build/youtube/playlists.json gets its channel and video count, which build_data.py uses.
  This API data never enters the repository: for a resource without `institution` the channel is only printed,
  as a suggestion for curation.
Cost: 1 quota unit per 50 playlists.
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
KEY = os.environ.get("YOUTUBE_API_KEY", "")
MISSING = "Playlist não encontrada ou vazia na conferência pela API."
THIRD_PARTY = re.compile(r"terceiros|não oficial|recópia|espelho|reupload|não identific")


def batch(ids):
    url = "https://www.googleapis.com/youtube/v3/playlists?" + urllib.parse.urlencode(
        {"part": "snippet,contentDetails,status", "id": ",".join(ids), "maxResults": 50}
    )
    req = urllib.request.Request(url, headers={"X-Goog-Api-Key": KEY} if KEY else {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("items", [])


def save(path, data):
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")


def update(d, info):
    """Applies the API answer for one resource (None when the playlist is missing). Changes only `verified` and the
    notes, never API data. The status line goes to `curation_note`; older runs put it in the public `note`."""
    before = dict(d)
    ok = bool(info) and info["videos"] > 0
    notes = {k: re.sub(r"\s*" + re.escape(MISSING), "", d.get(k) or "").strip() for k in ("note", "curation_note")}
    if ok and not d.get("verified") and not THIRD_PARTY.search(notes["note"].lower()):
        d["verified"] = True
        notes["note"] = re.sub(r"\s*URL exata não apareceu nos resultados de busca[^.]*\.?", "", notes["note"]).strip()
    elif not ok:
        d["verified"] = False
        notes["curation_note"] = (notes["curation_note"] + " " + MISSING).strip()
    for k, text in notes.items():
        if text:
            d[k] = text
        else:
            d.pop(k, None)
    return d != before


def main():
    files = {}
    for path in sorted((ROOT / "catalog").rglob("*.yaml")):
        d = yaml.safe_load(path.read_text(encoding="utf-8"))
        if d.get("youtube_playlist"):
            files.setdefault(d["youtube_playlist"], []).append((path, d))
    ids = list(files)
    found = {}
    for i in range(0, len(ids), 50):
        try:
            items = batch(ids[i : i + 50])
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            sys.exit(
                "API daily quota used up; run again after it resets." if "quota" in body.lower() else f"API error {e.code}: {body[:200]}"
            )
        for p in items:
            if p["status"]["privacyStatus"] in ("public", "unlisted"):
                found[p["id"]] = {
                    "channel": p["snippet"]["channelTitle"],
                    "channel_id": p["snippet"]["channelId"],
                    "videos": p["contentDetails"]["itemCount"],
                }
    changed = 0
    for pid, entries in files.items():
        for path, d in entries:
            if update(d, found.get(pid)):
                save(path, d)
                changed += 1
            if pid in found and not d.get("institution"):
                print(f"{path.relative_to(ROOT)}: no institution; the API names the channel {found[pid]['channel']!r}")
    out = ROOT / "build" / "youtube"
    out.mkdir(parents=True, exist_ok=True)
    (out / "playlists.json").write_text(
        json.dumps({"checked_at": time.strftime("%Y-%m-%d"), "playlists": found}, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"{len(ids)} playlists in the catalog, {len(found)} found, {len(ids) - len(found)} missing, {changed} with a changed check")


if __name__ == "__main__":
    main()
