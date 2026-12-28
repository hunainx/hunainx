"""The two wide ember panels: what I build (four columns) and from idea to live (the workflow)."""
from __future__ import annotations

import math

from svgkit import num

from .base import Doc, wrap


def alt(items: list[dict]) -> str:
    return " ".join(f"{i['title']}: {i['text']}" for i in items)


def _panel(d: Doc, t: dict, W: int, H: float, glows: list[tuple[float, float, float, float]], body: str) -> None:
    d.defs.insert(0, f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>'
                     f'<radialGradient id="gl"><stop offset="0" stop-color="{t["deep"]}" stop-opacity=".62"/><stop offset=".5" stop-color="{t["deep"]}" stop-opacity=".2"/><stop offset="1" stop-color="{t["deep"]}" stop-opacity="0"/></radialGradient>'
                     f'<radialGradient id="core"><stop offset="0" stop-color="#FFF1DE"/><stop offset=".45" stop-color="{t["hot"]}"/><stop offset="1" stop-color="{t["accent"]}"/></radialGradient>'
                     f'<clipPath id="fr"><rect width="{W}" height="{num(H)}" rx="16"/></clipPath>')
    d.add(f'<g clip-path="url(#fr)"><rect width="{W}" height="{num(H)}" fill="url(#bg)"/>'
          + "".join(f'<ellipse cx="{num(x)}" cy="{num(y)}" rx="{num(rx)}" ry="{num(ry)}" fill="url(#gl)"/>' for x, y, rx, ry in glows)
          + body + f'</g><rect class="fr" x=".5" y=".5" width="{W - 1}" height="{num(H - 1)}" rx="15.5"/>')
    d.rule(f".tx{{fill:{t['text']}}}.mu{{fill:{t['muted']}}}.fr{{fill:none;stroke:{t['line']}}}.w{{fill:none;stroke:{t['quiet']};stroke-width:1.5}}"
           f".h{{fill:none;stroke:{t['accent']};stroke-width:1.5}}.hh{{fill:none;stroke:{t['hot']};stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}"
           f".dt{{fill:{t['hot']}}}.co{{fill:url(#core)}}.bx{{fill:{t['bg2']};stroke:{t['muted']};stroke-width:1.5}}.ln{{stroke:{t['line']}}}")


def _travel(d: Doc, cls: str, path: str, dur: float, delay: float, r: float = 2.3) -> str:
    d.animate(cls, f"offset-path:path('{path}');animation:go {dur}s cubic-bezier(.45,0,.55,1) {delay:.1f}s infinite")
    d.keyframes("go", "0%{offset-distance:0%;opacity:0}12%{opacity:1}86%{opacity:1}100%{offset-distance:100%;opacity:0}")
    return f'<circle class="dt {cls}" r="{r}"/>'


def _pulse(d: Doc, cls: str, x: float, y: float, r: float, delay: float = 0) -> str:
    d.animate(cls, f"transform-origin:{num(x)}px {num(y)}px;animation:ping 3.6s ease-out {delay}s infinite")
    d.keyframes("ping", "0%{transform:scale(1);opacity:.8}70%,100%{transform:scale(2.3);opacity:0}")
    return f'<circle class="h {cls}" cx="{num(x)}" cy="{num(y)}" r="{num(r)}"/>'


# ------------------------------------------------------------------ from idea to live

def _blueprint(x: float, y: float) -> str:
    s = 23
    g = "".join(f"M{num(x - s + k)} {num(y - s)}v{2 * s}M{num(x - s)} {num(y - s + k)}h{2 * s}" for k in (11.5, 23, 34.5))
    return (f'<rect class="bx" x="{num(x - s)}" y="{num(y - s)}" width="{2 * s}" height="{2 * s}" rx="5"/><path class="ln" d="{g}"/>'
            f'<path class="hh" d="M{num(x - 13)} {num(y + 11)}V{num(y - 4)}L{num(x)} {num(y - 13)}l13 9V{num(y + 11)}z"/>')


def _gate(d: Doc, x: float, y: float) -> str:
    ticks = "".join(f"M{num(x + 20 * math.cos(a))} {num(y + 20 * math.sin(a))}L{num(x + 26 * math.cos(a))} {num(y + 26 * math.sin(a))}"
                    for a in (k * math.pi / 12 for k in range(24)))
    d.animate("tk", f"transform-origin:{num(x)}px {num(y)}px;animation:turn 24s linear infinite")
    d.keyframes("turn", "to{transform:rotate(360deg)}")
    return (f'<circle class="bx" cx="{num(x)}" cy="{num(y)}" r="30"/><path class="h tk" d="{ticks}"/>'
            f'<path class="hh" d="M{num(x)} {num(y - 12)}c2 6 8 8 8 15a8 8 0 0 1-16 0c0-4 2-5 3-8 2 2 3 2 3 4 2-3 3-7 2-11z"/>')


def _live(d: Doc, x: float, y: float) -> str:
    return _pulse(d, "p1", x, y, 19) + _pulse(d, "p2", x, y, 19, 1.8) + f'<circle class="h" cx="{num(x)}" cy="{num(y)}" r="25" stroke-opacity=".45"/><circle class="co" cx="{num(x)}" cy="{num(y)}" r="16"/>'


def workflow(t: dict, items: list[dict], W: int, tier: str) -> str:
    return _flow_down(t, items, W) if tier == "mobile" else _flow_across(t, items, W, tier)


def _flow_across(t: dict, items: list[dict], W: int, tier: str) -> str:
    d = Doc(W, t)
    wide = tier == "desktop"
    pad = 30 if wide else 18
    col = (W - 2 * pad) / 5
    cx = [pad + col * (i + .5) for i in range(5)]
    y, bulge = 150, 66
    out = [f'<path class="w" d="M{num(cx[0] + 16)} {y}H{num(cx[1] - 24)}M{num(cx[3] + 31)} {y}H{num(cx[4] - 26)}"/>']
    # the swarm: one line in, many strands, one line out
    a, b, m = cx[1] + 24, cx[3] - 31, (cx[1] + cx[3]) / 2
    n = 9
    for k in range(n):
        off = (k - (n - 1) / 2) / ((n - 1) / 2) * bulge
        p = f"M{num(a)} {y}C{num(a + 38)} {y} {num(m - 62)} {num(y + off)} {num(m)} {num(y + off)}S{num(b - 38)} {y} {num(b)} {y}"
        out.append(f'<path class="{"h" if k % 2 else "w"}" stroke-opacity="{".55" if k % 2 else "1"}" d="{p}"/>'
                   f'<circle class="dt" cx="{num(m)}" cy="{num(y + off)}" r="{3.4 if k % 2 else 2.6}"/>')
        out.append(_travel(d, f"s{k}", p, [3.1, 4.3, 3.7, 4.9, 3.3, 4.1, 3.5, 4.7, 3.9][k], -k * .83))
    # what breaks goes back to the blueprint
    back = f"M{num(cx[3])} {y - 32}C{num(cx[3])} {y - 118} {num(cx[1])} {y - 118} {num(cx[1])} {y - 27}"
    out.append(f'<path class="h" stroke-dasharray="3 5" stroke-opacity=".7" d="{back}"/><path class="hh" stroke-width="1.5" d="M{num(cx[1] - 4.5)} {y - 34}l4.5 6 4.5-6"/>')
    out.append(_travel(d, "bk", back, 6.4, 1))
    out.append(_travel(d, "e0", f"M{num(cx[0] + 16)} {y}H{num(cx[1] - 24)}", 2.6, 0) + _travel(d, "e3", f"M{num(cx[3] + 31)} {y}H{num(cx[4] - 26)}", 2.6, 1.2))
    out.append(_pulse(d, "p0", cx[0], y, 8) + f'<circle class="co" cx="{num(cx[0])}" cy="{y}" r="6.5"/>')
    out += [_blueprint(cx[1], y), _gate(d, cx[3], y), _live(d, cx[4], y)]
    ty, bottom = y + bulge + 46, 0.0
    for i, it in enumerate(items):
        out.append(f'<g class="tx">{d.text("display", 18 if wide else 16, it["title"], cx[i], ty, -.15, "middle")}</g>')
        yy = ty + 8
        for line in wrap(d, "sans", 13.5 if wide else 13, it["text"], col - 14):
            yy += 19
            out.append(d.body_text(13.5 if wide else 13, line, cx[i], yy, "mu", "middle"))
        bottom = max(bottom, yy)
    H = bottom + 32
    _panel(d, t, W, H, [(m, y, W * .32, 150), (cx[4], y, 120, 110)], "".join(out))
    return d.render(H, "From idea to live", alt(items))


def _flow_down(t: dict, items: list[dict], W: int) -> str:
    d = Doc(W, t)
    x, tx = 62, 122
    ys, y, texts = [], 58.0, []
    for i, it in enumerate(items):
        ys.append(y)
        lines = wrap(d, "sans", 14, it["text"], W - tx - 22)
        top = y - (len(lines) * 20 + 4) / 2 + 4
        texts.append(f'<g class="tx">{d.text("display", 18, it["title"], tx, top, -.15)}</g>'
                     + "".join(d.body_text(14, ln, tx, top + 23 + k * 20, "mu") for k, ln in enumerate(lines)))
        y += 124
    out = [f'<path class="w" d="M{x} {ys[0] + 14}V{ys[1] - 24}M{x} {ys[3] + 31}V{ys[4] - 26}"/>']
    a, b, m = ys[1] + 24, ys[3] - 31, ys[2]
    for k in range(7):
        off = (k - 3) / 3 * 40
        p = f"M{x} {num(a)}C{x} {num(a + 34)} {num(x + off)} {num(m - 50)} {num(x + off)} {num(m)}S{x} {num(b - 34)} {x} {num(b)}"
        out.append(f'<path class="{"h" if k % 2 else "w"}" stroke-opacity="{".55" if k % 2 else "1"}" d="{p}"/><circle class="dt" cx="{num(x + off)}" cy="{num(m)}" r="2.8"/>'
                   + _travel(d, f"s{k}", p, [3.1, 4.3, 3.7, 4.9, 3.3, 4.1, 3.5][k], -k * .83))
    out.append(_pulse(d, "p0", x, ys[0], 8) + f'<circle class="co" cx="{x}" cy="{num(ys[0])}" r="6.5"/>')
    out += [_blueprint(x, ys[1]), _gate(d, x, ys[3]), _live(d, x, ys[4])]
    H = ys[4] + 62
    _panel(d, t, W, H, [(x, m, 150, 190), (x, ys[4], 110, 100)], "".join(out + texts))
    return d.render(H, "From idea to live", alt(items))


# ------------------------------------------------------------------ what I build

def _minds(d: Doc, x, y) -> str:
    pts = [(0, 26), (22, 6), (26, 44), (52, 24), (74, 4), (78, 42), (102, 22)]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (1, 4), (3, 4), (3, 5), (2, 5), (4, 6), (5, 6)]
    e = "".join(f"M{num(x + pts[a][0])} {num(y + pts[a][1])}L{num(x + pts[b][0])} {num(y + pts[b][1])}" for a, b in edges)
    hot = "M" + "L".join(f"{num(x + pts[i][0])} {num(y + pts[i][1])}" for i in (0, 1, 3, 5, 6))
    return (f'<path class="w" d="{e}"/><path class="hh" d="{hot}"/>' + "".join(f'<circle class="bx" cx="{num(x + a)}" cy="{num(y + b)}" r="4"/>' for a, b in pts)
            + f'<circle class="co" cx="{num(x + 102)}" cy="{num(y + 22)}" r="7"/>' + _travel(d, "m0", hot, 3.8, 0, 2.6))


def _motion(d: Doc, x, y) -> str:
    out = []
    for k in range(5):
        amp = 23 - k * 5
        p = f"M{num(x)} {num(y + 25)}" + "".join(f"q13 {num((-1) ** j * amp * 1.5)} 26 0" for j in range(4))
        out.append(f'<path class="{"hh" if k == 0 else "h" if k == 1 else "w"}" d="{p}"/>')
        if k == 0:
            out.append(_travel(d, "w0", p, 4.2, 0, 3.4))
    return "".join(out)


def _bedrock(d: Doc, x, y) -> str:
    out = []
    for k in range(4):
        cy = y + 42 - k * 11
        top = k == 3
        out.append(f'<path class="{"slab" if top else "bx"}" d="M{num(x + 50)} {num(cy - 14)}l46 14-46 14-46-14z"/>')
    d.rule(".slab{fill:url(#core)}")
    d.animate("slab", "animation:hover 4.6s ease-in-out infinite alternate")
    d.keyframes("hover", "to{transform:translateY(-5px)}")
    return "".join(out)


def _launch(d: Doc, x, y) -> str:
    arc = f"M{num(x)} {num(y + 50)}C{num(x + 34)} {num(y + 50)} {num(x + 70)} {num(y + 38)} {num(x + 94)} {num(y + 6)}"
    bars = "".join(f"M{num(x + 6 + k * 17)} {num(y + 52)}v-{h}" for k, h in enumerate((4, 7, 12, 19, 29)))
    return (f'<path class="w" stroke-width="6" d="{bars}"/><path class="hh" d="{arc}"/>' + _pulse(d, "l1", x + 94, y + 6, 7)
            + f'<circle class="co" cx="{num(x + 94)}" cy="{num(y + 6)}" r="7"/>' + _travel(d, "l0", arc, 3.4, .5, 2.6))


ART = {"minds": _minds, "motion": _motion, "bedrock": _bedrock, "launch": _launch}


def craft(t: dict, items: list[dict], W: int, tier: str) -> str:
    d = Doc(W, t)
    cols = 4 if tier == "desktop" else 2 if tier == "mid" else 1
    cw = W / cols
    pad = 28 if tier == "desktop" else 30
    fs = 14
    lines = [wrap(d, "sans", fs, it["text"], (cw - 2 * pad + 8) if cols > 1 else W - 190) for it in items]
    out, glows, y = [], [], 0.0
    if cols == 1:  # phone: drawing on the left, words on the right
        rh = 116
        for i, it in enumerate(items):
            cy = i * rh
            out.append(f'<g transform="translate(26 {num(cy + 34)}) scale(.86)">{ART[it["art"]](d, 0, 0)}</g>')
            ty = cy + 58 - len(lines[i]) * 10 + 5
            out.append(f'<g class="tx">{d.text("display", 18, it["title"], 150, ty, -.15)}</g>' + "".join(d.body_text(fs, ln, 150, ty + 22 + k * 20, "mu") for k, ln in enumerate(lines[i])))
            if i:
                out.append(f'<path class="ln" d="M26 {num(cy + .5)}H{W - 26}"/>')
        H = rh * len(items)
        glows = [(70, H * .2, 150, 130), (70, H * .8, 150, 130)]
    else:
        rh = 140 + max(len(x) for x in lines) * 20 + 22
        for i, it in enumerate(items):
            c, r = i % cols, i // cols
            x, cy = c * cw, r * rh
            out.append(ART[it["art"]](d, x + pad, cy + 38))
            glows.append((x + pad + 56, cy + 66, 130, 95))
            out.append(f'<g class="tx">{d.text("display", 19, it["title"], x + pad, cy + 130, -.2)}</g>')
            out += [d.body_text(fs, ln, x + pad, cy + 154 + k * 20, "mu") for k, ln in enumerate(lines[i])]
            if c:
                out.append(f'<path class="ln" d="M{num(x + .5)} {num(cy + 26)}V{num(cy + rh - 26)}"/>')
            if r and not c:
                out.append(f'<path class="ln" d="M{pad} {num(cy + .5)}H{num(W - pad)}"/>')
        H = rh * ((len(items) + cols - 1) // cols)
    _panel(d, t, W, H, glows, "".join(out))
    return d.render(H, "What I build", alt(items))
