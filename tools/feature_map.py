# -*- coding: utf-8 -*-
"""Generates docs/FEATURES.md: every menu item of RelayCAD and the tutorials that teach it.

    python tools/feature_map.py

The menu items come from the English interface strings (relaycad/common/i18n.py and i18n_neu.py).
A tutorial is listed for an item when its source quotes the item as a {menu.xxx} placeholder, or its
English step text (title and body) contains the item's name. Items taught in plain words the
matcher cannot see go in TEACHES below. Tutorials 1 and 2 are hand-written and are listed in
TUTORIAL_1_2. Run the script again after you add or change a tutorial."""
import collections
import io
import os
import re
import sys
import types

RAIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIN)
sys.path.insert(0, os.path.join(RAIN, "tests"))
import stub  # noqa: F401,E402  (the tkinter stand-in the tests use)
import relaycad.common.i18n as I  # noqa: E402
import relaycad.ui.app as A  # noqa: E402
from relaycad_skin import lektionen as L  # noqa: E402
from relaycad_skin import lektionen_plc as P  # noqa: E402
from relaycad_skin import tutorial as T1  # noqa: E402

# items that tutorials teach without the matcher seeing them: key -> lessons
TEACHES = {
    "menu.bearbeiten.verwendungen": [7],
    "menu.elektro.leitung_frei": [10],
    "menu.elektro.spruenge": [10],
    "menu.einfuegen.block_einfuegen": [23, 24],
    "menu.elektro.ftext": [26],
    "menu.elektro.leitung": [5, 8],
    "menu.format.raster": [3],
    "menu.format.fang": [3],
    "menu.format.punktraster": [3],
}
# tutorials 1 and 2 are written step by step in tutorial.py / tutorial2.py
TUTORIAL_1_2 = {
    "menu.einfuegen.block_einfuegen": [1],
    "menu.elektro.leitung": [1],
    "menu.elektro.verbindung": [2],
    "menu.elektro.querverweis": [2],
    "menu.projekt.erstellen": [2],
    "menu.projekt.blatt_neu": [2],
    "menu.projekt.bauteile": [2],
    "menu.projekt.doku": [2],
}
SECTIONS = collections.OrderedDict([
    ("datei", "File"), ("bearbeiten", "Edit"), ("ansicht", "View"), ("format", "Format"),
    ("einfuegen", "Insert"), ("bloecke", "Blocks"), ("elektro", "Electrical"), ("projekt", "Project"),
    ("3d", "3D"), ("ausrichten", "Align"), ("wand", "Walls (building)"), ("raum", "Rooms"),
    ("bem", "Dimensions"), ("einst", "Settings"), ("stil", "Interface style"),
    ("farbschema", "Colour scheme"), ("sprache", "Language"), ("hilfe", "Help"),
])
SKIP = {"menu.ansicht.etage_n", "menu.ansicht.tb_vor", "menu.ansicht.tb_zurueck"}


class _Var:
    def __init__(self, v=""):
        self.v = v

    def get(self):
        return self.v


def _fake(nr):
    k = A.CadApp.__new__(A.CadApp)
    app = types.SimpleNamespace(aktives_werkzeug=_Var("auswahl"), _qv_vorgabe=None, _vb_vorgabe=None,
                                projekt=None, _warte_auf_blockpunkt=False, _block_einfuege_name=None,
                                _dict_zu_element=k._dict_zu_element)
    t = T1.Tutorial.__new__(T1.Tutorial)
    t.app, t.lektion, t._hinweis = app, nr, ""
    t._liste = lambda: []
    t._anzahl_bloecke = lambda name: 0
    t._anzahl_leitungen = lambda: 0
    return t


def _text(v):
    v = v() if callable(v) else v
    return v if isinstance(v, str) else ""


def lesson_texts():
    I.SPRACHE["aktuell"] = "en"
    out = {}
    for nr in sorted(P.LEKTIONEN):
        parts = []
        for st in L.schritte_fuer(_fake(nr), nr):
            for key in ("titel", "text", "dialog_text"):
                parts.append(_text(st.get(key)))
        out[nr] = "\n".join(parts).lower()
    return out


def lesson_sources():
    """lesson -> the placeholders its source quotes."""
    from relaycad_skin import lektionen_cad, lektionen_neu  # noqa: F401
    import inspect
    out = {}
    for nr, f in P.LEKTIONEN.items():
        try:
            src = inspect.getsource(f)
        except (OSError, TypeError):
            src = ""
        out[nr] = set(re.findall(r"\{(menu\.[a-z_0-9.]+)\}", src))
    return out


def clean(label):
    label = re.sub(r"\s*\([^)]*\)", "", label)          # (Ctrl+Z), (OFFSET) ...
    return label.replace("...", "").replace("â€¦", "").strip(" .").lower()


def main():
    en = I.TEXTE["en"]
    keys = sorted(k for k in en if k.startswith("menu.") and k.count(".") >= 2 and k not in SKIP)
    texte = lesson_texts()
    quellen = lesson_sources()
    cover = {}
    for k in keys:
        label = clean(en[k])
        lessons = set(TEACHES.get(k, [])) | set(TUTORIAL_1_2.get(k, []))
        for nr in texte:
            if k in quellen.get(nr, ()):
                lessons.add(nr)
            elif len(label) >= 6 and label in texte[nr]:
                lessons.add(nr)
        cover[k] = sorted(lessons)

    by = collections.OrderedDict((s, []) for s in SECTIONS)
    for k in keys:
        top = k.split(".")[1]
        by.setdefault(top, []).append(k)

    total = len(keys)
    taught = sum(1 for k in keys if cover[k])
    lines = [
        "# RelayCAD features and the tutorials that teach them",
        "",
        "Generated by `python tools/feature_map.py`: do not edit by hand. Every menu item of the program, with the",
        "tutorials that mention or teach it. An item is matched to a tutorial when the tutorial quotes it",
        "as a `{menu.xxx}` placeholder, or its English step text contains the item's name; a few items are",
        "listed by hand in `TEACHES` inside the script. \"-\" means no tutorial teaches the item yet.",
        "Matching by name can credit a tutorial that only mentions an item in passing, so read the numbers",
        "as a guide.",
        "",
        "Not covered here: toolbar-only tools, right-click menus, keyboard shortcuts and command-line",
        "commands (see [COMMAND_LINE.md](COMMAND_LINE.md) and the [user guide](USER_GUIDE.md)), and the",
        "symbol library (see the README).",
        "",
        "**%d of %d menu items are taught by at least one tutorial.**" % (taught, total),
        "",
        "Tutorials: 1-2 first steps; 3-21 PLC controls series; 22-30 CAD tools series; 31-49 new features series.",
        "Titles are in `docs/TUTORIAL_PLAN.md` and Help > Tutorials.",
        "",
    ]
    for top, ks in by.items():
        if not ks:
            continue
        lines += ["## %s" % SECTIONS.get(top, top), "", "| Menu item | Tutorials |", "|---|---|"]
        for k in ks:
            ls = ", ".join(str(n) for n in cover[k]) or "-"
            lines.append("| %s | %s |" % (en[k].replace("|", "/").replace("ï¿½", "..."), ls))
        lines.append("")
    gaps = [k for k in keys if not cover[k]]
    lines += ["## Not taught yet", ""]
    gruppen = collections.OrderedDict()
    for k in gaps:
        gruppen.setdefault(SECTIONS.get(k.split(".")[1], k.split(".")[1]), []).append(en[k].replace("ï¿½", "..."))
    for g, items in gruppen.items():
        lines.append("- **%s:** %s" % (g, "; ".join(items)))
    lines.append("")
    path = os.path.join(RAIN, "docs", "FEATURES.md")
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print("wrote %s: %d of %d items taught" % (path, taught, total))


if __name__ == "__main__":
    main()
