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
    ai._all.clear()
    ai._cache.clear()
    app = FastAPI()
    app.add_api_route("/api/ask", ai.endpoint(tmp_path), methods=["POST"])
    app.add_api_route("/api/cards", ai.cards_endpoint(tmp_path), methods=["POST"])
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
    ai._all.clear()
    assert all(ai.allowed("1.2.3.4", now=1000 + i) for i in range(ai.PER_MINUTE))
    assert not ai.allowed("1.2.3.4", now=1000 + ai.PER_MINUTE)
    assert ai.allowed("1.2.3.4", now=1000 + 120)  # a minute later
    assert ai.allowed("5.6.7.8", now=1000)


def test_limits_per_day_forget_old_addresses_and_cap_everyone(monkeypatch):
    ai._hits.clear()
    ai._all.clear()
    monkeypatch.setattr(ai, "PER_MINUTE", 1000)
    assert all(ai.allowed("1.2.3.4", now=1000 + i) for i in range(ai.PER_DAY))
    assert not ai.allowed("1.2.3.4", now=2000)
    assert ai.allowed("1.2.3.4", now=1000 + 86400 + ai.PER_DAY)  # a day later
    ai.allowed("9.9.9.9", now=1000 + 3 * 86400)
    assert set(ai._hits) == {"9.9.9.9"}  # the idle address was dropped
    monkeypatch.setattr(ai, "DAILY_CAP", 3)
    assert ai.allowed("a", now=1000 + 3 * 86400) and ai.allowed("b", now=1000 + 3 * 86400)
    assert not ai.allowed("c", now=1000 + 3 * 86400) and "c" not in ai._hits


def test_client_address_comes_from_the_proxy_header(monkeypatch):
    from starlette.requests import Request

    def req(headers, host="10.0.0.1"):
        raw = [(k.lower().encode(), v.encode()) for k, v in headers.items()]
        return Request({"type": "http", "headers": raw, "client": (host, 1)})

    spoof = {"X-Forwarded-For": "6.6.6.6, 1.2.3.4", "CF-Connecting-IP": "1.2.3.4"}
    monkeypatch.delenv("CLIENT_IP_HEADER", raising=False)
    assert ai.client_ip(req(spoof)) == "10.0.0.1"  # no header set: the connection's address
    monkeypatch.setenv("CLIENT_IP_HEADER", "CF-Connecting-IP")
    assert ai.client_ip(req(spoof)) == "1.2.3.4"
    assert ai.client_ip(req({})) == "10.0.0.1"
    assert ai.client_ip(req({"CF-Connecting-IP": "2001:db8:1:2:3:4:5:6"})) == "2001:db8:1:2::/64"


def test_requests_from_other_sites_or_too_large_are_refused(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    for path in ("/api/ask", "/api/cards"):
        assert client.post(path, json={"question": "oi"}, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
        big = {"question": "oi", "notes": "x" * (ai.MAX_BODY + 10), "resource": "r", "lesson": "l"}
        assert client.post(path, json=big).status_code == 413
        body = iter([b'{"question": "', b"x" * ai.MAX_BODY, b'"}'])
        assert client.post(path, content=body).status_code == 400  # no Content-Length, still cut at MAX_BODY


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


def test_tools_read_the_built_catalog(tmp_path):
    (tmp_path / "data.json").write_text(json.dumps(DATA), encoding="utf-8")
    (tmp_path / "videos.json").write_text(json.dumps(VIDEOS), encoding="utf-8")
    ai._cache.clear()
    found = ai.run_tool(tmp_path, "search_catalog", {"query": "python"})
    assert "[Python](#trail-python)" in found and "[Curso de Python](#res-py1)" in found
    assert "Módulo" not in ai.run_tool(tmp_path, "get_trail", {"id": "python"}).splitlines()[0]
    assert "[Curso de Python](#res-py1)" in ai.run_tool(tmp_path, "get_trail", {"id": "python"})
    lessons = ai.run_tool(tmp_path, "get_resource", {"id": "py1"})
    assert "aula 2: [Variáveis](#lesson-py1~bbbbbbbbbbb)" in lessons
    assert ai.run_tool(tmp_path, "get_resource", {"id": "#res-py1"}) == lessons  # the link instead of the id
    assert ai.run_tool(tmp_path, "get_trail", {"id": "trail-python"}) != "Trilha não encontrada."
    assert ai.run_tool(tmp_path, "get_resource", {"id": "nope"}) == "Material não encontrado."
    assert ai.run_tool(tmp_path, "delete_everything", {}) == "Ferramenta desconhecida."


def test_tool_calls_run_and_the_answer_streams(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    bodies = []

    def handler(request):
        bodies.append(json.loads(request.content))
        if len(bodies) == 1:  # the model asks for the lessons, in two pieces as providers stream them
            parts = [
                {"tool_calls": [{"index": 0, "id": "c1", "function": {"name": "get_resource", "arguments": '{"id": '}}]},
                {"tool_calls": [{"index": 0, "function": {"arguments": '"py1"}'}}]},
            ]
            lines = [f"data: {json.dumps({'choices': [{'delta': p}]})}" for p in parts]
            return httpx.Response(200, text="\n\n".join([*lines, "data: [DONE]"]) + "\n\n")
        return httpx.Response(200, text=sse("A aula 2 é Variáveis."))

    mock_provider(monkeypatch, handler)
    res = client.post("/api/ask", json={"question": "qual a aula 2 do curso py1?"})
    assert res.text == "A aula 2 é Variáveis."
    assert len(bodies) == 2 and "tools" in bodies[0]
    call, result = bodies[1]["messages"][-2:]
    assert call["tool_calls"][0]["function"] == {"name": "get_resource", "arguments": '{"id": "py1"}'}
    assert result["role"] == "tool" and result["tool_call_id"] == "c1"
    assert "#lesson-py1~bbbbbbbbbbb" in result["content"]


def test_the_last_round_has_no_tools(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    bodies = []
    ask_again = {"tool_calls": [{"index": 0, "id": "c", "function": {"name": "search_catalog", "arguments": '{"query": "x"}'}}]}

    def handler(request):
        bodies.append(json.loads(request.content))
        if "tools" in bodies[-1]:
            return httpx.Response(200, text=f"data: {json.dumps({'choices': [{'delta': ask_again}]})}\n\ndata: [DONE]\n\n")
        return httpx.Response(200, text=sse("fim"))

    mock_provider(monkeypatch, handler)
    assert client.post("/api/ask", json={"question": "oi"}).text == "fim"
    assert len(bodies) == ai.MAX_ROUNDS + 1


def test_site_has_the_same_tools():
    import re

    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    block = js[js.index("const AI_TOOLS = [") : js.index("async function aiStream")]
    assert re.findall(r'\{ name: "(\w+)"', block) == [t["function"]["name"] for t in ai.TOOLS]


def test_cards_are_cleaned():
    raw = {"cards": [{"front": " O que é? ", "back": "Isto."}, {"front": "", "back": "x"}, {"front": 1, "back": "x"}, "texto"]}
    assert ai.clean_cards(raw) == [{"front": "O que é?", "back": "Isto."}]
    assert ai.clean_cards([{"front": "a", "back": "b"}] * 20) == [{"front": "a", "back": "b"}] * ai.MAX_CARDS
    assert ai.clean_cards("nada") == []


def test_cards_for_a_lesson(tmp_path, monkeypatch):
    (tmp_path / "data.json").write_text(json.dumps(DATA), encoding="utf-8")
    (tmp_path / "videos.json").write_text(json.dumps(VIDEOS), encoding="utf-8")
    ai._hits.clear()
    ai._all.clear()
    ai._cache.clear()
    app = FastAPI()
    app.add_api_route("/api/cards", ai.cards_endpoint(tmp_path), methods=["POST"])
    client = TestClient(app)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        content = json.dumps({"cards": [{"front": "O que é uma variável?", "back": "Um nome para um valor."}]})
        return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})

    mock_provider(monkeypatch, handler)
    res = client.post("/api/cards", json={"resource": "py1", "lesson": "bbbbbbbbbbb", "notes": "nota"})
    assert res.json() == {"cards": [{"front": "O que é uma variável?", "back": "Um nome para um valor."}]}
    assert seen["body"]["response_format"] == {"type": "json_object"}
    sent = "\n".join(m["content"] for m in seen["body"]["messages"])
    assert 'aula 2 de 2, "Variáveis"' in sent and "nota" in sent
    assert client.post("/api/cards", json={"resource": "py1"}).status_code == 400
    mock_provider(monkeypatch, lambda request: httpx.Response(200, json={"choices": [{"message": {"content": "não é json"}}]}))
    assert client.post("/api/cards", json={"resource": "py1", "lesson": "bbbbbbbbbbb"}).status_code == 502


def test_site_uses_the_same_cards_prompt():
    import re

    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    found = re.search(r'const AI_CARDS = ("(?:[^"\\]|\\.)*");', js)
    assert found
    assert json.loads(found.group(1)) == ai.CARDS


def test_tasks_send_our_instruction_without_tools(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, text=sse("- Python\n  - variáveis"))

    mock_provider(monkeypatch, handler)
    body = {"task": "mindmap", "resource": "py1", "lesson": "bbbbbbbbbbb", "history": [{"role": "user", "content": "x"}]}
    assert client.post("/api/ask", json=body).text == "- Python\n  - variáveis"
    sent = seen["body"]["messages"]
    assert sent[-1] == {"role": "user", "content": ai.TASKS["mindmap"]}
    assert len(sent) == 3 and "tools" not in seen["body"]  # no history, no catalog lookups
    assert 'aula 2 de 2, "Variáveis"' in sent[1]["content"]
    assert client.post("/api/ask", json={"task": "rm -rf", "lesson": "bbbbbbbbbbb"}).status_code == 400
    assert client.post("/api/ask", json={"task": "summary"}).status_code == 400  # tasks are about a lesson


def test_site_uses_the_same_tasks():
    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    line = next(x for x in js.splitlines() if x.startswith("const AI_TASKS = "))
    assert json.loads(line.removeprefix("const AI_TASKS = ").removesuffix(";")) == ai.TASKS


def test_an_empty_answer_says_so(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, text="data: [DONE]\n\n")  # all the tokens went into thinking

    mock_provider(monkeypatch, handler)
    res = client.post("/api/ask", json={"task": "summary", "resource": "py1", "lesson": "bbbbbbbbbbb"})
    assert "não escreveu nada" in res.text
    assert seen["body"]["reasoning"] == {"enabled": False}


def test_trail_tasks_need_a_trail_and_see_its_steps(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, text=sse("- Desenvolvedor Python"))

    mock_provider(monkeypatch, handler)
    assert client.post("/api/ask", json={"task": "skills", "lesson": "bbbbbbbbbbb"}).status_code == 400
    assert client.post("/api/ask", json={"task": "plan", "trail": "python"}).status_code == 200
    context = seen["body"]["messages"][1]["content"]
    assert "[Curso de Python](#res-py1)" in context  # the plan links each step
    assert seen["body"]["messages"][-1]["content"] == ai.TASKS["plan"]


def test_site_draws_the_icons_the_model_may_name():
    import re

    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    block = js[js.index("const TOPIC_ICONS = {") : js.index("};", js.index("const TOPIC_ICONS = {"))]
    assert re.findall(r"^  (\w+): '", block, re.M) == ai.ICONS.split()
    assert all(f"[{i}]" in ai.TASKS["skills"] for i in ai.ICONS.split())


def test_trails_that_hold_a_matching_resource_are_suggested(tmp_path):
    data = {
        "resources": [{"id": "sip", "name": "Curso Básico de VoIP e SIP", "subject": "VoIP"}],
        "trails": [
            {"id": "net", "title": "Redes", "description": "Da base ao roteamento.", "steps": [{"resource": "sip", "module": "VoIP"}]}
        ],
    }
    (tmp_path / "data.json").write_text(json.dumps(data), encoding="utf-8")
    ai._cache.clear()
    text = ai.context(tmp_path, {"question": "quero aprender sip"})
    assert "[Redes](#trail-net), módulo VoIP" in text


def test_site_links_lessons_whose_video_id_has_capitals():
    from app.build import ROOT

    js = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    assert "(#[A-Za-z0-9~_-]+|https:" in js


def test_course_tasks_see_the_lessons_with_links(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, text=sse("## Semana 1"))

    mock_provider(monkeypatch, handler)
    assert client.post("/api/ask", json={"task": "course_plan", "lesson": "x"}).status_code == 400  # needs the course
    assert client.post("/api/ask", json={"task": "course_plan", "resource": "py1"}).status_code == 200
    context = seen["body"]["messages"][1]["content"]
    assert "aula 2: [Variáveis](#lesson-py1~bbbbbbbbbbb)" in context


def test_pronunciation_is_a_lesson_task_with_youglish_links(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    assert "youglish.com/pronounce/" in ai.TASKS["pronunciation"]
    assert ai.SCOPE.get("pronunciation", "lesson") == "lesson"
    assert client.post("/api/ask", json={"task": "pronunciation", "trail": "english"}).status_code == 400
