"""The design tokens in design/tokens.json and the :root variables of site/index.html stay the same."""

import json
import re

from app.build import ROOT

TOKENS = json.loads((ROOT / "design" / "tokens.json").read_text(encoding="utf-8"))
CSS = (ROOT / "site" / "index.html").read_text(encoding="utf-8").split("</style>")[0]


def block(selector: str) -> dict[str, str]:
    start = CSS.index(selector)
    body = CSS[CSS.index("{", start) + 1 : CSS.index("}", start)]
    return {k: v.strip() for k, v in re.findall(r"--([\w-]+):\s*([^;}]+)", body)}


def expected(theme: str) -> dict[str, str]:
    out = {k: v[theme] for k, v in TOKENS["color"].items()}
    out |= {k: v[theme] for k, v in TOKENS["area"]["values"].items()}
    out["edge"] = TOKENS["edge"][theme]
    out["shadow"], out["shadow-md"] = TOKENS["shadow"]["sm"][theme], TOKENS["shadow"]["md"][theme]
    return out


def test_light_tokens_match_css():
    css = block(":root {\n  --bg")
    for name, value in expected("light").items():
        assert css[name] == value, name
    assert css["radius"] == TOKENS["radius"]
    for k in ("display", "body", "mono"):
        assert css[k] == TOKENS["font"][k]


def test_dark_tokens_match_both_dark_blocks():
    for selector in (':root:not([data-theme="light"])', ':root[data-theme="dark"]'):
        css = block(selector)
        for name, value in expected("dark").items():
            assert css[name] == value, (selector, name)


def test_control_heights():
    css = block(":root { --ctl-sm")
    assert [css["ctl-sm"], css["ctl"], css["ctl-lg"]] == list(TOKENS["control"].values())
