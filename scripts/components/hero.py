"""Banner: name, statement, and one tick per day of public contributions, drawn as a ruled scale."""
from __future__ import annotations

import datetime as dt

from svgkit import num

from .base import Doc, balanced

#        name statement scale_h
SIZE = {"desktop": (68, 23, 104), "mid": (54, 20, 92), "mobile": (44, 19, 84)}


def days(gh: dict, weeks: int) -> list[tuple[dt.date, int]]:
    out = []
    for w in (gh.get("contributions") or {}).get("weeks", [])[-weeks:]:
        start = dt.date.fromisoformat(w["start"])
        out += [(start + dt.timedelta(days=i), c) for i, c in enumerate(w["days"])]
    return out


def day(d: dt.date) -> str:
    return f"{d.day} {d:%b}"


def caption(gh: dict, weeks: int) -> tuple[str, str]:
    total = (gh.get("signal") or {}).get("contributions_12mo")
    return f"Daily contributions, last {weeks} weeks", f"{total:,} in the last year" if total else ""


def alt(p: dict, gh: dict, cfg: dict) -> str:
    left, right = caption(gh, cfg["hero"]["weeks"])
    tail = f" {left}; {right}." if right and days(gh, 1) else ""
    return f"{p['name']}. {p['statement']}{tail}"


def render(t: dict, p: dict, gh: dict, cfg: dict, tier: str) -> str:
    W = cfg["hero_width"][tier]
    fs, sub, scale_h = SIZE[tier]
    d = Doc(W, t)
    y = 12 + fs * .74
    # optical alignment: pull the H's side bearing back so the name sits on the text's left edge
    d.add(f'<g class="tx">{d.text("display", fs, p["name"], -fs * .06, y, -fs * .022)}</g>')
    y += sub + 20
    for line in balanced(d, "sans", sub, p["statement"].split(" "), " ", W - 8):
        d.add(f'<g class="mu">{d.text("sans", sub, line, 0, y, -.1)}</g>')
        y += sub * 1.4

    data = days(gh, cfg["hero"]["weeks"])
    peak = max((c for _, c in data), default=0)
    if peak:
        base = y + scale_h + 26
        pitch = W / len(data)
        sw = 2 if tier != "mobile" else 1.4
        ticks, zero = [], []
        for i, (_, c) in enumerate(data):
            x = pitch * (i + .5)
            if c:
                ticks.append((x, 5 + (scale_h - 5) * (c / peak) ** .62, c))
            else:
                zero.append(f"M{num(x)} {num(base)}v-3")
        d.add(f'<path class="q" d="{"".join(zero)}"/>')
        top = next(k for k in ticks if k[2] == peak)
        d.add('<g class="sc"><path class="k" d="' + "".join(f"M{num(x)} {num(base)}v-{num(h)}" for x, h, c in ticks if (x, h, c) != top) + '"/>'
              f'<path class="k pk" d="M{num(top[0])} {num(base)}v-{num(top[1])}"/></g>')
        d.animate("sc", f"transform-origin:0 {num(base)}px;animation:up 1.1s cubic-bezier(.16,1,.3,1) backwards")
        d.keyframes("up", "from{transform:scaleY(0)}")
        peak_day = data[[c for _, c in data].index(peak)][0]
        end = top[0] > W * .6
        d.add(d.body_text(13, f"{peak} on {day(peak_day)}", top[0] + (-8 if end else 8), base - scale_h + 10, "ac", "end" if end else "start"))
        d.add(f'<path class="ax" d="M0 {num(base + .5)}H{W}"/>')
        # months sit under the day they start on
        for i, (when, _) in enumerate(data):
            x = pitch * i
            if when.day == 1 and x < W - 30:
                d.add(f'<path class="ax" d="M{num(x + .5)} {num(base)}v7"/>' + d.body_text(13, f"{when:%b}", x + 6, base + 18, "mu"))
        left, right = caption(gh, cfg["hero"]["weeks"])
        y = base + 44
        if tier == "mobile":
            d.add(d.body_text(13, left, 0, y, "mu"))
            y += 20
            d.add(d.body_text(13, right, 0, y, "tx"))
        else:
            d.add(d.body_text(13, left, 0, y, "mu") + d.body_text(13, right, W, y, "tx", "end"))
        d.rule(f".k{{stroke:{t['muted']};stroke-width:{sw}}}.pk{{stroke:{t['accent']}}}.q{{stroke:{t['quiet']};stroke-width:{sw}}}"
               f".ax{{stroke:{t['line']}}}.ac{{fill:{t['accent']}}}")
    d.rule(f".tx{{fill:{t['text']}}}.mu{{fill:{t['muted']}}}")
    return d.render(y + 8, p["name"], alt(p, gh, cfg))
