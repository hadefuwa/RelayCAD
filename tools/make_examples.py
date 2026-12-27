"""Builds the example projects under examples/projects with the program itself (in a window that stays hidden,
with an empty user profile), then checks each one. Run from the repository root:

    python tools/make_examples.py
"""
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
profil = tempfile.mkdtemp(prefix="rc_profil_")
for k in ("USERPROFILE", "HOME", "APPDATA", "LOCALAPPDATA"):
    os.environ[k] = profil
os.environ["KCFG_GRAPHICS_WINDOW_STATE"] = "hidden"
os.chdir(ROOT)
sys.path.insert(0, ROOT)
from relaycad.ui.kt import oberflaeche_waehlen                     # noqa: E402
oberflaeche_waehlen()
import relaycad_skin                                                # noqa: E402
relaycad_skin.anwenden()
import tkinter as tk                                                # noqa: E402
from relaycad import automation, cli                                # noqa: E402
from relaycad.common import i18n                                    # noqa: E402
from relaycad.electrical import verlegen                            # noqa: E402
from relaycad.model.core import E_LINES, Leitung                             # noqa: E402
from relaycad.ui import app as A                                    # noqa: E402

ZIEL = os.path.join(ROOT, "examples", "projects")
SW, SCH, SPULE = "02 Contacts and switches/", "03 Protection/", "04 Coils and actuators/"


class Plan:
    def __init__(self, br):
        self.br, self.a, self.pins = br, br.app, {}

    def teil(self, schluessel, symbol, ind, x, y, anschluesse=()):
        """anschluesse: other terminal numbers for a second contact of the same contactor, e.g. ("23", "24")."""
        werte = dict({"IND": ind}, **{"VP%d" % (i + 1): n for i, n in enumerate(anschluesse)})
        r = self.br.place_symbol({"name": symbol, "x": x, "y": y, "values": werte})
        p = sorted(r["pins"], key=lambda q: -q["y"])
        self.pins[schluessel] = ((p[0]["x"], p[0]["y"]), (p[-1]["x"], p[-1]["y"]))

    def netz(self, name, x, y, oben):
        """A supply arrow from outside the project: its connection point is the end towards the circuit."""
        vorher = len(self.a._ziel_liste())
        self.br.draw_cross_reference({"x": x, "y": y, "text": name, "direction": "down", "incoming": oben,
                                      "external": True})
        from relaycad.electrical.logic import anschlusspunkte
        p = sorted(anschlusspunkte(self.a._ziel_liste()[vorher:]), key=lambda q: q.y)
        q = p[0] if oben else p[-1]
        self.pins[name] = ((q.x, q.y), (q.x, q.y))

    def draht(self, a, b):
        """a, b: 'key+' (upper connection), 'key-' (lower one) or a point (x, y) on a wire already drawn."""
        punkt = lambda s: s if isinstance(s, tuple) else self.pins[s[:-1]][0 if s[-1] == "+" else 1]
        daten = self.a._layer_daten_fuer(E_LINES)
        daten["staerke"] = None
        verlegen.verlegen(self.a._ziel_liste(), punkt(a), punkt(b), raster=5.0, **daten)

    def zweig(self, pin, hoehe, x):
        """From the connection `pin` straight up / down to `hoehe`, then across to the wire at x, which gets a
        junction with a dot there."""
        von = self.pins[pin[:-1]][0 if pin[-1] == "+" else 1]
        liste = self.a._ziel_liste()
        ziel = (float(x), float(hoehe))
        stamm = next((w for w in liste if isinstance(w, Leitung) and verlegen._auf(*ziel, (w.x1, w.y1, w.x2, w.y2)) == "innen"),
                     None)
        daten = self.a._layer_daten_fuer(E_LINES)
        daten["staerke"] = None
        if stamm is None:
            raise ValueError("no wire to join at %s" % (ziel,))
        if von[0] == x:                                  # straight down / up onto a horizontal wire
            richtung = 90 if von[1] > hoehe else 270
        else:
            richtung = 0 if von[0] > x else 180
        verlegen._abzweig(liste, ziel, "leitung", stamm, richtung, daten)
        punkte = [von, (von[0], ziel[1]), ziel]
        for a, b in zip(punkte, punkte[1:]):
            if a != b:
                liste.append(Leitung(a[0], a[1], b[0], b[1], **daten))

    def hoehe(self, a, b):
        """Halfway between two connections that have a straight wire between them."""
        punkt = lambda s: self.pins[s[:-1]][0 if s[-1] == "+" else 1]
        return round((punkt(a)[1] + punkt(b)[1]) / 2.0 / 2.5) * 2.5


def lampe(p):
    p.netz("L1", 80, 190, True)
    p.netz("N", 80, 40, False)
    p.teil("F1", SCH + "Circuit breaker 1-pole", "-F1", 80, 155)
    p.teil("S1", SW + "NO push-button switch", "-S1", 80, 120)
    p.teil("H1", SPULE + "Indicator Lamp", "-H1", 80, 80)
    for a, b in (("L1-", "F1+"), ("F1-", "S1+"), ("S1-", "H1+"), ("H1-", "N+")):
        p.draht(a, b)


def startstopp(p):
    p.netz("L1", 80, 195, True)
    p.netz("N", 80, 30, False)
    p.teil("F1", SCH + "Circuit breaker 1-pole", "-F1", 80, 165)
    p.teil("S0", SW + "NC  push-button switch", "-S0", 80, 135)
    p.teil("S1", SW + "NO push-button switch", "-S1", 80, 105)
    p.teil("K1a", SW + "NO contact", "-K1", 120, 105)
    p.teil("K1", SPULE + "Coil", "-K1", 80, 65)
    p.teil("K1b", SW + "NO contact", "-K1", 170, 105, ("23", "24"))
    p.teil("H1", SPULE + "Indicator Lamp", "-H1", 170, 65)
    for a, b in (("L1-", "F1+"), ("F1-", "S0+"), ("S0-", "S1+"), ("S1-", "K1+"), ("K1-", "N+")):
        p.draht(a, b)
    p.zweig("K1a+", p.hoehe("S0-", "S1+"), 80)
    p.zweig("K1a-", p.hoehe("S1-", "K1+"), 80)
    p.draht("K1b-", "H1+")
    p.zweig("K1b+", p.hoehe("F1-", "S0+"), 80)
    p.zweig("H1-", p.hoehe("K1-", "N+"), 80)


def wende(p):
    p.netz("L1", 70, 200, True)
    p.netz("N", 70, 20, False)
    p.teil("F1", SCH + "Circuit breaker 1-pole", "-F1", 70, 175)
    p.teil("S0", SW + "NC  push-button switch", "-S0", 70, 148)
    for x, s, k, anderer in ((70, "S1", "K1", "K2"), (180, "S2", "K2", "K1")):
        p.teil(s, SW + "NO push-button switch", "-" + s, x, 118)
        p.teil(k + "a", SW + "NO contact", "-" + k, x + 35, 118)
        p.teil(k + "v", SW + "NC contact", "-" + anderer, x, 85)
        p.teil(k, SPULE + "Coil", "-" + k, x, 52)
    for a, b in (("L1-", "F1+"), ("F1-", "S0+"), ("S0-", "S1+"), ("S1-", "K1v+"), ("K1v-", "K1+"),
                 ("K1-", "N+")):
        p.draht(a, b)
    oben = p.hoehe("S0-", "S1+")
    p.zweig("K2a+", oben, 70)                 # the farthest first: the others then join its horizontal run
    p.zweig("S2+", oben, 180)
    p.zweig("K1a+", oben, 105)
    p.zweig("K1a-", p.hoehe("S1-", "K1v+"), 70)
    p.draht("S2-", "K2v+")
    p.draht("K2v-", "K2+")
    p.zweig("K2a-", p.hoehe("S2-", "K2v+"), 180)
    p.zweig("K2-", p.hoehe("K1-", "N+"), 70)


BEISPIELE = (("1 Lamp circuit", lampe), ("2 Start stop with holding contact", startstopp),
             ("3 Reversing contactors with interlock", wende))


def main():
    root = tk.Tk()
    root.withdraw()
    i18n.SPRACHE["aktuell"] = "en"
    app = A.CadApp(root)
    br = automation._Bruecke(app)
    shutil.rmtree(ZIEL, ignore_errors=True)
    os.makedirs(ZIEL)
    fehler = 0
    for name, bauen in BEISPIELE:
        app._dirty = False
        if app.projekt is not None:
            app.projekt = None
        br.create_project({"folder": ZIEL, "name": name, "sheet_name": "Control circuit"})
        bauen(Plan(br))
        app.redraw()
        br.save_project({})
        root.update()
        befunde, _ = cli.pruefen(cli.laden(app.projekt.projektdatei))
        print(name, "->", [(b.stufe, b.text) for b in befunde] or "check passed")
        fehler += len(befunde)
    for wurzel, _dirs, dateien in os.walk(ZIEL):           # nothing personal or temporary in the examples
        for f in dateien:
            if f.endswith((".lock", ".bak", ".tmp", ".old")):
                os.remove(os.path.join(wurzel, f))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
