"""Generates the RelayCAD Windows installer images (Inno Setup) into installer/.

Run:  python relaycad_skin/make_installer_images.py
Same sizes as upstream's tools/make_installer_images.py (Windows scaling 100 % ... 250 %):
  wizard_large_<w>.bmp - welcome / finish page, tall panel on the left
  wizard_small_<w>.bmp - header image of the inner pages
Upstream's installer/ images (with the mascot) are left untouched.
"""
import os

from PIL import Image, ImageDraw

from make_assets import HIER, _font, logo
from palette import BRAND_BLUE, CHROME, NAME_AKZENT, NAME_HAUPT

ZIEL = os.path.join(HIER, "installer")

GROSS = [(164, 314), (192, 386), (246, 459), (328, 604), (410, 797)]
KLEIN = [(55, 55), (64, 68), (83, 80), (110, 106), (138, 140)]

PANEL = CHROME["bg_mittel"]       # #2d2d2d, like the app's toolbars
LINIE = CHROME["rand"]


def _wortmarke(d, x_mitte, y, groesse):
    f1 = _font("segoeuisl.ttf", groesse)
    f2 = _font("segoeuib.ttf", groesse)
    b1 = d.textlength(NAME_HAUPT, font=f1)
    b2 = d.textlength(NAME_AKZENT, font=f2)
    x = x_mitte - (b1 + b2) / 2
    d.text((x, y), NAME_HAUPT, font=f1, fill="#f0f0f0", anchor="ls")
    d.text((x + b1, y), NAME_AKZENT, font=f2, fill=BRAND_BLUE, anchor="ls")


def gross(w, h):
    """Charcoal panel: logo tile, wordmark, tagline, a thin schematic rail at the foot."""
    s = 3                                       # supersampling for crisp lines/text
    W, H = w * s, h * s
    f = W / 164.0
    bild = Image.new("RGB", (W, H), PANEL)
    d = ImageDraw.Draw(bild)
    kachel = round(72 * f)
    kx, ky = (W - kachel) // 2, round(64 * f)
    bild.paste(logo(kachel).convert("RGB"), (kx, ky))
    y = ky + kachel + round(44 * f)
    _wortmarke(d, W / 2, y, round(27 * f))
    d.text((W / 2, y + round(22 * f)), "Electrical CAD", font=_font("segoeui.ttf", round(11 * f)),
           fill=CHROME["text_dim"], anchor="ms")
    # foot: a single orthogonal "wire" with two terminals - quiet engineering motif
    yl = H - round(40 * f)
    x0, x1 = round(22 * f), W - round(22 * f)
    lw = max(1, round(1.2 * f))
    d.line([(x0, yl), (x1, yl)], fill=LINIE, width=lw)
    r = round(2.6 * f)
    for x in (x0, x1):
        d.ellipse([x - r, yl - r, x + r, yl + r], outline=BRAND_BLUE, width=lw, fill=PANEL)
    return bild.resize((w, h), Image.LANCZOS)


def klein(w, h):
    """Logo tile on white (the inner pages' header is white in Inno's modern style)."""
    bild = Image.new("RGB", (w, h), "#ffffff")
    n = round(min(w, h) * 0.82)
    bild.paste(logo(n).convert("RGB"), ((w - n) // 2, (h - n) // 2))
    return bild


def main():
    os.makedirs(ZIEL, exist_ok=True)
    for w, h in GROSS:
        gross(w, h).save(os.path.join(ZIEL, f"wizard_large_{w}.bmp"), "BMP")
    for w, h in KLEIN:
        klein(w, h).save(os.path.join(ZIEL, f"wizard_small_{w}.bmp"), "BMP")
    print("written to", ZIEL)


if __name__ == "__main__":
    main()
