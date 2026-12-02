"""The data scripts: check_playlists (mocked API), subjects, build_data's 30-day rule, check_links."""

import datetime
import io
import json
import subprocess

import yaml

from app import build as b
from tests.test_videos import load_script

FOUND, GONE = "PLfound0000000000000000000000000", "PLgone00000000000000000000000000"


def test_check_playlists_writes_no_api_data_and_keeps_status_out_of_note(tmp_path, monkeypatch, capsys):
    mod = load_script("check_playlists")
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    (tmp_path / "catalog" / "g").mkdir(parents=True)
    found = {
        "id": "found",
        "name": "Achado",
        "youtube_playlist": FOUND,
        "verified": False,
        "note": "Boa. " + mod.MISSING,
        "curation_note": "Conferido. " + mod.MISSING,
    }
    gone = {"id": "gone", "name": "Sumido", "youtube_playlist": GONE, "verified": True, "note": "Nota pública."}
    for d in (found, gone):
        (tmp_path / "catalog" / "g" / f"{d['id']}.yaml").write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")

    def urlopen(req, timeout=None):
        assert "key=" not in req.full_url
        item = {
            "id": FOUND,
            "status": {"privacyStatus": "public"},
            "contentDetails": {"itemCount": 12},
            "snippet": {"channelTitle": "Canal da API", "channelId": "UCapi"},
        }
        return io.BytesIO(json.dumps({"items": [item]}).encode())

    monkeypatch.setattr(mod.urllib.request, "urlopen", urlopen)
    mod.main()

    text = (tmp_path / "catalog" / "g" / "found.yaml").read_text(encoding="utf-8")
    after = yaml.safe_load(text)
    assert after["verified"] is True
    assert "Canal da API" not in text and "institution" not in after, "API data never goes into the catalog"
    assert after["note"] == "Boa." and after["curation_note"] == "Conferido.", "the status line is gone once found"
    assert "Canal da API" in capsys.readouterr().out, "the channel is only a printed suggestion"

    after = yaml.safe_load((tmp_path / "catalog" / "g" / "gone.yaml").read_text(encoding="utf-8"))
    assert after["verified"] is False
    assert after["note"] == "Nota pública." and after["curation_note"] == mod.MISSING
    playlists = json.loads((tmp_path / "build" / "youtube" / "playlists.json").read_text(encoding="utf-8"))["playlists"]
    assert set(playlists) == {FOUND}


def test_check_playlists_adds_the_status_line_once():
    mod = load_script("check_playlists")
    d = {"verified": False, "curation_note": mod.MISSING}
    assert mod.update(d, None) is False and d["curation_note"] == mod.MISSING
    assert mod.update(d, {"videos": 0}) is False, "an empty playlist counts as missing"


def test_subject_of_course_numbers_and_dates():
    s = load_script("subjects").subject_of
    assert s("MIT 18.01 Single Variable Calculus") == "Cálculo I"
    assert s("Cálculo 1", "Matemática") == "Cálculo I"
    assert s("Cálculo 1", "Direito") == "", "a subject of another area does not apply"
    assert s("Palestras 2018.01") == "", "18.01 inside a date is not a course number"
    assert s("Turma 2016.006") == ""
    assert s("Física 8.01") == "Mecânica"


def test_build_data_leaves_out_api_data_older_than_30_days(tmp_path, monkeypatch, capsys):
    mod = b.build_data()
    yt = tmp_path / "youtube"
    (yt / "channels").mkdir(parents=True)
    today = datetime.date.today()
    fresh, old = today.isoformat(), (today - datetime.timedelta(days=31)).isoformat()

    def channel(name, checked_at):
        playlists = [{"youtube_playlist": f"PL{name}", "title": f"Curso de Python {name}", "videos": 20}]
        return {"channel": name, "channel_id": f"UC{name}", "playlists": playlists, **({"checked_at": checked_at} if checked_at else {})}

    for name, date in (("fresh", fresh), ("old", old), ("undated", None)):
        (yt / "channels" / f"UC{name}.json").write_text(json.dumps(channel(name, date)), encoding="utf-8")
    counts = {"PLHz_AreHm4dlKP6QQCekuIPky1CiwmdI6": {"channel": "x", "channel_id": "UCx", "videos": 99}}
    (yt / "playlists.json").write_text(json.dumps({"checked_at": old, "playlists": counts}), encoding="utf-8")
    lesson = {"videos": [{"id": "fakeVideo01", "t": "Aula", "s": 60, "e": True}]}
    videos = {
        "curso-em-video-python-mundo-1": {"fetched_at": fresh, **lesson},
        "curso-em-video-python-mundo-2": {"fetched_at": old, **lesson},
        "curso-em-video-python-mundo-3": lesson,
    }
    (yt / "videos.json").write_text(json.dumps({"generated_at": fresh, "resources": videos}), encoding="utf-8")
    monkeypatch.setattr(mod, "YT", yt)
    out = tmp_path / "out"
    mod.main(out)

    mapped = json.loads((out / "mapped.json").read_text(encoding="utf-8"))
    assert [m["c"] for m in mapped["items"]] == ["fresh"] and mapped["checked_at"] == fresh
    assert set(json.loads((out / "videos.json").read_text(encoding="utf-8"))) == {"curso-em-video-python-mundo-1"}
    data = json.loads((out / "data.json").read_text(encoding="utf-8"))
    assert not any("videos" in r for r in data["resources"]), "counts from an old playlists.json are left out"
    err = capsys.readouterr().err
    assert "2 channel files" in err and "playlists.json" in err and "2 playlists of videos.json" in err


def test_build_data_leaves_rejected_playlists_out_of_the_queue(tmp_path, monkeypatch):
    mod = b.build_data()
    yt = tmp_path / "youtube"
    (yt / "channels").mkdir(parents=True)
    playlists = [{"youtube_playlist": f"PL{name}", "title": f"Curso de Python {name}", "videos": 20} for name in ("kept", "rejected")]
    channel = {"channel": "c", "channel_id": "UCc", "playlists": playlists, "checked_at": datetime.date.today().isoformat()}
    (yt / "channels" / "UCc.json").write_text(json.dumps(channel), encoding="utf-8")
    rejected = tmp_path / "rejected-playlists.yaml"
    rejected.write_text("- playlist: PLrejected\n  reason: duplicate\n", encoding="utf-8")
    monkeypatch.setattr(mod, "YT", yt)
    monkeypatch.setattr(mod, "REJECTED", rejected)
    mod.main(tmp_path / "out")
    mapped = json.loads((tmp_path / "out" / "mapped.json").read_text(encoding="utf-8"))
    assert [m["p"] for m in mapped["items"]] == ["PLkept"]


def test_documentaries_get_no_subject_so_they_are_never_a_course_alternative(tmp_path, monkeypatch):
    mod = b.build_data()
    monkeypatch.setattr(mod, "YT", tmp_path / "youtube")
    mod.main(tmp_path / "out")
    by_id = {r["id"]: r for r in json.loads((tmp_path / "out" / "data.json").read_text(encoding="utf-8"))["resources"]}
    assert "subject" not in by_id["python-the-documentary"]
    assert by_id["curso-em-video-python-mundo-1"]["subject"] == "Python"


def test_rejected_playlists_are_sorted_unique_and_not_in_the_catalog():
    mod = b.build_data()
    rows = yaml.safe_load(mod.REJECTED.read_text(encoding="utf-8"))
    ids = [r["playlist"] for r in rows]
    assert ids == sorted(set(ids))
    reasons = {"not_course", "too_small", "private_or_gone", "low_reach", "bad_comments", "duplicate", "off_topic", "other"}
    assert all(set(r) == {"playlist", "reason"} and r["reason"] in reasons for r in rows)
    in_catalog = {yaml.safe_load(p.read_text(encoding="utf-8")).get("youtube_playlist") for p in mod.ROOT.glob("catalog/*/*.yaml")}
    assert not in_catalog & set(ids)


def test_check_links_git_never_prompts_and_times_out(monkeypatch):
    mod = load_script("check_links")
    seen = {}

    def run(cmd, **kwargs):
        seen.update(kwargs)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(mod.subprocess, "run", run)
    assert mod.status("https://github.com/owner/repo") == 200
    assert seen["env"]["GIT_TERMINAL_PROMPT"] == "0"

    def slow(cmd, **kwargs):
        raise subprocess.TimeoutExpired(cmd, kwargs["timeout"])

    monkeypatch.setattr(mod.subprocess, "run", slow)
    assert mod.status("https://github.com/owner/repo") == "timeout"


def test_subjects_of_math_in_other_areas_and_statistical_mechanics():
    s = load_script("subjects").subject_of
    assert s("Eixo de Computação | Cálculo I - Libras", "Computação") == "Cálculo I"
    assert s("Termodinâmica e Mecânica Estatística", "Física") == "Termodinâmica"
    assert s("Fenômenos de Transporte", "Engenharia") == "Mecânica dos fluidos"
