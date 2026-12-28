"""Quality gates for the built profile. Prints "check: OK" or every rule that failed."""
from __future__ import annotations

import html
import json
import re
import sys
import xml.etree.ElementTree as ET

import yaml

from svgkit import ROOT, GlyphAtlas, contrast

NS = "{http://www.w3.org/2000/svg}"
errors: list[str] = []
_measure = GlyphAtlas("chk")


def ok(cond: bool, msg: str) -> None:
    if not cond:
        errors.append(msg)


def check_svg(path, budget: int) -> str:
    rel, raw = path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8")
    ok(len(raw.encode()) <= budget, f"{rel}: over {budget} bytes")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        ok(False, f"{rel}: invalid XML ({e})")
        return ""
    ok(root.get("role") == "img", f"{rel}: missing role=img")
    for tag in ("title", "desc"):
        el = root.find(NS + tag)
        ok(el is not None and bool((el.text or "").strip()), f"{rel}: empty <{tag}>")
    _, _, vw, vh = (float(v) for v in root.get("viewBox").split())
    for el in root.iter():
        tag = el.tag.replace(NS, "")
        ok(tag not in ("script", "foreignObject", "iframe", "image", "animate", "set", "animateTransform"), f"{rel}: <{tag}> not allowed")
        for k, v in el.attrib.items():
            name = k.split("}")[-1]
            ok(not name.lower().startswith("on"), f"{rel}: event attribute {name}")
            ok(name != "href" or v.startswith("#"), f"{rel}: external reference {v[:50]}")
        if tag == "text":  # measured with the committed fonts, which are at least as wide as the system ones
            run, fs, x = "".join(el.itertext()), float(el.get("font-size")), float(el.get("x"))
            w = _measure.width("mono" if "mo" in (el.get("class") or "").split() else "sans", fs, run)
            left = {"end": x - w, "middle": x - w / 2}.get(el.get("text-anchor"), x)
            ok(left >= -.5 and left + w <= vw + .5 and float(el.get("y")) <= vh, f"{rel}: text {run[:30]!r} leaves the image")
    ok(not re.search(r"url\(\s*['\"]?(https?:|//)|@import", raw), f"{rel}: external url")
    ok("animation:" not in raw or "prefers-reduced-motion" in raw, f"{rel}: no reduced-motion rule")
    ok(path.with_name(re.sub(r"-(dark|light)\.svg$", lambda m: f"-{'light' if m[1] == 'dark' else 'dark'}.svg", path.name)).exists(),
       f"{rel}: missing its dark/light twin")
    return root.find(NS + "desc").text or ""


def main() -> None:
    cfg = yaml.safe_load((ROOT / "data" / "config.yml").read_text(encoding="utf-8"))
    p = yaml.safe_load((ROOT / "data" / "profile.yml").read_text(encoding="utf-8"))
    gh = json.loads((ROOT / "data" / "github.json").read_text(encoding="utf-8"))
    md = (ROOT / "README.md").read_text(encoding="utf-8")

    for mode, t in cfg["tokens"].items():
        for key in ("text", "muted", "accent"):
            ok(contrast(t[key], t["bg"]) >= 4.5, f"{mode} {key} on bg is below 4.5:1")

    e = cfg["ember"]
    for key in ("text", "muted", "accent", "hot"):
        ok(contrast(e[key], e["bg2"]) >= 4.5, f"ember {key} is below 4.5:1")

    svgs = sorted((ROOT / "assets").rglob("*.svg"))
    desc = {f.stem: check_svg(f, cfg["budgets"]["svg_max"]) for f in svgs}
    ok(bool(svgs), "no SVGs were built")
    ok(sum(f.stat().st_size for f in svgs) <= cfg["budgets"]["assets_total_max"], "assets are over budget")

    # the banner's numbers are GitHub's numbers
    total = gh.get("signal", {}).get("contributions_12mo")
    if total:
        ok(f"{total:,} contributions in the last year" in desc.get("hero-desktop-dark", ""), "banner total does not match github.json")

    for ref in re.findall(r'(?:src|srcset)="([^"]+)"', md):
        ok((ROOT / ref).exists(), f"README points at a missing file: {ref}")
    for a in re.findall(r"<img\b[^>]*>", md):
        ok(bool(re.search(r'alt="[^"]{10,}"', a)), "README image without alt text")
    plain = html.unescape(md)
    for words in [p["statement"], *(w["text"] for w in p["live"] + p["craft"] + p["workflow"]), p["closing"]]:
        ok(words in plain, f"README is missing: {words[:50]!r}")
    for r in p["live"]:
        ok(not r["url"] or r["url"].startswith("https://"), f"{r['name']}: link is not https")
    ok(not re.search(r"TODO|lorem|\{\w+\}", md), "README has a placeholder")

    public = {r["name"] for r in gh["repos"]}
    for w in p["work"]:
        if w["repo"] not in public:
            print(f"note: {w['repo']} is not a public repo, so its card is hidden")
    if errors:
        print("check: FAILED\n" + "\n".join(f"- {e}" for e in errors))
        sys.exit(1)
    print(f"check: OK ({len(svgs)} SVGs)")


if __name__ == "__main__":
    main()
