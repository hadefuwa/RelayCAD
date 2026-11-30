"""Generates the RelayCAD logo, window icon and About banner into assets/.

Run once after changing the brand colours:  python relaycad_skin/make_assets.py
Needs Pillow and the Segoe UI fonts (Windows); the PNG/ICO outputs are committed.
"""
import os

from PIL import Image, ImageDraw, ImageFont

from palette import BRAND_BLUE, NAME_HAUPT, NAME_AKZENT

HIER = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HIER, "assets")
FONTS = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")


def _font(datei, groesse):
    return ImageFont.truetype(os.path.join(FONTS, datei), groesse)


def logo(groesse=512):
    """Square tile with a normally-open relay contact (IEC style) in white."""
    s = 4                                   # supersampling
    n = groesse * s
    img = Image.new("RGBA", (n, n), BRAND_BLUE)
    d = ImageDraw.Draw(img)
    w = round(n * 0.07)                     # stroke width
    cx = n * 0.40
    top, bot = n * 0.16, n * 0.84
    k1, k2 = n * 0.38, n * 0.62             # contact gap
    weiss = "#ffffff"
    d.line([(cx, top), (cx, k1)], fill=weiss, width=w)
    d.line([(cx, k2), (cx, bot)], fill=weiss, width=w)
    d.line([(cx - n * 0.07, k1), (cx + n * 0.07, k1)], fill=weiss, width=w)  # fixed contact
    d.line([(cx, k2), (cx + n * 0.24, k1 - n * 0.04)], fill=weiss, width=w)  # blade
    r = w * 0.9                             # terminals
    for y in (top, bot):
        d.ellipse([cx - r, y - r, cx + r, y + r], fill=weiss)
    # coil link (dashed actuator line) - reads as "relay", not just "switch"
    y = (k1 + k2) / 2
    x = cx + n * 0.17
    while x < n * 0.84:
        d.line([(x, y), (min(x + n * 0.05, n * 0.84), y)], fill=weiss, width=round(w * 0.6))
        x += n * 0.09
    return img.resize((groesse, groesse), Image.LANCZOS)


def banner(textfarbe, breite=1600, hoehe=320):
    """Wordmark: '<Relay>' in `textfarbe' + 'CAD' in the brand blue (the About window
    shows the logo tile next to it already)."""
    img = Image.new("RGBA", (breite, hoehe), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f1 = _font("segoeuisl.ttf", round(hoehe * 0.62))
    f2 = _font("segoeuib.ttf", round(hoehe * 0.62))
    x = 0
    y = hoehe / 2
    d.text((x, y), NAME_HAUPT, font=f1, fill=textfarbe, anchor="lm")
    x += d.textlength(NAME_HAUPT, font=f1) + round(hoehe * 0.02)
    d.text((x, y), NAME_AKZENT, font=f2, fill=BRAND_BLUE, anchor="lm")
    x += d.textlength(NAME_AKZENT, font=f2)
    return img.crop((0, 0, round(x) + 8, hoehe))


def main():
    os.makedirs(ASSETS, exist_ok=True)
    lg = logo(512)
    lg.save(os.path.join(ASSETS, "RelayCAD.png"))
    lg.save(os.path.join(ASSETS, "RelayCAD.ico"),
            sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    banner("#f0f0f0").save(os.path.join(ASSETS, "RelayCAD_Banner.png"))        # dark UI
    banner("#1a1a1a").save(os.path.join(ASSETS, "RelayCAD_Banner_hell.png"))   # light UI
    print("written to", ASSETS)


if __name__ == "__main__":
    main()
