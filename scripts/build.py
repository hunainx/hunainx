"""Build the banner, the cards and README.md.

Words: data/profile.yml. Numbers: data/github.json. Layout: data/config.yml. Output is deterministic.
"""
from __future__ import annotations

import json
import shutil

import yaml

from components import cards, hero
from svgkit import ROOT, esc


def load(name: str):
    return yaml.safe_load((ROOT / "data" / name).read_text(encoding="utf-8"))


def write(rel: str, svg: str) -> str:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8", newline="\n")
    return rel


def picture(stem: str, alt: str, bp: dict) -> str:
    """Widest first: when a viewer forces a theme, GitHub keeps only that theme's first source."""
    out = ["<picture>"]
    for tier, cond in (("desktop", f" and (min-width: {bp['desktop']}px)"), ("mid", f" and (min-width: {bp['mid']}px)"), ("mobile", "")):
        out += [f'<source media="(prefers-color-scheme: {m}){cond}" srcset="{stem}-{tier}-{m}.svg">' for m in ("dark", "light")]
    return "".join(out) + f'<img src="{stem}-desktop-light.svg" alt="{esc(alt)}"></picture>'


def main() -> None:
    p, cfg = load("profile.yml"), load("config.yml")
    gh = json.loads((ROOT / "data" / "github.json").read_text(encoding="utf-8"))
    repos = {r["name"]: r for r in gh["repos"]}
    tiers, modes = ("desktop", "mid", "mobile"), ("dark", "light")
    shutil.rmtree(ROOT / "assets", ignore_errors=True)

    for tier in tiers:
        for m in modes:
            write(f"assets/hero-{tier}-{m}.svg", hero.render(cfg["tokens"][m], p, gh, cfg, tier))

    work = [w for w in p["work"] if w["repo"] in repos]  # a repo that is no longer public drops out
    links = []
    for i, item in enumerate(work):
        repo = repos[item["repo"]]
        row = work[i - i % 2:i - i % 2 + 2]
        for tier in tiers:
            probe = cards.Doc(10, cfg["tokens"]["dark"])
            h = max(cards.size(probe, c, cfg, tier)[1] for c in (row if tier != "mobile" else [item]))
            for m in modes:
                write(f"assets/work/{item['repo']}-{tier}-{m}.svg", cards.render(cfg["tokens"][m], repo, item, cfg, tier, i % 2, h))
        links.append(f'<a href="{esc(repo["url"])}">{picture("assets/work/" + item["repo"], cards.alt(repo, item, cfg), cfg["breakpoints"])}</a>')

    rows = ["| Project | What it is |", "| :-- | :-- |"]
    rows += [f"| {'[**' + r['name'] + '**](' + r['url'] + ')' if r['url'] else '**' + r['name'] + '**'} | {r['text']} |" for r in p["live"]]
    md = (ROOT / "templates" / "README.md.tpl").read_text(encoding="utf-8").format(
        hero=f"<p>{picture('assets/hero', hero.alt(p, gh, cfg), cfg['breakpoints'])}</p>",
        about="\n\n".join(" ".join(a.split()) for a in p["about"]),
        links=" · ".join(f"[{x['label']}]({x['url']})" for x in p["links"]),
        work="<p>" + "".join(links) + "</p>",   # no whitespace: the two columns must share a line
        live="\n".join(rows),
        method="\n".join(f"{i}. {s}" for i, s in enumerate(p["method"], 1)),
        tools="\n".join(f"- **{x['group']}:** {x['items']}" for x in p["tools"]),
    )
    (ROOT / "README.md").write_text(md, encoding="utf-8", newline="\n")
    print(f"build: {len(list((ROOT / 'assets').rglob('*.svg')))} SVGs, {len(work)} cards")


if __name__ == "__main__":
    main()
