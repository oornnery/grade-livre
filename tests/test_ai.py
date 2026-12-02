"""The study assistant endpoint, with OpenRouter replaced by a mock transport."""

import json

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import ai

DATA = {
    "resources": [
        {"id": "py1", "name": "Curso de Python", "institution": "Curso em Vídeo", "subject": "Python", "verified": True},
        {"id": "calc", "name": "Cálculo I", "institution": "USP", "subject": "Cálculo I"},
    ],
    "trails": [{"id": "python", "title": "Python", "description": "Da sintaxe a projetos.", "steps": [{"resource": "py1"}]}],
}
VIDEOS = {"py1": [["aaaaaaaaaaa", "Instalando o Python", 600, True], ["bbbbbbbbbbb", "Variáveis", 700, True]]}


@pytest.fixture
def client(tmp_path, monkeypatch):
    (tmp_path / "data.json").write_text(json.dumps(DATA), encoding="utf-8")
    (tmp_path / "videos.json").write_text(json.dumps(VIDEOS), encoding="utf-8")
    ai._hits.clear()
    ai._cache.clear()
    app = FastAPI()
    app.add_api_route("/api/ask", ai.endpoint(tmp_path), methods=["POST"])
    return TestClient(app)


def mock_provider(monkeypatch, handler):
    real = httpx.AsyncClient
    monkeypatch.setattr(ai.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))


def sse(*chunks):
    lines = [f"data: {json.dumps({'choices': [{'delta': {'content': c}}]})}" for c in chunks]
    return "\n\n".join([*lines, "data: [DONE]"]) + "\n\n"


def test_off_without_a_key(client, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    assert client.post("/api/ask", json={"question": "oi"}).status_code == 503


def test_empty_question(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    assert client.post("/api/ask", json={"question": "  "}).status_code == 400
    assert client.post("/api/ask", content=b"not json").status_code == 400


def test_streams_the_answer_with_the_page_context(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    seen = {}

    def handler(request):
        seen["auth"] = request.headers["authorization"]
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, text=sse("Olá", ", mundo"))

    mock_provider(monkeypatch, handler)
    body = {
        "question": "O que é uma variável em Python?",
        "resource": "py1",
        "lesson": "bbbbbbbbbbb",
        "trail": "python",
        "notes": "minha nota",
    }
    res = client.post("/api/ask", json=body)
    assert res.status_code == 200
    assert res.text == "Olá, mundo"
    assert seen["auth"] == "Bearer test"
    sent = "\n".join(m["content"] for m in seen["body"]["messages"])
    assert "[Curso de Python](#res-py1)" in sent  # resolved from the id, not taken from the browser
    assert 'aula 2 de 2, "Variáveis"' in sent
    assert "minha nota" in sent
    assert "[Python](#trail-python)" in sent
    assert seen["body"]["stream"] is True


def test_provider_error_becomes_a_message(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    mock_provider(monkeypatch, lambda request: httpx.Response(500, text="boom"))
    res = client.post("/api/ask", json={"question": "oi"})
    assert res.status_code == 200
    assert "não respondeu" in res.text


def test_limits_per_address():
    ai._hits.clear()
    assert all(ai.allowed("1.2.3.4", now=1000 + i) for i in range(ai.PER_MINUTE))
    assert not ai.allowed("1.2.3.4", now=1000 + ai.PER_MINUTE)
    assert ai.allowed("1.2.3.4", now=1000 + 120)  # a minute later
    assert ai.allowed("5.6.7.8", now=1000)


def test_catalog_matches():
    found = ai.matches(DATA, "quero estudar cálculo")
    assert [r["id"] for r in found] == ["calc"]
    assert ai.matches(DATA, "?!") == []


def test_matches_ignore_words_that_say_nothing_about_the_subject():
    data = {
        "resources": [
            {"id": "lit", "name": "Literatura", "subject": "Literatura", "note": "Aulas em português."},
            {"id": "net", "name": "Curso de Redes", "subject": "Redes", "note": "Do modelo OSI ao roteamento."},
        ]
    }
    assert [r["id"] for r in ai.matches(data, "Quero estudar redes em português, por onde começo?")] == ["net"]


def test_context_lists_matching_trails(tmp_path):
    (tmp_path / "data.json").write_text(json.dumps(DATA), encoding="utf-8")
    ai._cache.clear()
    text = ai.context(tmp_path, {"question": "quero aprender python"})
    assert "[Python](#trail-python)" in text


def test_site_uses_the_same_stop_words():
    import re

    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    found = re.search(r'const AI_STOP = new Set\("([^"]+)"', js)
    assert found
    assert set(found.group(1).split()) == ai.STOP


def test_site_uses_the_same_rules():
    """The artifact asks Claude with AI_RULES; it must keep the server's scope and refusal."""
    import re

    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    found = re.search(r'const AI_RULES = ("(?:[^"\\]|\\.)*");', js)
    assert found
    assert json.loads(found.group(1)) == ai.SYSTEM


def test_rules_keep_the_assistant_on_the_site():
    sent = ai.messages(ai.Path("/nonexistent"), {"question": "Qual o placar do jogo?"})
    assert sent[0]["content"] == ai.SYSTEM
    assert "Só respondo sobre o Grade Livre e os seus estudos." in ai.SYSTEM
    assert sent[-1] == {"role": "user", "content": "Qual o placar do jogo?"}
