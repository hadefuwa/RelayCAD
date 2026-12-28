# -*- coding: utf-8 -*-
"""
relaycad/cli.py - Check a project and export from it without opening a window.

    python -m relaycad.cli check  <project.relayprj>
    python -m relaycad.cli export <project.relayprj> --format svg --out <folder>

Formats: pdf, svg, csv (all lists), xlsx, labels, tia, studio, twincat, codesys.
The installed program takes the same after --cli:  RelayCAD.exe --cli check <project> --report <file>
Exit code: 0 = fine, 1 = the check found errors, 2 = could not do it.

The sheets are read and evaluated by the same functions the window uses, on an application object
that is never shown.
"""

import argparse
import io
import os
import sys
from types import SimpleNamespace

FORMATE = ("pdf", "svg", "csv", "xlsx", "labels", "tia", "studio", "twincat", "codesys")


class CliFehler(Exception):
    pass


def laden(pfad):
    """-> (app without a window, with the project loaded)"""
    # the skin (colours, project ending, texts) needs the Kivy layer, which makes a window: keep it hidden
    os.environ.setdefault("KCFG_GRAPHICS_WINDOW_STATE", "hidden")
    from relaycad.ui.kt import oberflaeche_waehlen
    oberflaeche_waehlen()
    if getattr(sys.modules.get("tkinter"), "KT_SCHICHT", False) is True:
        import relaycad_skin
        relaycad_skin.anwenden()
    from relaycad.ui.app import CadApp
    from relaycad.model.project import Projekt
    from relaycad.model import core
    app = object.__new__(CadApp)
    p = Projekt.laden(pfad)
    p.aktiv = -1                              # every sheet comes from its file; nothing is "open"
    app.projekt = p
    app.elemente = []
    app.dezimalkomma = SimpleNamespace(get=lambda: False)
    app._qv_cache, app._geraete_cache = {}, {}
    core.EINPOLIG_MIT[0] = bool(p.doku.get("einpolig_auswerten"))
    return app


def _blaetter(app):
    """(BlattInfo list, sheet indices) of the drawing sheets of the active configuration."""
    p = app.projekt
    for i in p.zeichnungsblaetter():
        if app._blatt_druckkontext(i) is None:
            raise CliFehler("Sheet not readable: %s" % p.blatt_pfad(i))
    return app._konfig_filtern(*app._zeichnungsblaetter_einlesen())


def pruefen(app):
    """-> (open findings, ignored findings)"""
    befunde = app._pruefung_ausfuehren()
    return app._befunde_teilen(befunde)


def exportieren(app, fmt, ordner):
    """-> list of the files written"""
    from relaycad.reports import seiten as SEI, anwenden as ANW
    from relaycad.ui import app as app_modul
    p = app.projekt
    os.makedirs(ordner, exist_ok=True)
    basis = os.path.join(ordner, p.name)
    if fmt in ("pdf", "svg"):
        kontexte, fehlt = app._kontexte_vorbereiten(app._konfig_indizes(range(len(p.blaetter))))
        if fehlt:
            raise CliFehler("Sheets not readable: " + ", ".join(fehlt))
        if fmt == "pdf":
            from relaycad.fileio.pdf import pdf_mehrseitig_erzeugen
            pdf, _weg = pdf_mehrseitig_erzeugen([(n, c) for _, n, c in kontexte], "modell", True, False)
            with open(basis + ".pdf", "wb") as f:
                f.write(pdf)
            return [basis + ".pdf"]
        from relaycad.fileio.svg import svg_schreiben
        pfade = []
        for i, _name, ctx in kontexte:
            ziel = "%s_%03d.svg" % (basis, i + 1)
            try:
                svg_schreiben(ziel, ctx)
                pfade.append(ziel)
            except ValueError:                # an empty sheet
                pass
        return pfade
    infos, indizes = _blaetter(app)
    blaetter = [(k, b.elemente) for k, b in enumerate(infos)]
    orte = {k: b.einbauort for k, b in enumerate(infos)}
    funktionen = {k: b.funktion for k, b in enumerate(infos)}
    nummer = lambda k: indizes[k] + 1
    if fmt in ("csv", "xlsx"):
        programm = os.path.dirname(app_modul.TB.program_folder())
        tabellen = SEI.tabellen_fuer_export(blaetter, nummer, SEI.spalten_ordner(programm, p.ordner),
                                            bool(p.doku.get("klemmen_geraete", True)), orte,
                                            p.daten.get("bauteile", []), p.daten, funktionen)
        namen = {t: app_modul.tr("rep." + t) for t in tabellen}
        if fmt == "csv":
            return ANW.csv_exportieren(ordner, tabellen, namen)
        ANW.xlsx_exportieren(basis + ".xlsx", tabellen, namen)
        return [basis + ".xlsx"]
    if fmt == "labels":
        from relaycad.reports import etiketten_export as ET
        tr = app_modul.tr
        return ET.schreiben(basis + "_labels.xlsx", ET.etiketten(blaetter, nummer, orte, funktionen),
                            {a: tr("etik." + a) for a in ET.ARTEN},
                            {k: tr("etik.sp." + k) for k in ("text", "ziel", "einbauort")})
    from relaycad.reports import sps_export
    from relaycad.reports.daten_sps import sps_liste
    from relaycad.reports.seiten import netz_aufbauen
    zeilen = sps_liste(netz_aufbauen(blaetter, orte, funktionen), blaetter, nummer, orte, funktionen)
    if not zeilen:
        return []
    ziel = "%s_%s%s" % (basis, fmt, sps_export.ENDUNG[fmt])
    sps_export.exportieren(fmt, ziel, zeilen)
    return [ziel]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="relaycad-cli", description="Check and export a RelayCAD project.")
    ap.add_argument("befehl", choices=("check", "export"))
    ap.add_argument("projekt")
    ap.add_argument("--format", choices=FORMATE, help="what to export")
    ap.add_argument("--out", help="folder for the exported files (default: the project folder)")
    ap.add_argument("--report", help="also write the output to this file")
    ausgabe = io.StringIO()
    # a windowed program (the installed exe) has no console: keep argparse from failing on that
    alt = sys.stdout, sys.stderr
    sys.stdout = sys.stdout or ausgabe
    sys.stderr = sys.stderr or ausgabe
    zeilen, code, a = [], 2, None
    try:
        a = ap.parse_args(argv)
        if a.befehl == "export" and not a.format:
            ap.error("export needs --format")
        app = laden(a.projekt)
        if a.befehl == "check":
            from relaycad.electrical.pruefung import bericht_text
            offen, still = pruefen(app)
            zeilen.append(bericht_text(offen))
            if still:
                zeilen.append("(%d ignored)" % len(still))
            code = 1 if any(b.stufe == "fehler" for b in offen) else 0
        else:
            pfade = exportieren(app, a.format, a.out or app.projekt.ordner)
            zeilen.extend(pfade or ["Nothing to export."])
            code = 0
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else 2
    except Exception as e:
        zeilen.append("Error: %s" % e)
    finally:
        text = "\n".join(zeilen)
        if text:
            try:
                print(text)
            except UnicodeEncodeError:
                print(text.encode("ascii", "replace").decode())
        if a is not None and a.report:
            with open(a.report, "w", encoding="utf-8") as f:
                f.write(text + "\n")
        sys.stdout, sys.stderr = alt
    return code


if __name__ == "__main__":
    sys.exit(main())
