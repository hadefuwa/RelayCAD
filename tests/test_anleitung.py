# -*- coding: utf-8 -*-
"""Tests: in-program user guide (Help > User guide): the English guide is found, is split into
chapters and is never empty; the plain-text conversion leaves no markup."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.ui import anleitung as A
from relaycad.common import i18n

ok = 0


def check(b, msg):
    global ok
    if not b:
        print("FEHLER:", msg)
        sys.exit(1)
    ok += 1


t = A.lesen()
check(t and len(t) > 50000, f"guide present and complete ({len(t or '')} characters)")
ab = A.abschnitte(t)
check(all(z for _n, z in ab), "no empty chapters")
voll = "\n".join("\n".join(z) for _n, z in ab)
check("**" not in voll and "](" not in voll and "```" not in voll, "no markdown left")
for nr in ("1.", "12.", "13.", "14."):
    check(any(n.startswith(nr) for n, _z in ab), f"chapter {nr}")
check(not any(n.lower() == "contents" for n, _z in ab), "table of contents left out")

z = A.klartext(["| A | B |", "|---|---|", "| **x** | `y` |", "", "Text with [link](http://x) and *italic*",
                "continued", "- Point", "  more", "### Title"])
check(z[1] == "• x  -  `y`", "table row")
check("Text with link and italic continued" in z, "paragraph joined, markup removed")
check("• Point more" in z, "list point with continuation line")
check(any(s.startswith("▸ TITLE") for s in z), "sub-heading")

for k in ("menu.hilfe.anleitung", "hilfe.anl.titel", "hilfe.anl.hinweis", "hilfe.anl.fehlt"):
    for sp in ("de", "en", "es", "fr"):
        check(k in i18n.TEXTE[sp], f"i18n {k} {sp}")
print(f"OK ({ok} checks)")
