"""Edit > Rotate: 90 and 180 degrees turn a symbol on the spot; several objects turn about their middle."""
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.ui.app as A
import relaycad.common.i18n as i18n
from relaycad.model.core import BlockReferenz, Linie, Verbindungspunkt

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


app = types.SimpleNamespace(_op=None, auswahl=[], _ctx=lambda: ("modell", None), _snapshot=lambda: None,
                            _clear_temp=lambda: None, redraw=lambda: None,
                            status=types.SimpleNamespace(set=lambda t: None))
app._dreh_auswahl = lambda: A.CadApp._dreh_auswahl(app)
drehen = lambda grad: A.CadApp.auswahl_drehen(app, grad)

pin = Verbindungspunkt(0.0, 10.0, "P", 2.0, 0.0, "Arial", tag="VP1", prompt="Pin 1", wert="P", sichtbar=True,
                       layer="0", farbe="#c29bff", eig_farbe=False, staerke=0.25, radius=0.5)
ref = BlockReferenz(50.0, 40.0, "X", [pin])
app.auswahl = [ref]
drehen(90)
check((ref.x, ref.y) == (50.0, 40.0) and abs(ref.winkel % 360 - 270) < 1e-6 or abs(ref.winkel % 360 - 90) < 1e-6,
      "90 degrees, on the spot: %s" % ref.winkel)
drehen(180)
check((round(ref.x, 6), round(ref.y, 6)) == (50.0, 40.0), "180 degrees, on the spot")

a, b = Linie(0.0, 0.0, 10.0, 0.0), Linie(0.0, 10.0, 10.0, 10.0)
app.auswahl = [a, b]
drehen(90)
ecken = sorted((round(x, 3), round(y, 3)) for l in (a, b) for x, y in ((l.x1, l.y1), (l.x2, l.y2)))
check(ecken == [(0.0, 0.0), (0.0, 10.0), (10.0, 0.0), (10.0, 10.0)] and abs(a.x1 - a.x2) < 1e-6,
      "two lines turn about their common middle: %s" % ecken)

for sprache in ("de", "en", "es", "fr"):
    for k in ("drehen", "drehen_90", "drehen_180", "drehen_x", "drehen_basis"):
        check("menu.bearbeiten." + k in i18n.TEXTE[sprache], sprache + " " + k)
print("OK     test_drehen_menue - OK (%d Pruefungen)" % ok)
