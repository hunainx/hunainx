"""Draw the "Live" cards from the screenshots in media/src/. Run by hand after changing a live entry:

  pip install playwright pillow && python scripts/live_cards.py      (needs Google Chrome)
"""
from __future__ import annotations

import io

import yaml
from PIL import Image
from playwright.sync_api import sync_playwright

from svgkit import ROOT, esc

CSS = """@font-face{font-family:D;src:url(%(f)s/InterDisplay-SemiBold.ttf)}@font-face{font-family:S;src:url(%(f)s/Inter-Regular.ttf)}
*{box-sizing:border-box;margin:0}body{background:transparent;width:max-content}
.o{padding:%(pad)s}.c{width:%(w)spx;border:1px solid %(line)s;border-radius:12px;overflow:hidden;background:%(surface)s}
.i{height:%(ih)spx;background:url(%(img)s) top/cover;border-bottom:1px solid %(line)s}
.t{padding:18px 20px 20px;position:relative}h3{font:19px/1.3 D;letter-spacing:-.15px;color:%(text)s}p{font:15px/22px S;color:%(muted)s;margin-top:5px}
.u{font:13px/20px S;color:%(accent)s;%(upos)s}"""


def main() -> None:
    p = yaml.safe_load((ROOT / "data" / "profile.yml").read_text(encoding="utf-8"))
    cfg = yaml.safe_load((ROOT / "data" / "config.yml").read_text(encoding="utf-8"))
    tmp = ROOT / "media" / "_card.html"
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        page = b.new_page(device_scale_factor=2)
        col = 0
        for r in p["live"]:
            wide = bool(r.get("wide"))
            for tier in ("desktop", "mobile"):
                full = cfg["hero_width"]["desktop"] if wide else cfg["card_width"]["desktop"]
                w = 360 if tier == "mobile" else full if wide else full - 8
                pad = "0 0 16px" if wide or tier == "mobile" else ("0 0 16px 8px" if col % 2 else "0 8px 16px 0")
                for mode, t in cfg["tokens"].items():
                    one_line = wide and tier == "desktop"
                    css = CSS % {**t, "f": (ROOT / "fonts").as_uri(), "img": (ROOT / "media" / "src" / f"{r['id']}.webp").as_uri(), "w": w, "pad": pad,
                                 "ih": 436 if one_line else round(w * (.52 if wide else .6)),
                                 "upos": "position:absolute;right:20px;top:20px" if one_line else "margin-top:10px"}
                    tmp.write_text(f'<meta charset="utf-8"><style>{css}</style><div class="o"><div class="c"><div class="i"></div><div class="t"><h3>{esc(r["name"])}</h3>'
                                   f'<p>{esc(r["text"])}</p><div class="u">{esc(r["url"].split("//")[1])}</div></div></div></div>', encoding="utf-8")
                    page.goto(tmp.as_uri())
                    page.evaluate("document.fonts.ready")
                    png = page.locator(".o").screenshot(omit_background=True)
                    Image.open(io.BytesIO(png)).save(ROOT / "media" / f"{r['id']}-{tier}-{mode}.webp", quality=88, method=6)
            col += 0 if wide else 1
        b.close()
    tmp.unlink()


if __name__ == "__main__":
    main()
