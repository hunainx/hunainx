"""Banner: name and statement over a bed of embers. Each spike is one day of public contributions."""
from __future__ import annotations

import datetime as dt
import random

from svgkit import num

from .base import Doc, balanced

#          pad name statement range scale_h
SIZE = {"desktop": (44, 76, 27, 17, 132), "mid": (34, 58, 23, 16, 112), "mobile": (24, 45, 22, 15, 96)}


def days(gh: dict, weeks: int) -> list[tuple[dt.date, int]]:
    out = []
    for w in (gh.get("contributions") or {}).get("weeks", [])[-weeks:]:
        start = dt.date.fromisoformat(w["start"])
        out += [(start + dt.timedelta(days=i), c) for i, c in enumerate(w["days"])]
    return out


def caption(gh: dict, weeks: int) -> tuple[str, str]:
    total = (gh.get("signal") or {}).get("contributions_12mo")
    return f"{weeks} weeks of shipping", f"{total:,} contributions in the last year" if total else ""


def alt(p: dict, gh: dict, cfg: dict) -> str:
    _, right = caption(gh, cfg["hero"]["weeks"])
    tail = f" Chart of daily GitHub contributions over {cfg['hero']['weeks']} weeks; {right}." if right and days(gh, 1) else ""
    return f"{p['name']}. {p['statement']} {p['range']}{tail}"


def render(t: dict, p: dict, gh: dict, cfg: dict, tier: str) -> str:
    W = cfg["hero_width"][tier]
    pad, fs, sub, rs, scale_h = SIZE[tier]
    d = Doc(W, t)
    y = pad + 6 + fs * .74
    text = [f'<g class="tx">{d.text("display", fs, p["name"], pad - fs * .06, y, -fs * .024)}</g>']
    y += sub + 24
    for line in balanced(d, "display", sub, p["statement"].split(" "), " ", W - 2 * pad):
        text.append(f'<g class="st">{d.text("display", sub, line, pad - 1, y, -sub * .01)}</g>')
        y += sub * 1.3
    y += 4
    for line in balanced(d, "sans", rs, p["range"].split(" "), " ", W - 2 * pad):
        text.append(f'<g class="mu">{d.text("sans", rs, line, pad, y)}</g>')
        y += rs * 1.45

    data = days(gh, cfg["hero"]["weeks"])
    peak = max((c for _, c in data), default=0)
    base = y + scale_h + 14
    H = base + 58 if peak else y + pad
    chart = []
    if peak:
        pitch = (W - 2 * pad) / len(data)
        sw = min(3.0, pitch * .55)
        tops, spikes, ash = [], [], []
        for i, (_, c) in enumerate(data):
            x = pad + pitch * (i + .5)
            if c:
                h = 5 + (scale_h - 5) * (c / peak) ** .62
                spikes.append(f"M{num(x)} {num(base)}v-{num(h)}")
                tops.append((x, base - h, c))
            else:
                ash.append(f"M{num(x)} {num(base)}v-2.5")
        d.defs.append(f'<linearGradient id="fire" gradientUnits="userSpaceOnUse" x1="0" y1="{num(base - scale_h)}" x2="0" y2="{num(base)}">'
                      f'<stop offset="0" stop-color="#FFE3C2"/><stop offset=".3" stop-color="{t["hot"]}"/><stop offset=".62" stop-color="{t["accent"]}"/>'
                      f'<stop offset="1" stop-color="{t["deep"]}"/></linearGradient>'
                      f'<linearGradient id="refl" gradientUnits="userSpaceOnUse" x1="0" y1="{num(base)}" x2="0" y2="{num(base + 40)}">'
                      f'<stop offset="0" stop-color="{t["accent"]}" stop-opacity=".34"/><stop offset="1" stop-color="{t["deep"]}" stop-opacity="0"/></linearGradient>')
        path = "".join(spikes)
        refl = "".join(f"M{num(x)} {num(base + 3)}v{num(min(40, (base - ty) * .34))}" for x, ty, _ in tops)
        chart.append(f'<path class="q" d="{"".join(ash)}"/><path stroke="url(#refl)" stroke-width="{num(sw)}" d="{refl}"/>'
                     f'<path class="sc" stroke="url(#fire)" stroke-width="{num(sw)}" stroke-linecap="round" d="{path}"/>')
        d.animate("sc", f"transform-origin:0 {num(base)}px;animation:up 1.3s cubic-bezier(.16,1,.3,1) backwards")
        d.keyframes("up", "from{transform:scaleY(0)}")
        # sparks lift off the tallest days, in three drifting groups
        rnd, groups = random.Random(11), [[], [], []]
        high = sorted(tops, key=lambda k: -k[2])[:34]
        for n, (x, ty, _) in enumerate(high):
            rise = rnd.random() ** 1.6
            sx, sy = x + rnd.uniform(-14, 22), ty - 8 - rise * 74
            if pad < sx < W - pad:
                groups[n % 3].append(f'<circle cx="{num(sx)}" cy="{num(sy)}" r="{num(1.7 - rise * .9)}" fill-opacity="{num(1 - rise * .6)}"/>')
        for n, g in enumerate(groups):
            chart.append(f'<g class="sp s{n}">{"".join(g)}</g>')
            d.animate(f"s{n}", f"animation:lift {[6.5, 8.3, 7.1][n]}s ease-in-out {-n * 2.3:.1f}s infinite")
        d.keyframes("lift", "0%{transform:translate(0,14px);opacity:0}30%{opacity:1}100%{transform:translate(9px,-26px);opacity:0}")
        left, right = caption(gh, cfg["hero"]["weeks"])
        cy = base + 34
        chart.append(d.body_text(13, left, pad, cy, "mu"))
        if tier == "mobile":
            chart.append(d.body_text(13, right, pad, cy + 19, "tx"))
            H += 16
        else:
            chart.append(d.body_text(13, right, W - pad, cy, "tx", "end"))

    d.defs.insert(0, f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>'
                     f'<radialGradient id="glow"><stop offset="0" stop-color="{t["deep"]}" stop-opacity=".7"/><stop offset=".45" stop-color="{t["deep"]}" stop-opacity=".25"/><stop offset="1" stop-color="{t["deep"]}" stop-opacity="0"/></radialGradient>'
                     f'<clipPath id="fr"><rect width="{W}" height="{num(H)}" rx="16"/></clipPath>')
    d.add(f'<g clip-path="url(#fr)"><rect width="{W}" height="{num(H)}" fill="url(#bg)"/>'
          f'<ellipse class="gw" cx="{num(W * .56)}" cy="{num(base + 6)}" rx="{num(W * .62)}" ry="{num(scale_h * 1.45)}" fill="url(#glow)"/>'
          + "".join(chart) + "".join(text) + "</g>"
          f'<rect class="fr" x=".5" y=".5" width="{W - 1}" height="{num(H - 1)}" rx="15.5"/>')
    d.animate("gw", "animation:breathe 9s ease-in-out infinite alternate")
    d.keyframes("breathe", "from{opacity:.72}to{opacity:1}")
    d.rule(f".tx{{fill:{t['text']}}}.st{{fill:{t['hot']}}}.mu{{fill:{t['muted']}}}.q{{stroke:{t['quiet']};stroke-width:2}}"
           f".sp{{fill:{t['hot']}}}.fr{{fill:none;stroke:{t['line']}}}")
    return d.render(H, p["name"], alt(p, gh, cfg))
