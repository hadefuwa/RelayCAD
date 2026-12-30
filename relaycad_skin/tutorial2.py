# -*- coding: utf-8 -*-
"""
relaycad_skin/tutorial2.py - lesson 2: sheets, supply rails and a parts list (BSD-3-Clause).

Help > Tutorial 2.  Builds on the motor starter of lesson 1 (breaker Q1, contactor K1, motor M1):
  * a project with two sheets, the first one renamed,
  * the three-phase supply L1, L2, L3 across the top of the sheet: an incoming cross-reference arrow
    and a corner junction per phase; the wires between them and down to the breaker draw themselves,
  * the real breaker and motor (manufacturer, type, description) entered on the devices,
  * the parts catalogue, and Project > Create / update documentation for the cover sheet, the table
    of contents and the parts list (bill of materials).

Like lesson 1, it only watches the program's state, so the user does every step in the real program.
Steps that are repetitive have a "do it for me" button (the starter, rails L2 and L3).
The engine (ring, card, polling) is in tutorial.py; this module only defines the steps.
"""

import os

from relaycad.ui.projektmenue import menu_pfad
from relaycad.common.i18n import tr
from relaycad.model.blocks import block_laden, symbol_ordner
from relaycad.model.core import BlockReferenz, E_LINES, Querverweis, Verbindung

PFEIL_X = 25.0                      # centre of the arrow base (mm); its tip is 5 mm further right
SCHIENEN = (                        # (potential, y of the rail, x of the corner above the breaker pin)
    ("L1", 200.0, 60.0),
    ("L2", 195.0, 65.0),
    ("L3", 190.0, 70.0),
)
ECKE = {180, 270}                   # corner junction: arms to the west and to the south
TOL = 0.6
Y_MIN, Y_MAX, X_MITTE = 35.0, 215.0, 65.0


def _t(en, de):
    from relaycad_skin.tutorial import _t as t
    return t(en, de)


# ------------------------------------------------------------------ what is on the sheet
def _qvs(t):
    return [e for e in t._liste() if isinstance(e, Querverweis)]


def _vbs(t):
    return [e for e in t._liste() if isinstance(e, Verbindung)]


def _pfeil_da(t, text, y):
    return any(q.text.strip() == text and q.art == "ankommend" and q.richtung == 0
               and abs(q.x - PFEIL_X) < TOL and abs(q.y - y) < TOL for q in _qvs(t))


def _ecke_da(t, x, y):
    return any(set(v.arme) == ECKE and abs(v.x - x) < TOL and abs(v.y - y) < TOL for v in _vbs(t))


def _schienen_fertig(t):
    return all(_pfeil_da(t, n, y) and _ecke_da(t, x, y) for n, y, x in SCHIENEN)


def _block(t, g):
    for e in t._liste():
        if isinstance(e, BlockReferenz) and e.block_name == g["block"]:
            return e
    return None


def _starter_da(t):
    from relaycad_skin.tutorial import GERAETE
    return all(_block(t, g) is not None for g in GERAETE)


def _wert(block, tag):
    """A device field the user really filled in (the empty form shows the tag itself)."""
    if block is None:
        return ""
    m = block.geraet_maske()
    v = str(block.attribute.get(tag, (m.werte.get(tag, "") if m is not None else ""))).strip()
    return "" if v in ("", tag) else v


def _projekt(t):
    return t.app.projekt


def _berichte(t):
    p = _projekt(t)
    return {b.bericht for b in p.blaetter if b.bericht} if p is not None else set()


# ------------------------------------------------------------------ tool settings
def _qv_vorgabe_ok(t, text):
    a = t.app
    v = a._qv_vorgabe or {}
    return (a.aktives_werkzeug.get() == "querverweis" and v.get("art") == "ankommend"
            and int(v.get("richtung", -1)) == 0 and str(v.get("text", "")).strip() == text)


def _vb_vorgabe_ok(t):
    a = t.app
    v = a._vb_vorgabe or {}
    return (a.aktives_werkzeug.get() == "verbindung" and set(v.get("arme", ())) == ECKE
            and not v.get("punkt", True))


def _qv_dialogtext(text):
    return _t("In the window set Type: %s, Direction: %s, Text: %s, then press %s."
              % (tr("dlg.qv.art.ankommend"), tr("dlg.qv.rt.0"), text, tr("dlg.ok")),
              "Stelle im Fenster ein: Art: %s, Richtung: %s, Text: %s, dann %s."
              % (tr("dlg.qv.art.ankommend"), tr("dlg.qv.rt.0"), text, tr("dlg.ok")))


def _vb_dialogtext():
    w, so, punkt, ok = tr("dlg.richtung.180"), tr("dlg.richtung.270"), tr("dlg.verb.punkt"), tr("dlg.ok")
    return _t("Tick only %s and %s, leave \"%s\" unticked, then press %s." % (w, so, punkt, ok),
              "Hake nur %s und %s an, lass \"%s\" ohne Haken und bestätige mit %s." % (w, so, punkt, ok))


# ------------------------------------------------------------------ "do it for me" actions
def _starter_zeichnen(t):
    """Breaker Q1, contactor K1 and motor M1 in one column, exactly as in lesson 1."""
    from relaycad_skin.tutorial import GERAETE, SPALTE_X
    a = t.app
    a._snapshot()
    for g in GERAETE:
        if _block(t, g) is not None:
            continue
        pfad = os.path.join(symbol_ordner(), g["ordner"], g["symbol"] + ".relayblock")
        d = block_laden(pfad, a._dict_zu_element)
        a.block_bibliothek.setze(d, persistieren=False)
        ref = BlockReferenz(SPALTE_X, g["y"], d.name, d.elemente, varianten=d.varianten, layer=a._block_layer(d.elemente),
                            farbe=a.zeichenfarbe, linientyp=a.linientyp.get(),
                            eig_farbe=a.eigene_farbe.get(), staerke=a._staerke_neu())
        m = ref.geraet_maske()
        if m is not None:
            m.werte["IND"] = g["ind"]
        ref.setze_attribute({"IND": g["ind"]})
        a._ziel_liste().append(ref)
    a.redraw()


def _pfeil_neu(t, text, y):
    a = t.app
    daten = a._layer_daten_fuer(E_LINES)
    if "Schrift" in a.layers:
        daten["farbe"] = a.layers["Schrift"].farbe
    daten["eig_farbe"] = True
    daten["staerke"] = None
    return Querverweis(PFEIL_X, y, text, "ankommend", 0, **daten)


def _schienen_zeichnen(t):
    """Whatever of the three rails is still missing."""
    a = t.app
    a._snapshot()
    for n, y, x in SCHIENEN:
        if not _pfeil_da(t, n, y):
            a._ziel_liste().append(_pfeil_neu(t, n, y))
        if not _ecke_da(t, x, y):
            a._ziel_liste().append(Verbindung(x, y, arme=sorted(ECKE), punkt=False,
                                              layer=a._elektro_layer(E_LINES)))
    a.redraw()


def _naechstes_schienenteil(t):
    """(kind, potential, y, x of the corner) of the next rail part to place by hand, or None."""
    for n, y, x in SCHIENEN[1:]:
        if not _pfeil_da(t, n, y):
            return ("pfeil", n, y, x)
        if not _ecke_da(t, x, y):
            return ("ecke", n, y, x)
    return None


# ------------------------------------------------------------------ the steps
def schritte(t):
    from relaycad_skin.tutorial import GERAETE, SPALTE_X, _reiter_name
    a = t.app
    s = []
    z = {}                                     # small memory shared by the steps

    def weiter(label=None):
        return [(label or _t("Next", "Weiter"), "weiter")]

    # ---- 1 welcome
    s.append(dict(
        titel=_t("Lesson 2: sheets, supply and parts list", "Lektion 2: Blätter, Netz und Stückliste"),
        text=_t("You will set up a project with two sheets, bring the three-phase supply L1, L2, L3 "
                "across the top of the page, choose your own breaker and motor, and let RelayCAD write "
                "the table of contents and a parts list (the bill of materials). About fifteen minutes.",
                "Du richtest ein Projekt mit zwei Blättern ein, führst das Drehstromnetz L1, L2, L3 oben "
                "über die Seite, wählst deinen eigenen Schutzschalter und Motor und lässt RelayCAD das "
                "Inhaltsverzeichnis und eine Stückliste schreiben. Etwa fünfzehn Minuten."),
        knoepfe=[(_t("Let's go", "Los geht's"), "weiter"), (_t("Not now", "Nicht jetzt"), "ende")]))

    # ---- 2 project
    s.append(dict(
        titel=_t("Create a project", "Projekt anlegen"),
        text=_t("A project keeps several sheets together, and it is what makes a table of contents and "
                "a parts list possible. Choose Project > %s, call it Motor starter, pick a folder and "
                "press OK. If a drawing is open, the project opens in a new tab." % tr("menu.projekt.erstellen"),
                "Ein Projekt hält mehrere Blätter zusammen und ermöglicht Inhaltsverzeichnis und "
                "Stückliste. Wähle Projekt > %s, nenne es Motorstarter, wähle einen Ordner und bestätige "
                "mit OK. Ist eine Zeichnung offen, öffnet sich das Projekt in einem neuen Reiter."
                % tr("menu.projekt.erstellen")),
        ziel=lambda: t._rect_menue(1),
        nur_wenn=lambda: _projekt(t) is None,
        fertig=lambda: _projekt(t) is not None))

    # ---- 3 the starter
    def starter_vorher():
        t._ansicht_einrichten(Y_MIN, Y_MAX, X_MITTE)

    s.append(dict(
        titel=_t("The motor starter from lesson 1", "Der Motorstarter aus Lektion 1"),
        text=_t("This sheet needs the motor starter you drew in lesson 1: breaker Q1, contactor K1 and "
                "motor M1. You know how it is done, so press the button and I draw it for you.",
                "Dieses Blatt braucht den Motorstarter aus Lektion 1: Schutzschalter Q1, Schütz K1 und "
                "Motor M1. Du kennst den Ablauf, also drücke den Knopf, dann zeichne ich ihn für dich."),
        nur_wenn=lambda: not _starter_da(t),
        vorher=starter_vorher,
        fertig=lambda: _starter_da(t),
        knoepfe=[(_t("Draw it for me", "Zeichne es für mich"), lambda: _starter_zeichnen(t))]))

    # ---- 4 rename the first sheet
    s.append(dict(
        titel=_t("Name the first sheet", "Erstes Blatt benennen"),
        text=_t("Every sheet has a name, and the table of contents lists it. Press F2 (sheet "
                "properties) and call this sheet \"Motor circuit\". You can also double-click it in the "
                "side bar.",
                "Jedes Blatt hat einen Namen, den das Inhaltsverzeichnis aufführt. Drücke F2 "
                "(Blatteigenschaften) und nenne dieses Blatt \"Motorkreis\". Du kannst es auch in der "
                "Seitenleiste doppelklicken."),
        ziel=lambda: t._rect_baum(),
        vorher=lambda: (z.update(name0=_projekt(t).blaetter[_projekt(t).aktiv].name),
                        t._ansicht_einrichten(Y_MIN, Y_MAX, X_MITTE)),
        fertig=lambda: (_projekt(t) is not None
                        and (_projekt(t).blaetter[_projekt(t).aktiv].name != z.get("name0")
                             or _projekt(t).blaetter[_projekt(t).aktiv].name.strip().lower()
                             in ("motor circuit", "motorkreis")))))

    # ---- 5 a second sheet
    s.append(dict(
        titel=_t("Add a second sheet", "Zweites Blatt hinzufügen"),
        text=_t("Real projects have many sheets: power circuits, control circuits and so on. Choose "
                "Project > Sheets > New sheet. The new sheet opens at once and appears in the side bar.",
                "Echte Projekte haben viele Blätter: Hauptstromkreise, Steuerstromkreise und so weiter. "
                "Wähle Projekt > Blätter > Neues Blatt. Das neue Blatt öffnet sich sofort und erscheint in der "
                "Seitenleiste."),
        ziel=lambda: t._rect_menue(1),
        nur_wenn=lambda: _projekt(t) is None or len(_projekt(t).blaetter) < 2,
        fertig=lambda: len(_projekt(t).blaetter) >= 2))

    # ---- 6 back to sheet 1
    s.append(dict(
        titel=_t("Back to the first sheet", "Zurück zum ersten Blatt"),
        text=_t("One click on a sheet in the side bar switches to it. Click your first sheet; the supply "
                "goes there.",
                "Ein Klick auf ein Blatt in der Seitenleiste wechselt dorthin. Klicke dein erstes Blatt; "
                "dort kommt das Netz hin."),
        ziel=lambda: t._rect_baum(),
        nur_wenn=lambda: _projekt(t) is None or _projekt(t).aktiv != 0,
        vorher=lambda: None,
        fertig=lambda: _projekt(t).aktiv == 0))

    # ---- 7 rails: idea
    s.append(dict(
        titel=_t("The supply across the top", "Das Netz oben über die Seite"),
        text=_t("The three phases L1, L2 and L3 enter at the left and run across the top. In RelayCAD a "
                "potential like L1 starts with an incoming cross-reference arrow. From it a wire runs "
                "to a corner junction above its breaker pin, and the wire down to the pin draws itself. "
                "You place the first phase by hand; the other two follow the same pattern.",
                "Die drei Phasen L1, L2 und L3 kommen links herein und laufen oben über die Seite. In "
                "RelayCAD beginnt ein Potential wie L1 mit einem ankommenden Querverweis-Pfeil. Von dort "
                "läuft eine Leitung zu einer Eckverbindung über dem Schalteranschluss, und die Leitung "
                "nach unten zeichnet sich selbst. Die erste Phase setzt du von Hand, die anderen folgen "
                "demselben Muster."),
        vorher=starter_vorher,
        knoepfe=weiter()))

    # ---- 8 arrow tool (the Cross-ref and Junction tools sit on the Electrical schematic tab)
    s.append(t.schritt_reiter(
        "elektro",
        text=_t("Click the %s tab: the Cross-ref and Junction tools are on its toolbar." % _reiter_name("elektro"),
                "Klicke den Reiter %s: Die Werkzeuge Querverweis und Verbindung liegen in seiner "
                "Werkzeugleiste." % _reiter_name("elektro"))))

    s.append(dict(
        titel=_t("Pick the Cross-ref tool", "Werkzeug Querverweis wählen"),
        text=_t("Click the Cross-ref tool (the red arrow on the %s toolbar). %s"
                % (_reiter_name("elektro"), _qv_dialogtext("L1")),
                "Klicke das Werkzeug Querverweis (der rote Pfeil in der Werkzeugleiste %s). %s"
                % (_reiter_name("elektro"), _qv_dialogtext("L1"))),
        dialog_text=lambda: _qv_dialogtext("L1"),
        ziel=lambda: t._rect_werkzeug("querverweis"),
        fertig=lambda: _qv_vorgabe_ok(t, "L1"),
        hinweis=lambda: (_t("Not quite: the tool is set to something else. Click another tool, then "
                            "Cross-ref again to reopen the window.",
                            "Nicht ganz: Das Werkzeug ist anders eingestellt. Klicke ein anderes Werkzeug, "
                            "dann wieder Querverweis, um das Fenster erneut zu öffnen.")
                         if a.aktives_werkzeug.get() == "querverweis" and a._qv_vorgabe else "")))

    # ---- 9 place the L1 arrow
    zl1 = {"n0": 0}

    def pfeil_vorher():
        zl1["n0"] = len(_qvs(t))

    def pfeil_pruefen():
        if not _pfeil_da(t, "L1", 200.0):
            a.undo()
            t._hinweis = _t("That arrow is not where the wire has to start, so I undid it. Click inside "
                            "the yellow ring.",
                            "Der Pfeil liegt nicht dort, wo die Leitung beginnen muss. Rückgängig gemacht. "
                            "Klicke in den gelben Ring.")
            return False
        return True

    s.append(dict(
        titel=_t("Place the L1 arrow", "Pfeil L1 setzen"),
        text=_t("Click inside the yellow ring, at the top left. The arrow marks where phase L1 comes in.",
                "Klicke in den gelben Ring oben links. Der Pfeil zeigt, wo die Phase L1 hereinkommt."),
        ziel=lambda: t._rect_punkt(PFEIL_X, 200.0),
        vorher=pfeil_vorher,
        fertig=lambda: len(_qvs(t)) > zl1["n0"],
        pruefen=pfeil_pruefen, zurueck=0))

    # ---- 10 junction tool
    s.append(dict(
        titel=_t("Pick the Junction tool", "Werkzeug Verbindung wählen"),
        text=_t("Next the corner where L1 turns down. Click the Junction tool. %s" % _vb_dialogtext(),
                "Als Nächstes die Ecke, an der L1 nach unten abbiegt. Klicke das Werkzeug Verbindung. %s"
                % _vb_dialogtext()),
        dialog_text=lambda: _vb_dialogtext(),
        ziel=lambda: t._rect_werkzeug("verbindung"),
        fertig=lambda: _vb_vorgabe_ok(t),
        hinweis=lambda: (_t("Not quite: a corner has exactly two arms, West and South, and no dot. Click "
                            "another tool, then Junction again to reopen the window.",
                            "Nicht ganz: Eine Ecke hat genau zwei Arme, West und Süd, und keinen Punkt. "
                            "Klicke ein anderes Werkzeug, dann wieder Verbindung, um das Fenster erneut "
                            "zu öffnen.")
                         if a.aktives_werkzeug.get() == "verbindung" and a._vb_vorgabe else "")))

    # ---- 11 place the L1 corner
    zl2 = {"n0": 0}

    def ecke_vorher():
        zl2["n0"] = len(_vbs(t))

    def ecke_pruefen():
        if not _ecke_da(t, 60.0, 200.0):
            a.undo()
            t._hinweis = _t("The corner has to sit exactly above pin 1 of the breaker, so I undid it. "
                            "Click inside the yellow ring.",
                            "Die Ecke muss genau über Anschluss 1 des Schalters liegen. Rückgängig "
                            "gemacht. Klicke in den gelben Ring.")
            return False
        return True

    s.append(dict(
        titel=_t("Place the corner for L1", "Ecke für L1 setzen"),
        text=_t("Click inside the yellow ring: directly above pin 1 of Q1, level with the arrow.",
                "Klicke in den gelben Ring: direkt über Anschluss 1 von Q1, auf Höhe des Pfeils."),
        ziel=lambda: t._rect_punkt(60.0, 200.0),
        vorher=ecke_vorher,
        fertig=lambda: len(_vbs(t)) > zl2["n0"],
        pruefen=ecke_pruefen, zurueck=0))

    # ---- 12 wires appeared
    zw = {"n0": 0}
    s.append(dict(
        titel=_t("Two wires appeared", "Zwei Leitungen sind erschienen"),
        text=_t("One wire runs from the arrow to the corner, and one from the corner down to pin 1 of Q1. "
                "Facing points on the same line connect themselves, here too.",
                "Eine Leitung läuft vom Pfeil zur Ecke, eine von der Ecke nach unten zu Anschluss 1 von "
                "Q1. Auch hier verbinden sich gegenüberliegende Punkte auf einer Linie von selbst."),
        ziel=lambda: t._rect_mm(PFEIL_X, 200.0, 60.0, 160.0, pad=12),
        vorher=lambda: zw.update(n0=t._anzahl_leitungen() - 2),
        fertig=lambda: t._anzahl_leitungen() >= zw["n0"] + 2,
        knoepfe=weiter(), warte_auf_knopf=True))

    # ---- 13 L2 and L3
    def rest_text():
        n = _naechstes_schienenteil(t)
        if n is None:
            return _t("All three phases are in place.", "Alle drei Phasen sind gesetzt.")
        kind, name, y, x = n
        if kind == "pfeil":
            if _qv_vorgabe_ok(t, name):
                return _t("Place the %s arrow inside the yellow ring." % name,
                          "Setze den Pfeil %s in den gelben Ring." % name)
            return _t("Next is the %s arrow. Click another tool, then Cross-ref again, and set the text "
                      "to %s (Type %s, Direction %s)."
                      % (name, name, tr("dlg.qv.art.ankommend"), tr("dlg.qv.rt.0")),
                      "Als Nächstes der Pfeil %s. Klicke ein anderes Werkzeug, dann wieder Querverweis, "
                      "und stelle den Text auf %s ein (Art %s, Richtung %s)."
                      % (name, name, tr("dlg.qv.art.ankommend"), tr("dlg.qv.rt.0")))
        if _vb_vorgabe_ok(t):
            return _t("Place the corner for %s inside the yellow ring." % name,
                      "Setze die Ecke für %s in den gelben Ring." % name)
        return _t("Now the corner for %s. Click the Junction tool again (West and South, no dot)." % name,
                  "Jetzt die Ecke für %s. Klicke wieder das Werkzeug Verbindung (West und Süd, ohne Punkt)."
                  % name)

    def rest_ziel():
        n = _naechstes_schienenteil(t)
        if n is None:
            return None
        kind, name, y, x = n
        if kind == "pfeil":
            return t._rect_punkt(PFEIL_X, y) if _qv_vorgabe_ok(t, name) else t._rect_werkzeug("querverweis")
        return t._rect_punkt(x, y) if _vb_vorgabe_ok(t) else t._rect_werkzeug("verbindung")

    s.append(dict(
        titel=_t("Phases L2 and L3", "Phasen L2 und L3"),
        text=rest_text,
        ziel=rest_ziel,
        fertig=lambda: _schienen_fertig(t),
        knoepfe=[(_t("Draw L2 and L3 for me", "Zeichne L2 und L3 für mich"), lambda: _schienen_zeichnen(t))]))

    # ---- 14 crossings
    s.append(dict(
        titel=_t("Where wires cross", "Wo sich Leitungen kreuzen"),
        text=_t("The L1 wire drops through the L2 and L3 rails. Wires that only cross are not connected: "
                "only corners, junctions with a dot and pins join wires. The three supplies now enter the "
                "top pins 1, 3 and 5 of the breaker.",
                "Die Leitung L1 fällt durch die Schienen L2 und L3. Leitungen, die sich nur kreuzen, sind "
                "nicht verbunden: Nur Ecken, Verbindungen mit Punkt und Anschlüsse verbinden. Die drei "
                "Phasen gehen jetzt in die oberen Anschlüsse 1, 3 und 5 des Schalters."),
        ziel=lambda: t._rect_mm(PFEIL_X, 200.0, 70.0, 160.0, pad=14),
        knoepfe=weiter()))

    # ---- 15 back to the Select tool (the last tool used was Junction: a double-click would place one)
    s.append(dict(
        titel=_t("Back to the Select tool", "Zurück zum Auswahl-Werkzeug"),
        text=_t("You are still in a placing tool: a double-click on a device would place something "
                "instead of opening it. Press Esc, or click the Select tool (the arrow at the far left of "
                "the toolbar).",
                "Du bist noch in einem Setz-Werkzeug: Ein Doppelklick auf ein Gerät würde etwas setzen, "
                "statt es zu öffnen. Drücke Esc oder klicke das Auswahl-Werkzeug (der Pfeil ganz links in "
                "der Werkzeugleiste)."),
        ziel=lambda: t._rect_werkzeug("auswahl"),
        fertig=lambda: a.aktives_werkzeug.get() == "auswahl"))

    # ---- 16 breaker
    gq, gm = GERAETE[0], GERAETE[2]
    s.append(dict(
        titel=_t("Choose your breaker", "Deinen Schutzschalter wählen"),
        text=_t("Now the real parts. Double-click the breaker Q1 and fill in MAN (manufacturer), TYP "
                "(type or order code of the 3-pole breaker you will use) and PER (what it protects, e.g. "
                "Motor feeder). Use your own part; the program only needs something there.",
                "Jetzt die echten Bauteile. Doppelklicke den Schutzschalter Q1 und fülle MAN (Hersteller), "
                "TYP (Typ oder Bestellkürzel deines 3-poligen Schutzschalters) und PER (was er schützt, "
                "z. B. Motorabgang) aus. Nimm dein eigenes Bauteil; das Programm braucht nur etwas darin."),
        dialog_text=lambda: _t("Fill in MAN, TYP and PER for your breaker, then press OK.",
                               "Fülle MAN, TYP und PER deines Schutzschalters aus und bestätige mit OK."),
        ziel=lambda: t._rect_mm(SPALTE_X - 11, gq["y"] - 17, SPALTE_X + 14, gq["y"] + 2, pad=4),
        fertig=lambda: bool(_wert(_block(t, gq), "MAN") and _wert(_block(t, gq), "TYP"))))

    # ---- 17 motor
    s.append(dict(
        titel=_t("Choose your motor", "Deinen Motor wählen"),
        text=_t("The same for the motor M1: double-click it and enter MAN (manufacturer), TYP (type, "
                "power and voltage, e.g. 0.75 kW 400 V) and PER (what it drives).",
                "Dasselbe für den Motor M1: Doppelklick, dann MAN (Hersteller), TYP (Typ, Leistung und "
                "Spannung, z. B. 0,75 kW 400 V) und PER (was er antreibt) eintragen."),
        dialog_text=lambda: _t("Fill in MAN, TYP and PER for your motor, then press OK.",
                               "Fülle MAN, TYP und PER deines Motors aus und bestätige mit OK."),
        ziel=lambda: t._rect_mm(SPALTE_X - 12, gm["y"] - 18, SPALTE_X + 15, gm["y"] + 4, pad=4),
        fertig=lambda: bool(_wert(_block(t, gm), "MAN") and _wert(_block(t, gm), "TYP"))))

    # ---- 18 parts catalogue
    def katalog_fertig():
        p = _projekt(t)
        eintraege = [e for e in (p.daten.get("bauteile") or [])
                     if any(str(e.get(k, "")).strip() for k in ("hersteller", "bestellnr", "beschreibung"))]
        return len(eintraege) >= 2

    s.append(dict(
        titel=_t("Start the parts catalogue", "Bauteilkatalog beginnen"),
        text=_t("The catalogue holds manufacturer, order number and description for every type. Choose "
                "Project > %s, press \"%s\", then fill in the order number and "
                "description for your breaker and your motor, and press OK."
                % (menu_pfad("menu.projekt.bauteile"), tr("txt.0247")),
                "Der Katalog enthält Hersteller, Bestellnummer und Beschreibung zu jedem Typ. Wähle "
                "Projekt > %s, drücke \"%s\", trage Bestellnummer und "
                "Beschreibung für Schutzschalter und Motor ein und bestätige mit OK."
                % (menu_pfad("menu.projekt.bauteile"), tr("txt.0247"))),
        ziel=lambda: t._rect_menue(1),
        fertig=katalog_fertig))

    # ---- 19 documentation
    def doku_hinweis():
        b = _berichte(t)
        if "inhalt" in b and "stueckliste" not in b:
            return _t("The parts list was not ticked. Open the window again and tick \"%s\"."
                      % tr("rep.stueckliste"),
                      "Die Stückliste war nicht angehakt. Öffne das Fenster erneut und hake \"%s\" an."
                      % tr("rep.stueckliste"))
        return ""

    s.append(dict(
        titel=_t("Table of contents and parts list", "Inhaltsverzeichnis und Stückliste"),
        text=_t("Choose Project > %s. Keep the ticked reports (cover sheet, table of contents, device "
                "list ...) and also tick \"%s\", which is the bill of materials. Press %s."
                % (tr("menu.projekt.doku"), tr("rep.stueckliste"), tr("dlg.doku.erzeugen")),
                "Wähle Projekt > %s. Lass die angehakten Berichte (Deckblatt, Inhaltsverzeichnis, "
                "Geräteliste ...) und hake zusätzlich \"%s\" an, das ist die Stückliste. Drücke %s."
                % (tr("menu.projekt.doku"), tr("rep.stueckliste"), tr("dlg.doku.erzeugen"))),
        ziel=lambda: t._rect_menue(1),
        fertig=lambda: {"inhalt", "stueckliste"} <= _berichte(t),
        hinweis=doku_hinweis))

    # ---- 20 look at the result
    gesehen = set()

    def ergebnis_fertig():
        p = _projekt(t)
        b = p.blaetter[p.aktiv].bericht
        if b in ("inhalt", "stueckliste"):
            gesehen.add(b)
        return gesehen >= {"inhalt", "stueckliste"}

    s.append(dict(
        titel=_t("Look at what was written", "Sieh dir an, was geschrieben wurde"),
        text=_t("The side bar now lists the cover sheet and the table of contents in front, your sheets in "
                "the middle and the lists behind them. Click the table of contents, then the parts list.",
                "Die Seitenleiste zeigt jetzt Deckblatt und Inhaltsverzeichnis vorn, deine Blätter in der "
                "Mitte und die Listen dahinter. Klicke das Inhaltsverzeichnis, dann die Stückliste."),
        ziel=lambda: t._rect_baum(),
        fertig=ergebnis_fertig))

    # ---- 21 done
    s.append(dict(
        titel=_t("Your project is documented", "Dein Projekt ist dokumentiert"),
        text=_t("Change a part, add a sheet or a device, then run Project > %s again: the report sheets "
                "are rebuilt each time (your own sheets stay untouched). Project > Export and compare > Export lists as Excel "
                "file... gives you the parts list for ordering. The contactor K1 has no type yet, so its row "
                "is empty: fill it in the same way.\n\nNext idea: a control circuit on the second sheet "
                "with a coil K1. Its contacts will show which sheet the coil is on."
                % tr("menu.projekt.doku"),
                "Ändere ein Bauteil, füge ein Blatt oder ein Gerät hinzu und starte Projekt > %s erneut: "
                "Die Berichtsblätter werden jedes Mal neu gebaut (deine eigenen Blätter bleiben "
                "unberührt). Projekt > Export und Vergleich > Listen als Excel-Datei exportieren... liefert dir die Stückliste "
                "zum Bestellen. Das Schütz K1 hat noch keinen Typ, seine Zeile ist deshalb leer: Trage ihn "
                "genauso ein.\n\nNächste Idee: ein Steuerstromkreis auf dem zweiten Blatt mit einer "
                "Spule K1. Ihre Kontakte zeigen, auf welchem Blatt die Spule liegt." % tr("menu.projekt.doku")),
        knoepfe=[(_t("Lesson 3: project template", "Lektion 3: Projektvorlage"), lambda: t.lektion_starten(3)),
                 (_t("Finish", "Fertig"), "ende")]))
    return s
