"""RelayCAD look and behaviour layer.

RelayCAD started as a fork of KatieCAD (BSD 3-Clause, (c) Merecete). This package holds what makes it
RelayCAD: the EPLAN-style look and the behaviour changes. `anwenden()` patches a few well-defined
points at start-up (see main.py):

  * colours   - the Kivy layer's colour parser (`relaycad.ui.kt._base.farbe`) and the
                FARBEN scheme: violet chrome -> charcoal, purple accent -> blue;
                on the drawing canvas and in coloured PDF output, the default
                element colours -> EPLAN-style blue/red/green on a white
                sheet. Only exact palette colours are swapped (a violet the user
                picks stays violet), and saved files keep their colours.
  * name      - window titles and UI texts say RelayCAD.
  * images    - logo, window icon, About banner from relaycad_skin/assets;
                the mascot is not shown.
  * tutorial  - Help > Tutorial 1 and 2 (tutorial.py, tutorial2.py).

Works with the default Kivy interface (not with RELAYCAD_UI=tk).
"""
import os
import sys

from relaycad_skin import palette as P

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# upstream file name -> skin file (None = hide)
BILDER = {
    "RelayCAD.png": "RelayCAD.png",
    "RelayCAD.ico": "RelayCAD.ico",
    "RelayCAD_Banner.png": "RelayCAD_Banner.png",
    "RelayCAD_Banner_dunkel.png": "RelayCAD_Banner_hell.png",
    "RelayCAD_Maskottchen.png": None,
}


# ------------------------------------------------------------ colour helpers
def _hex(s):
    s = str(s).strip().lower()
    if s.startswith("#") and len(s) == 13:         # #rrrrggggbbbb -> #rrggbb
        s = "#" + s[1:3] + s[5:7] + s[9:11]
    return s


def _chrome(farbe):
    s = _hex(farbe)
    return P.CHROME_LITERALE.get(s, farbe)


def _zeichnung(farbe):
    if not isinstance(farbe, str) or not farbe:
        return farbe
    return P.ZEICHNUNG.get(_hex(farbe), farbe)


# ------------------------------------------------------------ patches
def _farben_patchen():
    from relaycad.model import core
    core.FARBSCHEMEN["violett"].update(P.CHROME)
    core.FARBEN.update(P.CHROME)

    from relaycad.ui.kt import _base
    original = _base.farbe

    def farbe(name, standard=(0, 0, 0, 1)):
        if isinstance(name, str) and name:
            name = _chrome(name)
        return original(name, standard)

    _base.farbe = farbe
    _base._farb_cache.clear()


def _konfig_patchen(app_modul):
    """Default model background = white sheet (unless the user picked another colour)."""
    original = app_modul.lade_konfiguration

    def lade_konfiguration():
        d = original()
        bg = str(d.get("bg_modell") or "").lower()
        if not bg or bg in P.ALTE_HINTERGRUENDE:
            d["bg_modell"] = P.SHEET_BG
            d.setdefault("raster_farbe", P.SHEET_RASTER)
        return d

    app_modul.lade_konfiguration = lade_konfiguration


_ITEM_FARB_OPTIONEN = ("fill", "outline", "activefill", "activeoutline",
                       "disabledfill", "disabledoutline")


def zeichenflaeche_patchen(canvas):
    """Drawing colours for the main canvas only (instance-level wrappers)."""
    def umfaerben(kw):
        for k in _ITEM_FARB_OPTIONEN:
            if k in kw:
                kw[k] = _zeichnung(kw[k])
        return kw

    for name in ("create_line", "create_rectangle", "create_oval", "create_polygon",
                 "create_arc", "create_text"):
        orig = getattr(canvas, name)
        setattr(canvas, name,
                (lambda o: lambda *a, **kw: o(*a, **umfaerben(kw)))(orig))
    for name in ("itemconfigure", "itemconfig"):
        orig = getattr(canvas, name, None)
        if orig is None:
            continue

        def wrap(o):
            def f(tagOrId, cnf=None, **kw):
                if isinstance(cnf, dict):
                    cnf = umfaerben(dict(cnf))
                return o(tagOrId, cnf, **umfaerben(kw))
            return f
        setattr(canvas, name, wrap(orig))


def _texte_patchen():
    from relaycad.common.i18n import TEXTE
    for code, sprache in TEXTE.items():
        for k, v in sprache.items():
            if isinstance(v, str) and P.UPSTREAM_NAME in v:
                sprache[k] = v.replace(P.UPSTREAM_NAME, P.NAME)
        if "menu.farbschema.violett" in sprache:
            sprache["menu.farbschema.violett"] = P.SCHEMA_NAME.get(code, P.SCHEMA_NAME["en"])


def _pdf_patchen():
    """PDF / print in colour: same drawing colours as on screen (black/white unchanged)."""
    from relaycad.fileio import pdf
    original = pdf._pdf_farbe

    def _pdf_farbe(el, layers, farbig):
        # Upstream prints every light colour black (its sheets are dark). On RelayCAD's
        # white sheet a colour the user picked (white text on a black box, a yellow
        # fill) prints as picked; only upstream's default white stays black.
        f = getattr(el, "farbe", None)
        if farbig and getattr(el, "eig_farbe", False) and isinstance(f, str) \
                and len(_hex(f)) == 7 and _hex(f) != "#ffffff":
            return _zeichnung(f)
        return _zeichnung(original(el, layers, farbig))

    pdf._pdf_farbe = _pdf_farbe


def _titel_patchen():
    tk = sys.modules["tkinter"]
    wm = getattr(tk, "Wm", None)
    if wm is None:
        return
    original = wm.title

    def title(self, string=None):
        if isinstance(string, str):
            string = string.replace(P.UPSTREAM_NAME, P.NAME)
        return original(self, string)

    wm.title = wm.wm_title = title


def _bilder_patchen(app_modul):
    original = app_modul._symbol_datei

    def _symbol_datei(name):
        if name in BILDER:
            ziel = BILDER[name]
            if ziel is None:
                return None
            pfad = os.path.join(ASSETS, ziel)
            if os.path.isfile(pfad):
                return pfad
        return original(name)

    app_modul._symbol_datei = _symbol_datei
    try:
        from kivy.core.window import Window
        Window.set_icon(os.path.join(ASSETS, "RelayCAD.png"))
    except Exception:
        pass


def _app_patchen(app_modul):
    """Hooks the main drawing canvas as soon as the app has created it."""
    cls = app_modul.CadApp
    original = cls.__init__

    def __init__(self, *a, **kw):
        tk = sys.modules["tkinter"]
        orig_canvas = tk.Canvas
        app_self = self

        # The first Canvas created with the model background is the drawing area.
        def canvas_fabrik(*ca, **ckw):
            c = orig_canvas(*ca, **ckw)
            if (not getattr(app_self, "_relaycad_canvas", None)
                    and str(ckw.get("bg", "")).lower() == str(
                        getattr(app_self, "bg_modell", "")).lower()):
                app_self._relaycad_canvas = c
                zeichenflaeche_patchen(c)
            return c

        app_modul.tk.Canvas = canvas_fabrik
        try:
            original(self, *a, **kw)
        finally:
            app_modul.tk.Canvas = orig_canvas

    cls.__init__ = __init__


def anwenden():
    """Call after relaycad.ui.kt.oberflaeche_waehlen() and before app.main()."""
    from relaycad_skin import fixes, tutorial
    tk = sys.modules.get("tkinter")
    if not getattr(tk, "KT_SCHICHT", False):
        print("[RelayCAD] skin needs the Kivy interface; running unskinned.")
        from relaycad.ui import app as app_modul
        fixes.anwenden(app_modul)              # behaviour fixes: any interface
        tutorial.anwenden(app_modul)           # Help > Tutorial
        return False
    _farben_patchen()
    _texte_patchen()
    _titel_patchen()
    _pdf_patchen()
    from relaycad.ui import app as app_modul   # only after the colour patches
    _konfig_patchen(app_modul)
    _bilder_patchen(app_modul)
    _app_patchen(app_modul)
    fixes.anwenden(app_modul)
    tutorial.anwenden(app_modul)
    return True
