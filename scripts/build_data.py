#!/usr/bin/env python3
"""Builds the site data from the repository and the latest YouTube mapping.

Usage: python scripts/build_data.py [output_folder]   (default: dist/)

Outputs (outside git, rebuilt on every publish):
- data.json: validated catalog, trails and decks, with the video count of each playlist.
- videos.json: the lessons of each playlist (title, duration, embeddable), when build/youtube/videos.json exists
  (scripts/map_videos.py); data.json then gets the count (`vn`) and total seconds (`vs`) of each resource.
- mapped.json: playlists from mapped channels (build/youtube/channels/) that are not in the catalog yet, with a suggested
  area and subject. It is the curation queue: nothing in it was reviewed by a person. Playlists listed in
  curation/rejected-playlists.yaml were reviewed and left out, so they stay out of it.

Data from the YouTube API (titles, counts) may be kept for 30 days at most: channel files, playlists.json and
videos.json entries older than that (by checked_at / fetched_at), or without a date, are left out with a warning.
Run scripts/map_youtube.py, scripts/check_playlists.py and scripts/map_videos.py before each publish.
"""

import datetime
import json
import pathlib
import re
import subprocess
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from subjects import NEXT, subject_of

ROOT = pathlib.Path(__file__).resolve().parent.parent
YT = ROOT / "build" / "youtube"
REJECTED = ROOT / "curation" / "rejected-playlists.yaml"
KEEP_DAYS = 30

# area names are shown on the site, so they stay in Portuguese
AREAS = [
    (
        "Saúde",
        r"sa[uú]de|medicin|m[eé]dic|enfermag|anatom|histolog|fisiolog|patolog|farmac|epidemi|nutri|odonto|psicolog|psiquiatr|health|cl[ií]nic|oftalm|retina|infectolog",
    ),
    ("Direito", r"direito|jur[ií]dic|\blaw\b|constitucional|penal|processo civil|tribut|legisla"),
    (
        "Computação",
        r"programa[cç][aã]o|programming|programas? de computador|python|java\b|javascript|\bc\+\+|\bc#|linguagem c\b|redes de computadores|linux|banco[s]? de dados|database|\bsql\b|algorit|software|\bweb\b|html|computa|intelig[eê]ncia artificial|machine learning|aprendizado de m|deep learning|neural|ci[eê]ncia de dados|data science|seguran[cç]a da informa|cyber|hardware|\bcs\s?\d|\b6\.\d|ccna|devops|cloud|git\b|llm|nlp",
    ),
    (
        "Matemática",
        r"c[aá]lculo|[aá]lgebra|matem[aá]tic|geometria|estat[ií]stic|probabil|equa[cç][oõ]es|calculus|algebra|\bmath|18\.\d|an[aá]lise real|topolog|combinat|aritm|trigonom",
    ),
    ("Física", r"f[ií]sica|physics|\b8\.\d|qu[aâ]ntica|eletromag|relatividade|astronom|cosmolog"),
    ("Química", r"qu[ií]mic|chem|\b5\.\d"),
    ("Biologia", r"biolog|gen[eé]tic|ecolog|zoolog|bot[aâ]nic|bioqu[ií]m|evolu[cç]|microbiolog|\b7\.\d"),
    (
        "Engenharia",
        r"engenharia|circuit|el[eé]tric|eletr[oô]nic|mec[aâ]nica dos|estrutur|resist[eê]ncia dos|termodin|controle|produ[cç][aã]o|engineering|aerodin|hidr[aá]ul|materiais",
    ),
    ("Economia", r"econom|finan[cç]|\b14\.\d|\b15\.4|monet[aá]r|contabil"),
    ("Administração", r"administra|gest[aã]o|log[ií]stica|marketing|neg[oó]cio|empreend|cadeia de supr"),
    ("Educação", r"educa[cç]|pedagog|did[aá]tic|ensino de|forma[cç][aã]o de professores|alfabetiz"),
    (
        "Humanidades",
        r"filosof|hist[oó]ri|sociolog|antropolog|letras|literat|pol[ií]tic|lingu[ií]st|libras|ingl[eê]s|l[ií]ngua portuguesa|arte|m[uú]sica|philosophy|history|literature|psychology|geograf",
    ),
]
COURSE = re.compile(
    r"aula|curso|disciplina|lecture|course|m[oó]dulo|semestre|bimestre|mestrado|doutorado|gradua|licenciatura|bacharel|\b[A-Z]{2,5}[ -]?\d{3,4}[A-Z]?\b|\b\d{1,2}\.\d{2,4}[A-Z]{0,2}\b|cs\d{2,3}|spring|fall|primeiros passos|introdu|fundamentos|completo",
    re.I,
)
NOT_COURSE = re.compile(
    r"ato p[uú]blico|semana d[aoe]|ciclo de palestras|palestra|encontro|jornada|simp[oó]sio|workshop|seminars?\b|walkthroughs|public programming|office hours|\bfair\b|puzzle day|websérie|\b\d{1,2}[ºo°] ano\b|ensino fundamental|\bEF ?I+\b|\bkids\b|graduation|commencement|class of \d{4}|lecture series|devane|\btcc\b|trabalho de conclus|est[aá]gio supervisionado|how we teach|\blive|\bevento|semin[aá]rio|congresso|webinar|entrevista|podcast|jornal|not[ií]cia|cerim[oô]nia|formatura|cola[cç][aã]o|defesa|posse|conselho|reuni[aã]o|shorts|vlog|teaser|trailer|homenage|festival|mostra|debate|audi[eê]ncia|boletim|fair\b|reels|favorites|uploads|clips|cortes|bastidores|campanha|institucional|vestibular|inscri[cç]|edital|programa [a-z]+ no ar|talk show|document[aá]rio",
    re.I,
)
FOREIGN_CHANNELS = {
    "Stanford Online",
    "CS50",
    "MIT OpenCourseWare",
    "YaleCourses",
    "3Blue1Brown",
    "StatQuest with Josh Starmer",
    "Caltech",
    "Harvard University",
    "CMU Database Group",
    "CS186Berkeley",
    "Vizuara",
}


def area_of(text):
    for area, rx in AREAS:
        if re.search(rx, text, re.I):
            return area
    return ""


def cutoff():
    """The oldest date API data may have here, as in scripts/map_videos.py: the terms allow 30 days."""
    return (datetime.date.today() - datetime.timedelta(days=KEEP_DAYS)).isoformat()


def stale(n, what):
    if n:
        print(f"warning: left out {n} {what} older than {KEEP_DAYS} days or without a date; run the YouTube scripts again", file=sys.stderr)


def rejected():
    """Playlist ids that curation reviewed and left out of the catalog: they never go back to the queue."""
    if not REJECTED.exists():
        return set()
    return {r["playlist"] for r in yaml.safe_load(REJECTED.read_text(encoding="utf-8")) or []}


def lessons(resources):
    """{resource_id: [[video_id, title, seconds, embeddable], ...]} from build/youtube/videos.json, without the
    videos curation hides (`skip`). Adds to each resource its video count (`vn`) and total seconds (`vs`), so the
    site computes trail progress without downloading the lesson lists."""
    path = YT / "videos.json"
    if not path.exists():
        return {}
    fetched = json.loads(path.read_text(encoding="utf-8"))["resources"]
    oldest = cutoff()
    fresh = {k: v for k, v in fetched.items() if v.get("fetched_at", "") >= oldest}
    stale(len(fetched) - len(fresh), "playlists of videos.json")
    out = {}
    for r in resources:
        skip = set(r.get("skip", []))
        # U+FFFD comes from titles broken at the source; the artifact refuses files that carry it
        videos = [
            [v["id"], v["t"].replace("\ufffd", ""), v["s"], v["e"]] for v in fresh.get(r["id"], {}).get("videos", []) if v["id"] not in skip
        ]
        if videos:
            out[r["id"]] = videos
            r["vn"], r["vs"] = len(videos), sum(v[2] for v in videos)
    return out


def main(out: pathlib.Path | None = None) -> None:
    out = out or (pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist")
    out.mkdir(parents=True, exist_ok=True)
    tmp = ROOT / "build" / "catalog.json"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "validate.py"), "--export", str(tmp)], check=True)
    data = json.loads(tmp.read_text(encoding="utf-8"))
    counts, oldest = {}, cutoff()
    if (YT / "playlists.json").exists():
        checked = json.loads((YT / "playlists.json").read_text(encoding="utf-8"))
        if checked.get("checked_at", "") >= oldest:
            counts = checked["playlists"]
        else:
            stale(1, "playlists.json")
    for r in data["resources"]:
        # a documentary about Python is not another Python course: no subject, so it never shows up as an alternative
        s = r.get("subject") or (subject_of(r["name"], r.get("area")) if r.get("group") != "documentaries" else None)
        if s:
            r["subject"] = s
        c = counts.get(r.get("youtube_playlist") or "")
        if c:
            r["videos"] = c["videos"]
    known = {r["youtube_playlist"] for r in data["resources"] if r.get("youtube_playlist")} | rejected()
    mapped, seen, dates, old = [], set(), set(), 0
    for path in sorted((YT / "channels").glob("*.json")):
        channel = json.loads(path.read_text(encoding="utf-8"))
        if channel.get("checked_at", "") < oldest:
            old += 1
            continue
        dates.add(channel["checked_at"])
        foreign = channel["channel"] in FOREIGN_CHANNELS
        for p in channel["playlists"]:
            pid, title, n = p["youtube_playlist"], p["title"].strip(), p["videos"]
            if pid in known or pid in seen or n < 8 or NOT_COURSE.search(title) or not pid.startswith("PL"):
                continue
            area = area_of(title)
            if not (COURSE.search(title) or (area and n >= 10)):
                continue
            language = "inglês" if foreign else "português"
            if re.search(r"portugu[eê]s|dublad|legendad", title, re.I):
                language = "português"
            elif re.search(r"espa[nñ]ol", title, re.I):
                language = "espanhol"
            seen.add(pid)
            item = {"p": pid, "n": title, "c": channel["channel"], "v": n, "a": area or "Multidisciplinar", "l": language}
            subject = subject_of(title, area or None)
            if subject:
                item["s"] = subject
            mapped.append(item)
    stale(old, "channel files")
    mapped.sort(key=lambda m: (m["a"], m["c"], -m["v"]))
    data["generated_at"] = max(dates) if dates else ""
    data["next"] = NEXT
    videos = lessons(data["resources"])
    if videos:
        (out / "videos.json").write_text(json.dumps(videos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    else:
        (out / "videos.json").unlink(missing_ok=True)
    (out / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "mapped.json").write_text(
        json.dumps({"checked_at": data["generated_at"], "items": mapped}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    by_area = {}
    for m in mapped:
        by_area[m["a"]] = by_area.get(m["a"], 0) + 1
    print(f"data.json: {len(data['resources'])} resources; mapped.json: {len(mapped)} playlists in the curation queue")
    print(", ".join(f"{a} {n}" for a, n in sorted(by_area.items(), key=lambda x: -x[1])))
    with_subject = sum(1 for r in data["resources"] if r.get("subject")) + sum(1 for m in mapped if m.get("s"))
    print(f"with a subject: {with_subject} of {len(data['resources']) + len(mapped)}")


if __name__ == "__main__":
    main()
