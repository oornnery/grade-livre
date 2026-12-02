"""Per-video lessons: scripts/map_videos.py with a mocked API, build_data's videos.json and the schema fields."""

import datetime
import email.message
import importlib.util
import io
import json
import urllib.error
import urllib.parse
from pathlib import Path

import jsonschema
import pytest

from app import build as b

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = Path(__file__).parent / "fixtures" / "youtube"


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture()
def mv(tmp_path, monkeypatch):
    mod = load_script("map_videos")
    monkeypatch.setattr(mod, "OUT", tmp_path / "videos.json")
    return mod


def api(pages, details, quota_for=()):
    """A fake urlopen: playlistItems pages by (playlist, pageToken), videos.list from `details`; quota error for some playlists."""
    calls = []

    def urlopen(req, timeout=None):
        url = urllib.parse.urlparse(req.full_url)
        q = dict(urllib.parse.parse_qsl(url.query))
        calls.append((url.path.rsplit("/", 1)[-1], q))
        assert "key" not in q, "the key goes in a header, never in the URL"
        if q.get("playlistId") in quota_for:
            body = b'{"error": {"errors": [{"reason": "quotaExceeded"}]}}'
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", email.message.Message(), io.BytesIO(body))
        if url.path.endswith("/playlistItems"):
            data = pages[(q["playlistId"], q.get("pageToken"))]
        else:
            data = {"items": [details[i] for i in q["id"].split(",") if i in details]}
        return io.BytesIO(json.dumps(data).encode())

    return urlopen, calls


def item(vid, title):
    return {"contentDetails": {"videoId": vid}, "snippet": {"title": title}}


def video(vid, duration, privacy="public", embeddable=True):
    return {"id": vid, "contentDetails": {"duration": duration}, "status": {"privacyStatus": privacy, "embeddable": embeddable}}


@pytest.mark.parametrize(
    ("iso", "secs"),
    [("PT1H2M3S", 3723), ("PT45S", 45), ("PT10M", 600), ("PT2H", 7200), ("P1DT1M", 86460), ("P0D", 0), ("", 0), ("nonsense", 0)],
)
def test_iso_8601_durations(iso, secs):
    assert load_script("map_videos").seconds(iso) == secs


def test_pages_durations_and_hidden_videos(mv, monkeypatch):
    pages = {
        ("PL1", None): {"items": [item("aaaaaaaaaa1", "Um"), item("aaaaaaaaaa2", "Dois")], "nextPageToken": "p2"},
        ("PL1", "p2"): {"items": [item("aaaaaaaaaa3", "Privado"), item("aaaaaaaaaa4", "Apagado"), item("aaaaaaaaaa5", "Cinco")]},
    }
    details = {
        "aaaaaaaaaa1": video("aaaaaaaaaa1", "PT10M"),
        "aaaaaaaaaa2": video("aaaaaaaaaa2", "PT1H", embeddable=False),
        "aaaaaaaaaa3": video("aaaaaaaaaa3", "PT5M", privacy="private"),
        "aaaaaaaaaa5": video("aaaaaaaaaa5", "PT30S", privacy="unlisted"),
    }
    urlopen, calls = api(pages, details)
    monkeypatch.setattr(mv.urllib.request, "urlopen", urlopen)
    data = {"resources": {}}
    assert mv.run([("res", "PL1")], data, today=datetime.date(2026, 12, 2)) is True
    entry = data["resources"]["res"]
    assert entry["fetched_at"] == "2026-12-02"
    assert entry["videos"] == [
        {"id": "aaaaaaaaaa1", "t": "Um", "s": 600, "e": True},
        {"id": "aaaaaaaaaa2", "t": "Dois", "s": 3600, "e": False},
        {"id": "aaaaaaaaaa5", "t": "Cinco", "s": 30, "e": True},
    ]
    assert [c[0] for c in calls] == ["playlistItems", "playlistItems", "videos"] and mv.spent == 3
    assert json.loads(mv.OUT.read_text(encoding="utf-8"))["resources"]["res"] == entry


def test_quota_keeps_what_was_fetched_and_skips_fresh_entries(mv, monkeypatch):
    pages = {("PL2", None): {"items": [item("bbbbbbbbbb1", "Um")]}}
    urlopen, calls = api(pages, {"bbbbbbbbbb1": video("bbbbbbbbbb1", "PT1M")}, quota_for={"PL3"})
    monkeypatch.setattr(mv.urllib.request, "urlopen", urlopen)
    today = datetime.date(2026, 12, 2)
    data = {"resources": {"fresh": {"fetched_at": "2026-11-30", "videos": []}}}
    todo = [("fresh", "PL1"), ("second", "PL2"), ("third", "PL3"), ("fourth", "PL4")]
    assert mv.run(todo, data, today=today) is False
    assert set(data["resources"]) == {"fresh", "second"}
    assert not any(q.get("playlistId") in ("PL1", "PL4") for _, q in calls), "fresh entries are kept, and nothing runs after the quota"


def test_main_exits_zero_on_quota_and_drops_old_entries(mv, monkeypatch, capsys):
    old = (datetime.date.today() - datetime.timedelta(days=40)).isoformat()
    mv.OUT.write_text(json.dumps({"generated_at": old, "resources": {"old": {"fetched_at": old, "videos": []}}}), encoding="utf-8")
    urlopen, _ = api({}, {}, quota_for={"PL1"})
    monkeypatch.setattr(mv.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(mv, "targets", lambda only, trails_only: [("res", "PL1")])
    assert mv.main([]) == 0
    assert "quota used up" in capsys.readouterr().out
    assert json.loads(mv.OUT.read_text(encoding="utf-8"))["resources"] == {}


def test_targets_put_trail_resources_first():
    todo = load_script("map_videos").targets()
    ids = [rid for rid, _ in todo]
    trail_only = [rid for rid, _ in load_script("map_videos").targets(trails_only=True)]
    assert trail_only and ids[: len(trail_only)] == trail_only and len(ids) > len(trail_only)


def test_lessons_hide_skipped_videos(monkeypatch):
    mod = b.build_data()
    monkeypatch.setattr(mod, "YT", FIXTURE)
    monkeypatch.setattr(mod, "cutoff", lambda: "2026-11-01")  # the fixture's fetched_at stays inside the 30 days
    resources = [{"id": "curso-em-video-python-mundo-1", "skip": ["fakeVideo02"]}, {"id": "no-videos"}]
    out = mod.lessons(resources)
    assert [v[0] for v in out["curso-em-video-python-mundo-1"]] == ["fakeVideo01", "fakeVideo03", "fakeVideo04"]
    assert out["curso-em-video-python-mundo-1"][1] == ["fakeVideo03", "Aula de teste 3", 3725, True]
    assert set(out) == {"curso-em-video-python-mundo-1"}
    assert resources[0]["vn"] == 3 and resources[0]["vs"] == 5225 and "vn" not in resources[1]


def test_build_writes_videos_json_and_counts(tmp_path, monkeypatch):
    mod = b.build_data()
    monkeypatch.setattr(mod, "YT", FIXTURE)
    monkeypatch.setattr(mod, "cutoff", lambda: "2026-11-01")
    mod.main(tmp_path)
    videos = json.loads((tmp_path / "videos.json").read_text(encoding="utf-8"))
    assert set(videos) == {"curso-em-video-python-mundo-1", "curso-em-video-python-mundo-2"}, "only catalog resources"
    assert videos["curso-em-video-python-mundo-2"][1] == ["fakeVideo06", "Aula de teste 6", 1800, False]
    data = {r["id"]: r for r in json.loads((tmp_path / "data.json").read_text(encoding="utf-8"))["resources"]}
    assert data["curso-em-video-python-mundo-2"]["vn"] == 3 and data["curso-em-video-python-mundo-2"]["vs"] == 5400


def test_build_without_videos_file_writes_none(tmp_path, monkeypatch):
    mod = b.build_data()
    monkeypatch.setattr(mod, "YT", tmp_path / "missing")
    (tmp_path / "videos.json").write_text("{}", encoding="utf-8")
    mod.main(tmp_path)
    assert not (tmp_path / "videos.json").exists()
    assert not any("vn" in r for r in json.loads((tmp_path / "data.json").read_text(encoding="utf-8"))["resources"])


def test_schema_accepts_skip_and_card_video():
    resource = json.loads((ROOT / "schema" / "resource.schema.json").read_text(encoding="utf-8"))
    deck = json.loads((ROOT / "schema" / "deck.schema.json").read_text(encoding="utf-8"))
    base = {"id": "x", "name": "Xx", "type": "curso/playlist", "verified": True}
    jsonschema.validate({**base, "skip": ["fakeVideo01", "a-b_c-d_e-f"]}, resource)
    card = {"id": "c", "front": "Pergunta?", "back": "Resposta"}
    jsonschema.validate({"id": "d", "title": "D", "resources": ["x"], "cards": [{**card, "video": "fakeVideo01"}]}, deck)
    for bad in ({**base, "skip": ["short"]}, {**base, "skip": "fakeVideo01"}):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(bad, resource)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({"id": "d", "title": "D", "resources": ["x"], "cards": [{**card, "video": "https://youtu.be/x"}]}, deck)


def test_lessons_drop_the_replacement_character(tmp_path, monkeypatch):
    mod = b.build_data()
    (tmp_path / "videos.json").write_text(
        json.dumps({"resources": {"x": {"fetched_at": "2026-12-01", "videos": [{"id": "v1", "t": "Aula � 2", "s": 60, "e": True}]}}}),
        encoding="utf-8",
    )
    monkeypatch.setattr(mod, "YT", tmp_path)
    monkeypatch.setattr(mod, "cutoff", lambda: "2026-11-01")
    assert mod.lessons([{"id": "x"}])["x"][0][1] == "Aula  2"
