"""Open-source cards. Each has one still drawing of what the project does; ember marks its point."""
from __future__ import annotations

import random

from svgkit import num

from .base import Doc, wrap

ART_H = 168
GAP = 16  # space under each card, and between the two columns


def meta(repo: dict, item: dict, cfg: dict) -> str:
    parts = [repo.get("language") or "", item.get("licence") or ""]
    if repo.get("stars", 0) >= cfg["stars_min"]:
        parts.append(f"{repo['stars']} stars")
    return " · ".join(x for x in parts if x)


def alt(repo: dict, item: dict, cfg: dict) -> str:
    return f"{item['title']}: {item['text']} {meta(repo, item, cfg)}."


def size(d: Doc, item: dict, cfg: dict, tier: str) -> tuple[float, float, list[str]]:
    W = cfg["card_width"][tier]
    card = W - (GAP / 2 if tier != "mobile" else 0)
    lines = wrap(d, "sans", 15, item["text"], card - 40)
    return card, ART_H + 40 + len(lines) * 22 + 46, lines


def render(t: dict, repo: dict, item: dict, cfg: dict, tier: str, col: int, h: float) -> str:
    W = cfg["card_width"][tier]
    d = Doc(W, t)
    w, _, lines = size(d, item, cfg, tier)
    x = GAP / 2 if col and tier != "mobile" else 0
    e = t["e"]
    d.defs.append(f'<clipPath id="cp"><rect x="{num(x + .5)}" y=".5" width="{num(w - 1)}" height="{num(h - 1)}" rx="12"/></clipPath>'
                  f'<clipPath id="ap"><rect x="{num(x)}" y="0" width="{num(w)}" height="{ART_H}"/></clipPath>'
                  f'<linearGradient id="pn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{e["bg"]}"/><stop offset="1" stop-color="{e["bg2"]}"/></linearGradient>'
                  f'<radialGradient id="gl"><stop offset="0" stop-color="{e["deep"]}" stop-opacity=".62"/><stop offset=".5" stop-color="{e["deep"]}" stop-opacity=".2"/><stop offset="1" stop-color="{e["deep"]}" stop-opacity="0"/></radialGradient>'
                  f'<linearGradient id="em" gradientUnits="userSpaceOnUse" x1="{num(x)}" y1="0" x2="{num(x + w)}" y2="0"><stop offset="0" stop-color="{e["accent"]}"/><stop offset="1" stop-color="{e["hot"]}"/></linearGradient>')
    gx, gy = GLOW[item["art"]]
    d.add(f'<rect class="cd" x="{num(x + .5)}" y=".5" width="{num(w - 1)}" height="{num(h - 1)}" rx="12"/>'
          f'<g clip-path="url(#cp)"><g clip-path="url(#ap)"><rect x="{num(x)}" y="0" width="{num(w)}" height="{ART_H}" fill="url(#pn)"/>'
          f'<ellipse cx="{num(x + w * gx)}" cy="{num(ART_H * gy)}" rx="{num(w * .46)}" ry="{num(ART_H * .8)}" fill="url(#gl)"/>'
          + ART[item["art"]](d, x + 24, 0, w - 48, ART_H) + "</g></g>"
          f'<rect class="bd" x="{num(x + .5)}" y=".5" width="{num(w - 1)}" height="{num(h - 1)}" rx="12"/>')
    y = ART_H + 34
    d.add(f'<g class="tx">{d.text("display", 19, item["title"], x + 20, y, -.15)}</g>')
    y += 5
    for line in lines:
        y += 22
        d.add(d.body_text(15, line, x + 20, y, "mu"))
    d.add(d.body_text(13, meta(repo, item, cfg), x + 20, h - 18, "mu"))
    d.rule(f".cd{{fill:{t['surface']}}}.bd{{fill:none;stroke:{t['line']}}}.tx{{fill:{t['text']}}}.mu{{fill:{t['muted']}}}"
           f".ln{{fill:none;stroke:{e['line']}}}.em{{fill:{e['muted']}}}.b{{fill:{e['quiet']}}}.pg{{fill:{e['bg2']};stroke:{e['quiet']}}}"
           f".m{{fill:none;stroke:{e['muted']};stroke-width:1.5}}.a{{fill:url(#em)}}"
           f".as{{fill:none;stroke:{e['hot']};stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}"
           f".p{{fill:none;stroke:{e['text']};stroke-linecap:round}}.pa{{fill:none;stroke:{e['accent']};stroke-linecap:round}}.ac{{fill:{e['hot']}}}")
    return d.render(h + GAP, item["title"], alt(repo, item, cfg))


def evidence(d: Doc, x, y, w, h) -> str:
    """Lines of code; the quoted line is found and marked, the invented one is struck out."""
    out, y0, widths = [], y + 36, [(0, .42), (14, .62), (28, .5), (28, .7), (14, .34), (0, .2)]
    for i, (ind, f) in enumerate(widths):
        ly = y0 + i * 18
        lw = (w - 60) * f
        out.append(f'<rect class="b" x="{num(x)}" y="{num(ly)}" width="8" height="6" rx="1.5"/>')
        out.append(f'<rect class="{"a" if i == 2 else "b"}" x="{num(x + 24 + ind)}" y="{num(ly)}" width="{num(lw)}" height="6" rx="1.5"/>')
    ok, no = y0 + 2 * 18 + 3, y0 + 4 * 18 + 3
    out.append(f'<path class="as" d="M{num(x + w - 14)} {num(ok)}l4.5 4.5 9-10"/>')
    out.append(f'<path class="m" d="M{num(x + 34)} {num(no)}h{num((w - 60) * .34 + 8)}M{num(x + w - 12)} {num(no - 4.5)}l9 9m0-9l-9 9"/>')
    return "".join(out)


def citation(d: Doc, x, y, w, h) -> str:
    """A run of pages; one passage is lifted out and tied to its page."""
    out, pw, ph = [], 62, 84
    n = 4
    step = min(30, (w - pw - 110) / (n - 1))
    top = y + (h - ph) / 2
    for i in range(n):
        px = x + i * step
        out.append(f'<rect class="pg" x="{num(px + .5)}" y="{num(top + .5)}" width="{pw}" height="{ph}" rx="3"/>')
    px = x + (n - 1) * step + 10
    for j in range(6):
        out.append(f'<rect class="{"a" if j == 3 else "b"}" x="{num(px)}" y="{num(top + 13 + j * 11)}" width="{[42, 36, 42, 38, 42, 24][j]}" height="4" rx="1"/>')
    cy, qx = top + 13 + 35, x + w - 78
    out.append(f'<path class="as" d="M{num(px + 44)} {num(cy)}H{num(qx - 8)}"/><path class="as" d="M{num(qx)} {num(cy - 18)}v36"/>')
    for j, bw in enumerate((66, 56, 32)):
        out.append(f'<rect class="b" x="{num(qx + 12)}" y="{num(cy - 15 + j * 13)}" width="{bw}" height="5" rx="1.5"/>')
    return "".join(out)


def dust(d: Doc, x, y, w, h) -> str:
    """Head and shoulders on a dot grid, blowing away to the right."""
    rnd = random.Random(7)
    cx, buckets = x + w * .33, {}
    g = 4.4
    for r in range(int(h / g)):
        for c in range(int(w / g)):
            px, py = x + c * g, y + r * g + 3
            head = ((px - cx) / 27) ** 2 + ((py - y - 57) / 34) ** 2 <= 1
            body = py > y + 99 and ((px - cx) / 70) ** 2 + ((py - y - 168) / 68) ** 2 <= 1
            if not (head or body) or py > y + h:
                continue
            k = max(0.0, (px - cx) / 58) ** 1.25        # 0 left of centre, 1 at the right shoulder
            if rnd.random() < k:                        # this grain has let go
                reach = rnd.random() ** 1.5
                px += 12 + reach * (x + w - px - 14)
                py += -reach * 34 + rnd.uniform(-9, 9)
                s, cls = 2.6 - 1.5 * reach, "pa" if rnd.random() < .28 else "p"
            else:
                s, cls = 3.0, "p"
            if y + 6 < py < y + h:
                buckets.setdefault((cls, round(s * 2) / 2), []).append(f"M{num(px)} {num(py)}h0")
    d.animate("lo", "animation:drift 7s ease-in-out infinite alternate")
    d.keyframes("drift", "to{transform:translate(9px,-7px)}")
    return "".join(f'<path class="{c}{"" if s > 2.95 and c == "p" else " lo"}" stroke-width="{num(s)}" d="{"".join(v)}"/>' for (c, s), v in sorted(buckets.items()))


def registry(d: Doc, x, y, w, h) -> str:
    """Candidate names checked at the registry: taken, taken, free."""
    out = []
    for i, (bw, state) in enumerate(((74, "taken"), (98, "taken"), (62, "free"))):
        ly = y + 54 + i * 34
        free = state == "free"
        out.append(f'<rect class="{"a" if free else "b"}" x="{num(x)}" y="{num(ly - 9)}" width="{bw}" height="10" rx="2"/>')
        out.append(d.mono_text(15, ".com", x + bw + 5, ly, "ac" if free else "em"))
        out.append(d.body_text(14, state, x + w, ly, "ac" if free else "em", "end"))
        if i < 2:
            out.append(f'<path class="ln" d="M{num(x)} {num(ly + 14.5)}h{num(w)}"/>')
    return "".join(out)


ART = {"evidence": evidence, "citation": citation, "dust": dust, "registry": registry}

# where the ember light sits behind each drawing (fraction of the panel)
GLOW = {"evidence": (.42, .5), "citation": (.6, .5), "dust": (.62, .85), "registry": (.2, .95)}
