#!/usr/bin/env python3
"""Exports the catalog as an Obsidian vault, with notes linked by [[links]].

Usage: python -m app build && python scripts/export_obsidian.py [folder]
Writes Matérias/, Materiais/, Trilhas/, Áreas/, Instituições/ and Baralhos/ (Spaced Repetition plugin
format: "question::answer"). The vault is for readers, so its folders and text are in Portuguese.
Reads dist/data.json and dist/mapped.json, written by scripts/build_data.py.
"""

import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGET = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build" / "obsidian" / "Grade Livre"


def fname(name):
    return re.sub(r'[\\/:*?"<>|#^\[\]]', "-", name).strip()[:120]


def institution(r):
    return (r.get("institution") or "").replace("GitHub · ", "")


def main():
    data = json.loads((ROOT / "dist" / "data.json").read_text(encoding="utf-8"))
    mp = ROOT / "dist" / "mapped.json"
    mapped = json.loads(mp.read_text(encoding="utf-8"))["items"] if mp.exists() else []
    nxt = data.get("next", {})
    if TARGET.exists():
        shutil.rmtree(TARGET)
    for d in ("Matérias", "Materiais", "Trilhas", "Áreas", "Instituições", "Baralhos"):
        (TARGET / d).mkdir(parents=True)
    resources = data["resources"]
    names, used = {}, set()
    for r in resources:
        n = fname(r["name"])
        if n.lower() in used:
            n = fname(f"{r['name']} ({institution(r) or r['id']})")
        if n.lower() in used:
            n = fname(f"{r['name']} ({r['id']})")
        used.add(n.lower())
        names[r["id"]] = n
    by_subject, by_area, by_institution, trails_of = {}, {}, {}, {}
    for r in resources:
        if r.get("subject"):
            by_subject.setdefault(r["subject"], []).append(r)
        by_area.setdefault(r.get("area") or "Multidisciplinar", []).append(r)
        if institution(r):
            by_institution.setdefault(institution(r), []).append(r)
    for t in data["trails"]:
        for s in t["steps"]:
            if "resource" in s:
                trails_of.setdefault(s["resource"], []).append(t)
    queue = {}
    for m in mapped:
        if m.get("s"):
            queue.setdefault(m["s"], []).append(m)
    subject_area = {s: items[0].get("area") or "Multidisciplinar" for s, items in by_subject.items()}
    for s, items in queue.items():
        subject_area.setdefault(s, items[0]["a"])

    def link(rid):
        return f"[[{names[rid]}]]"

    # Resources
    for r in resources:
        lines = ["---", "type: resource", f"grupo: {r['group']}", f"area: {r.get('area', '')}"]
        for k, label in (("topic", "tema"), ("level", "nivel"), ("language", "idioma"), ("translation", "traducao"), ("videos", "videos")):
            if r.get(k):
                lines.append(f"{label}: {json.dumps(r[k], ensure_ascii=False)}")
        lines += [f"conferido: {str(r.get('verified', False)).lower()}", f"url: {r.get('url', '')}", "---", f"# {r['name']}", ""]
        meta = []
        if r.get("subject"):
            meta.append(f"Matéria: [[{fname(r['subject'])}]]")
        meta.append(f"Área: [[{fname(r.get('area') or 'Multidisciplinar')}]]")
        if institution(r):
            meta.append(f"Fonte: [[{fname(institution(r))}]]")
        lines += [" · ".join(meta), ""]
        if r.get("url"):
            lines += [f"[Abrir o material]({r['url']})", ""]
        if r.get("note"):
            lines += [r["note"], ""]
        if r.get("practice"):
            lines += ["## Para praticar", *[f"- {link(a)}" for a in r["practice"] if a in names], ""]
        if trails_of.get(r["id"]):
            lines += ["## Trilhas", *[f"- [[{fname(t['title'])}]]" for t in trails_of[r["id"]]], ""]
        (TARGET / "Materiais" / f"{names[r['id']]}.md").write_text("\n".join(lines), encoding="utf-8")
    # Subjects
    for s in sorted(set(by_subject) | set(queue)):
        items = sorted(
            by_subject.get(s, []),
            key=lambda r: (not r.get("verified"), r.get("language") not in (None, "português"), -(r.get("videos") or 0)),
        )
        before = [x for x, y in nxt.items() if y == s]
        lines = [
            "---",
            "type: subject",
            f"area: {subject_area.get(s, '')}",
            "---",
            f"# {s}",
            "",
            f"Área: [[{fname(subject_area.get(s, 'Multidisciplinar'))}]]",
        ]
        if before:
            lines.append("Antes: " + ", ".join(f"[[{fname(x)}]]" for x in before))
        if nxt.get(s):
            lines.append(f"Depois: [[{fname(nxt[s])}]]")
        lines.append("")
        if items:
            lines += [
                f"## Opções revisadas ({len(items)})",
                *[
                    f"- {link(r['id'])}: {institution(r)}, {r.get('language') or 'português'}"
                    + (f", {r['videos']} vídeos" if r.get("videos") else "")
                    for r in items
                ],
                "",
            ]
        if queue.get(s):
            lines += [
                f"## Na fila de curadoria ({len(queue[s])})",
                *[f"- [{m['n']}](https://www.youtube.com/playlist?list={m['p']}): {m['c']}, {m['v']} vídeos" for m in queue[s]],
                "",
            ]
        (TARGET / "Matérias" / f"{fname(s)}.md").write_text("\n".join(lines), encoding="utf-8")
    # Trails
    for t in data["trails"]:
        lines = ["---", "type: trail", "---", f"# {t['title']}", "", t["description"], ""]
        module, n_module = None, 0
        for i, s in enumerate(t["steps"], 1):
            if s.get("module") and s["module"] != module:
                module = s["module"]
                n_module += 1
                module_ids = [x["resource"] for x in t["steps"] if x.get("module") == module and "resource" in x]
                decks = [d for d in data["decks"] if set(d["resources"]) & set(module_ids)]
                lines += ["", f"## Módulo {n_module}: {module}", ""]
                if decks:
                    lines += ["Revisar: " + ", ".join(f"[[{fname(d['title'])}]]" for d in decks), ""]
            if s.get("pending"):
                lines.append(f"{i}. Pendente: {s['pending']}" + (f" ({s['comment']})" if s.get("comment") else ""))
                continue
            if s["resource"] not in names:
                continue
            extra = []
            if s.get("required") is False:
                extra.append("opcional")
            if s.get("comment"):
                extra.append(s["comment"])
            lines.append(f"{i}. {link(s['resource'])}" + (f" ({'; '.join(extra)})" if extra else ""))
        (TARGET / "Trilhas" / f"{fname(t['title'])}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Areas and institutions
    for area, items in by_area.items():
        subjects = sorted(s for s, a in subject_area.items() if a == area)
        lines = ["---", "type: area", "---", f"# {area}", "", f"{len(items)} materiais revisados.", ""]
        if subjects:
            lines += ["## Disciplinas", *[f"- [[{fname(s)}]]" for s in subjects], ""]
        (TARGET / "Áreas" / f"{fname(area)}.md").write_text("\n".join(lines), encoding="utf-8")
    for inst, items in by_institution.items():
        lines = ["---", "type: institution", "---", f"# {inst}", "", *[f"- {link(r['id'])}" for r in items]]
        (TARGET / "Instituições" / f"{fname(inst)}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # Decks
    for d in data["decks"]:
        lines = [
            "---",
            "type: deck",
            "---",
            f"# {d['title']}",
            "",
            "#flashcards",
            "",
            "Reforça: " + ", ".join(link(x) for x in d["resources"] if x in names),
            "",
        ]
        lines += [f"{c['front']}::{c['back']}" for c in d["cards"]]
        (TARGET / "Baralhos" / f"{fname(d['title'])}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    home = [
        "# Grade Livre",
        "",
        "Cofre gerado a partir do repositório do catálogo. Use a visão de grafo para navegar.",
        "",
        "## Trilhas",
        *[f"- [[{fname(t['title'])}]]" for t in data["trails"]],
        "",
        "## Áreas",
        *[f"- [[{fname(a)}]]" for a in sorted(by_area)],
    ]
    (TARGET / "Início.md").write_text("\n".join(home) + "\n", encoding="utf-8")
    print(f"Vault at {TARGET}: {sum(1 for _ in TARGET.rglob('*.md'))} notes")


if __name__ == "__main__":
    main()
