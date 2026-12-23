#!/usr/bin/env python3
"""Checks that the catalog links still open (YouTube playlists are checked by check_playlists.py).

Usage: python scripts/check_links.py [--unverified] [--write]
--unverified  only resources with verified: false
--write       a link that answers 2xx/3xx on a resource marked verified: false becomes verified: true
              (the curation note says how it was checked); an http:// link that only works as https:// is
              rewritten; a link that fails is reported, never changed
GitHub repositories are checked with `git ls-remote` (the web pages refuse automated requests).
Prints one line per broken link. Polite: a few requests at a time, a browser User-Agent, 20 s timeout.
"""

import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"


def status(url):
    gh = re.match(r"https://github\.com/([\w.-]+/[\w.-]+)", url)
    if gh:
        try:
            # a private or missing repository must fail, not wait for a password
            r = subprocess.run(
                ["git", "ls-remote", f"https://github.com/{gh.group(1)}", "HEAD"],
                capture_output=True,
                timeout=60,
                env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
            )
        except subprocess.TimeoutExpired:
            return "timeout"
        return 200 if r.returncode == 0 else 404
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 400, 429):
                continue
            return e.code
        except Exception as e:
            if method == "HEAD":
                continue
            return type(e).__name__
    return "?"


def check(item):
    """Status of the item's link; an http:// link that fails is tried again as https://."""
    url = item[2]
    code = status(url)
    if not (isinstance(code, int) and code < 400) and url.startswith("http://"):
        alt = "https://" + url[len("http://") :]
        alt_code = status(alt)
        if isinstance(alt_code, int) and alt_code < 400:
            return alt_code, alt
    return code, url


def main():
    only_unverified, write = "--unverified" in sys.argv, "--write" in sys.argv
    items = []
    for path in sorted((ROOT / "catalog").rglob("*.yaml")):
        d = yaml.safe_load(path.read_text(encoding="utf-8"))
        url = d.get("url") or ""
        if not url.startswith(("http://", "https://")) or "youtube.com/playlist" in url or "instagram.com" in url:
            continue
        if only_unverified and d.get("verified"):
            continue
        items.append((path, d, url))
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        results = list(pool.map(check, items))
    today, broken, fixed = time.strftime("%Y-%m-%d"), 0, 0
    for (path, d, url), (code, final) in zip(items, results, strict=True):
        ok = isinstance(code, int) and code < 400
        if ok and final != url and write:
            d["url"] = final
            path.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
        if not ok:
            broken += 1
            print(f"{code}\t{path.relative_to(ROOT)}\t{url}")
        elif write and not d.get("verified"):
            d["verified"] = True
            note = d.get("curation_note", "")
            d["curation_note"] = (note + f" Link abriu na conferência automática de {today}.").strip()
            path.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
            fixed += 1
    print(f"{len(items)} links checked, {broken} broken" + (f", {fixed} marked verified" if write else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
