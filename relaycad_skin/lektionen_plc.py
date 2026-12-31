# -*- coding: utf-8 -*-
"""
relaycad_skin/lektionen_plc.py - tutorials 3 to 21: the PLC-controls series (BSD-3-Clause).

The plan is in docs/TUTORIAL_PLAN.md.  Each lesson is a short function that fills a Werkbank
(relaycad_skin/lektionen.py) with steps.  Texts are given as (English, German) pairs.

Layout convention: a lesson's devices stand in columns; inside a column every device is aligned to
the one above it, so facing pins line up and the red wires draw themselves.  Wires that cannot
(different columns, field devices) get a "draw it with the Wire tool" step that can be skipped.
"""

from relaycad.electrical.logic import verbindungspunkte
from relaycad.model.core import (BlockReferenz, Kabel, Klemme, Koordinatenfeld, Kreis, Leitung, Linie,
                                 Polylinie)
from relaycad_skin.lektionen import Geraet as G, berichte, netz_ok, projekt, sub, wert

# symbol folders
KONT = "02 Contacts and switches"
SCHUTZ = "03 Protection"
SPULE = "04 Coils and actuators"
MOTOR = "05 Motors and drives"
HALBL = "07 Semiconductors"
QUELLE = "08 Sources and transformers"
SPS = "10 PLC"
ANTR = "13 Drives and starters"
REL = "14 Relays and monitoring"
SENS = "15 Sensors and field devices"
SCHRANK = "Panel layout/01 DIN rail devices"

KURZNAMEN = {}        # lesson -> button text of "next lesson"
MENUE = {}            # lesson -> menu entry text
LEKTIONEN = {}        # lesson -> function(Werkbank)


def lektion(nr, kurz, menue):
    def dekor(f):
        LEKTIONEN[nr] = f
        KURZNAMEN[nr] = (("Lesson %d: %s" % (nr, kurz[0])), ("Lektion %d: %s" % (nr, kurz[1])))
        MENUE[nr] = (("Tutorial %d: %s" % (nr, menue[0])), ("Tutorial %d: %s" % (nr, menue[1])))
        return f
    return dekor


def _skizze(g, t):
    return t._rect_mm(*g.rahmen(), pad=4)


def _bloecke(t):
    """The devices (block references) of the open sheet."""
    return [e for e in t._liste() if isinstance(e, BlockReferenz)]


def _blatt_von(t, anfang):
    """Index of the sheet whose name starts with anfang (lower case), or None."""
    p = projekt(t)
    if p is None:
        return None
    for i, b in enumerate(p.blaetter):
        if not getattr(b, "bericht", False) and b.name.strip().lower().startswith(anfang):
            return i
    return None


def _startblatt(t):
    """Index of the sheet lesson 5 drew ("Start/stop"), or None."""
    p = projekt(t)
    if p is None:
        return None
    for i, b in enumerate(p.blaetter):
        if not getattr(b, "bericht", False) and b.name.strip().lower().startswith("start/"):
            return i
    return None


# ================================================================== 3
@lektion(3, ("project template", "Projektvorlage"), ("project template", "Projektvorlage"))
def l3(w):
    from relaycad.model import titleblock as TB
    t = w.t
    a = t.app
    z = {}
    w.intro(("Lesson 3: set up a controls project", "Lektion 3: ein Steuerungsprojekt einrichten"),
            ("In about fifteen minutes you set up the frame every later lesson builds on: a project with "
             "two sheets, the plant data, a title block and a coordinate grid. You will also learn what "
             "the parts of the screen are for.",
             "In etwa fünfzehn Minuten richtest du das Gerüst ein, auf dem alle späteren Lektionen "
             "aufbauen: ein Projekt mit zwei Blättern, die Anlagendaten, ein Schriftkopf und ein "
             "Koordinatenraster. Du lernst dabei auch, wofür die Bereiche des Bildschirms da sind."))
    w.projekt()

    def eplan():
        try:
            return bool(a._eplan())
        except Exception:
            return False

    def blatt():
        p = projekt(t)
        return p.blaetter[p.aktiv] if p is not None and p.blaetter else None

    def blattname():
        b = blatt()
        return b.name if b is not None else ""

    def art():
        b = blatt()
        return a._art_schluessel(b.art) if b is not None else ""

    def knopf_rect(name):
        """Toolbar button of the app, if it is on screen."""
        try:
            wdg = getattr(a, name)
            return t._rect(wdg) if wdg.winfo_ismapped() else None
        except Exception:
            return None

    # ---- 1 the screen
    w.info(("A project is a set of sheets", "Ein Projekt ist eine Menge von Blättern"),
           ("The list on the left holds the sheets of your project. Each row is one sheet, like one page "
            "of a paper drawing set: its number, its name, its type and, if you set one, its location in "
            "the plant. Click a row to open that sheet.",
            "Die Liste links enthält die Blätter deines Projekts. Jede Zeile ist ein Blatt, wie eine Seite "
            "eines Papier-Plansatzes: Nummer, Name, Art und, falls gesetzt, der Ort in der Anlage. Ein "
            "Klick auf eine Zeile öffnet das Blatt."),
           ziel=lambda: t._rect_baum())
    w.info(("You draw on the Page", "Gezeichnet wird auf der Seite"),
           ("The big area is the sheet itself at its real size: white paper, a grid, and a grey surround. "
            "Anything outside the white page is not printed. The Page button at the bottom is this view "
            "(it is called Model in the Classic interface style). The Layout1 button next to it is an "
            "advanced, optional print page with viewports at chosen scales. It stays blank until you add "
            "a viewport, and a normal circuit diagram never needs it, so stay on Page.",
            "Die große Fläche ist das Blatt selbst in Originalgröße: weißes Papier, ein Raster und ein "
            "grauer Rand. Alles außerhalb der weißen Seite wird nicht gedruckt. Der Knopf Seite unten ist "
            "diese Ansicht (im klassischen Oberflächenstil heißt er Modell). Der Knopf Layout1 daneben ist "
            "eine fortgeschrittene, optionale Druckseite mit Ansichtsfenstern in gewählten Maßstäben. Sie "
            "bleibt leer, bis du ein Fenster einfügst, und ein normaler Stromlaufplan braucht sie nie. "
            "Bleibe also auf Seite."),
           ziel=lambda: (a.fusszeile_zeigen(), t._rect(a.layout_switcher_frame))[1])

    # ---- 2 name and type the first sheet
    w.add(titel=_x("Name the first sheet", "Erstes Blatt benennen"),
          text=_x("Press F2 (sheet properties) and call this sheet \"Overview\". Controls projects keep "
                  "an overview sheet in front. Name sheets by what they show, never \"Sheet 4\".",
                  "Drücke F2 (Blatteigenschaften) und nenne dieses Blatt \"Übersicht\". Steuerungs"
                  "projekte haben vorn ein Übersichtsblatt. Benenne Blätter nach ihrem Inhalt, nie "
                  "\"Blatt 4\"."),
          ziel=lambda: t._rect_baum(),
          vorher=lambda: z.update(name0=blattname()),
          fertig=lambda: (blattname() != z.get("name0")
                          or blattname().strip().lower() in ("overview", "übersicht", "uebersicht")),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Give it a sheet type", "Dem Blatt eine Art geben"),
          text=_x("Press F2 again and set Type to \"Overview\". Watch the Type column of the sheet list. "
                  "The type says what the sheet is for, and it has an effect: a panel layout sheet sets "
                  "grid and snap to 10 mm, circuit diagrams and overviews use 5 mm, and only a circuit "
                  "diagram passes its coordinate grid on to new sheets.",
                  "Drücke noch einmal F2 und setze die Art auf \"Übersicht\". Achte auf die Spalte Art der "
                  "Blattliste. Die Art sagt, wofür das Blatt da ist, und sie wirkt: Ein Gestellansicht-"
                  "Blatt setzt Raster und Fang auf 10 mm, Schaltpläne und Übersichten nutzen 5 mm, und "
                  "nur ein Schaltplan gibt sein Koordinatenraster an neue Blätter weiter."),
          ziel=lambda: t._rect_baum(),
          nur_wenn=eplan,
          fertig=lambda: art() == "uebersicht",
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    def struktur():
        b = blatt()
        return (getattr(b, "funktion", ""), b.einbauort) if b is not None else ("", "")

    w.add(titel=_x("Say what and where", "Was und wo festlegen"),
          text=_x("Press F2 once more. Set Function (=) to A1 and Installation location to CAB1. A device "
                  "K1 on this sheet then has the full designation =A1+CAB1-K1 (IEC 81346). A single device "
                  "can have its own function or location: double-click it, and its window shows the full "
                  "designation.",
                  "Drücke noch einmal F2. Trage bei Funktion (=) A1 ein und bei Einbauort CAB1. Ein Gerät "
                  "K1 auf diesem Blatt hat dann das volle Kennzeichen =A1+CAB1-K1 (IEC 81346). Ein "
                  "einzelnes Gerät kann eine eigene Funktion oder einen eigenen Ort haben: Doppelklicke es, "
                  "sein Fenster zeigt das volle Kennzeichen."),
          ziel=lambda: t._rect_baum(),
          fertig=lambda: all(struktur()),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    # ---- 3 plant data
    felder = ("anlage", "kunde", "auftrag", "zeichnungsnummer", "firma", "gezeichnet")

    def daten():
        p = projekt(t)
        return tuple(str(p.daten.get(k, "")).strip() for k in felder) if p is not None else ()

    w.add(titel=_x("Fill in the plant data", "Anlagendaten eintragen"),
          text=_x("Open the Project menu and choose {menu.projekt.eigenschaften}. Fill in at least the "
                  "plant (for example Conveyor and pump station) and the customer, and your name under "
                  "{dlg.pe.f.gezeichnet} Every title block of the project shows these. If the yellow card "
                  "covers the menu, drag it aside by its text.",
                  "Öffne das Menü Projekt und wähle {menu.projekt.eigenschaften}. Trage mindestens die "
                  "Anlage (zum Beispiel Förder- und Pumpstation) und den Kunden ein, und deinen Namen "
                  "unter {dlg.pe.f.gezeichnet} Jeder Schriftkopf des Projekts zeigt sie. Verdeckt die "
                  "gelbe Karte das Menü, ziehe sie an ihrem Text zur Seite."),
          ziel=lambda: t._rect_menue(1),
          vorher=lambda: z.update(d0=daten()),
          fertig=lambda: (daten() != z.get("d0") and any(daten())) or (len(daten()) > 1 and all(daten()[:2])),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    # ---- 4 frame and title block
    def hat_schriftkopf():
        return any(TB.is_title_block(e) for e in a.layout_elemente)

    w.add(titel=_x("Add the frame and title block", "Rahmen und Schriftkopf einfügen"),
          text=_x("Press F2 and use \"Frame + title block\" in the Page setup box of the sheet properties "
                  "(or Insert > Frame + title block), then pick the built-in title block. The same box "
                  "holds the sheet size (A4, A3 ...) and the colours. The frame is the border of the sheet; "
                  "the title block is the table at its bottom right with project, title, date, drawn by, "
                  "sheet, scale and page. Most of it fills itself from the plant data.",
                  "Drücke F2 und nutze \"Rahmen + Schriftkopf\" im Bereich Seite einrichten der "
                  "Blatteigenschaften (oder Einfügen > Rahmen + Schriftkopf) und wähle dann den "
                  "eingebauten Schriftkopf. Im selben Bereich stehen Blattgröße (A4, A3 ...) und "
                  "Farben. Der Rahmen ist der Rand "
                  "des Blatts; der Schriftkopf ist die Tabelle unten rechts mit Projekt, Titel, Datum, "
                  "Gezeichnet, Blatt, Maßstab und Seite. Das meiste füllt sich aus den Anlagendaten."),
          # the Frame button is not on the toolbar in the EPLAN style: point at the Insert menu then
          ziel=lambda: knopf_rect("btn_rahmen2") or t._rect_menue("menu.einfuegen"),
          fertig=hat_schriftkopf,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("Title block fields", "Schriftkopf-Felder"),
           ("Fields such as drawn by, checked by and revision come from the plant data, so you type them "
            "once. {menu.projekt} > {menu.projekt.tbfelder} lists which fields are filled automatically and "
            "which you type by hand. Long values shrink to fit their cell.",
            "Felder wie Gezeichnet, Geprüft und Revision kommen aus den Anlagendaten, du tippst sie nur "
            "einmal. {menu.projekt} > {menu.projekt.tbfelder} zeigt, welche Felder automatisch gefüllt "
            "werden und welche du von Hand eintippst. Lange Werte werden passend verkleinert."),
           ziel=lambda: t._rect_menue(1))

    # ---- 5 a second sheet
    w.add(titel=_x("Add a second sheet", "Zweites Blatt hinzufügen"),
          text=_x("Press the + button under the sheet list (or Project > Sheets > New sheet) and name the sheet "
                  "\"24 V supply\". Lesson 4 draws on it, and every later lesson adds one more sheet to this project.",
                  "Klicke den Knopf + unter der Blattliste (oder Projekt > Blätter > Neues Blatt) und nenne das "
                  "Blatt \"24-V-Versorgung\". Lektion 4 zeichnet darauf, und jede weitere Lektion ergänzt dieses Projekt um ein Blatt."),
          ziel=lambda: t._rect_baum(),
          # two drawing sheets (report sheets such as the cover do not count); this also
          # completes when the sheet was already added in an earlier step
          fertig=lambda: projekt(t) is not None and sum(
              1 for b in projekt(t).blaetter if not getattr(b, "bericht", False)) >= 2,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("The new sheet is ready", "Das neue Blatt ist vorbereitet"),
           lambda: (_x("Look at the drawing area: the new sheet already has the frame and title block of "
                       "the first one, so every sheet looks the same. The coordinate grid was not copied "
                       "because the first sheet is an Overview; only circuit diagram sheets carry it. "
                       "You add the grid to this circuit sheet next.",
                       "Sieh dir die Zeichenfläche an: Das neue Blatt hat schon Rahmen und Schriftkopf des "
                       "ersten, so sehen alle Blätter gleich aus. Das Koordinatenraster wurde nicht "
                       "übernommen, weil das erste Blatt eine Übersicht ist; nur Schaltplanblätter tragen "
                       "es. Das Raster fügst du als Nächstes diesem Schaltplanblatt hinzu.")
                    if eplan() else
                    _x("A new sheet starts blank in the Classic interface style. Insert the frame and "
                       "title block on it the same way as before.",
                       "Im klassischen Oberflächenstil beginnt ein neues Blatt leer. Füge Rahmen und "
                       "Schriftkopf genauso ein wie vorher.")))

    # ---- 6 coordinate grid (the Electrical menu and its tools are on the Electrical schematic tab)
    w.reiter("elektro",
             ("Menus and toolbars follow the tabs above the toolbars. The {menu.elektro} menu and the "
              "electrical tools only exist on the {tb.ws.elektro} tab, so click it.",
              "Menüs und Werkzeugleisten folgen den Reitern über den Werkzeugleisten. Das Menü "
              "{menu.elektro} und die Elektro-Werkzeuge gibt es nur im Reiter {tb.ws.elektro}, also "
              "klicke ihn an."))
    w.zaehlen(("Add the coordinate grid", "Koordinatenraster hinzufügen"),
              ("The coordinate grid is the column letters and row numbers around the circuit area, like a "
               "map. It lets a cross reference say exactly where something is (\"3.C4\" = sheet 3, column "
               "C, row 4). Choose {menu.elektro} > {menu.elektro.koordinatenfeld} and place it as the "
               "status bar asks.",
               "Das Koordinatenraster sind die Spaltenbuchstaben und Zeilennummern rund um den "
               "Stromlaufbereich, wie bei einer Landkarte. Damit sagt ein Querverweis genau, wo etwas "
               "liegt (\"3.C4\" = Blatt 3, Spalte C, Zeile 4). Wähle {menu.elektro} > "
               "{menu.elektro.koordinatenfeld} und setze es, wie die Statusleiste es verlangt."),
              Koordinatenfeld, 1, key="koordinatenfeld")

    # ---- the bars at the bottom
    w.info(("The bars at the bottom: snap and grid", "Die Leisten unten: Fang und Raster"),
           ("The line of numbers shows where the mouse is (X and Y in mm), the zoom, the layer and how many "
            "objects are selected. The buttons under it are switches; blue means on. OSNAP (F3) snaps to "
            "points on objects: End, Mid, Cen, Int, Quad, Perp. SNAP (F9) snaps to the grid. "
            "ORTHO (F8) locks lines to horizontal or vertical. GRID (F7) shows the grid. Grid and snap "
            "spacing, dotted grid and line weights are in the Format menu. The button on the left hides the "
            "sheet list.",
            "Die Zahlenzeile zeigt, wo die Maus steht (X und Y in mm), den Zoom, den Layer und wie viele "
            "Objekte gewählt sind. Die Knöpfe darunter sind Schalter; blau heißt an. OSNAP (F3) rastet an "
            "Punkten von Objekten ein: End, Mid, Cen, Int, Quad, Perp. SNAP (F9) rastet am Raster ein. "
            "ORTHO (F8) zwingt Linien waagerecht oder senkrecht. RASTER (F7) zeigt das Raster. Rasterweite, "
            "Fangweite, Punktraster und Linienstärken stehen im Menü Format. Der Knopf links blendet die "
            "Blattliste aus."),
           ziel=lambda: (a.fusszeile_zeigen(), t._rect(a._statusbar_frame))[1])
    w.info(("The command line", "Die Befehlszeile"),
           ("Below the view buttons is the command line. You can type a command or exact coordinates there "
            "(for example 100,50 and Enter) instead of clicking. The blue text next to it always says what "
            "the tool you chose expects next, so read it when you are unsure what to click. "
            "Press F1 for the list of all commands.",
            "Unter den Ansichtsknöpfen steht die Befehlszeile. Dort kannst du statt zu klicken einen Befehl "
            "oder genaue Koordinaten eintippen (zum Beispiel 100,50 und Eingabe). Der blaue Text daneben "
            "sagt immer, was das gewählte Werkzeug als Nächstes erwartet; lies ihn, wenn du nicht weißt, "
            "was du anklicken sollst. F1 zeigt alle Befehle."),
           ziel=lambda: t._rect(a.frame_eingabe))

    def formen():
        from relaycad.model.core import Linie, Polylinie, Rechteck
        return sum(1 for e in t._liste() if isinstance(e, (Linie, Rechteck, Polylinie)))

    skip = [(_x("Skip this step", "Schritt überspringen"), "weiter")]
    w.add(titel=_x("Type a line", "Eine Linie eintippen"),
          text=_x("Try it. Click in the command line, type L and press Enter. Then type 100,50 and Enter "
                  "for the start point, and @50,0 and Enter for the end: 50 to the right of the start, 0 "
                  "up. The @ means \"from the last point\". Press Esc when the line is there.",
                  "Probiere es aus. Klicke in die Befehlszeile, tippe L und drücke Eingabe. Tippe dann "
                  "100,50 und Eingabe für den Startpunkt und @50,0 und Eingabe für das Ende: 50 nach "
                  "rechts vom Start, 0 nach oben. Das @ heißt \"vom letzten Punkt aus\". Drücke Esc, "
                  "wenn die Linie da ist."),
          ziel=lambda: t._rect(a.frame_eingabe),
          vorher=lambda: z.update(f0=formen()),
          fertig=lambda: formen() > z.get("f0", 0),
          knoepfe=skip)
    w.add(titel=_x("Type a rectangle", "Ein Rechteck eintippen"),
          text=_x("Type REC and Enter, then 100,80 and Enter for the first corner, then 40,20 and Enter. "
                  "The second pair is width and height, not a position. Other short forms follow the "
                  "same idea: CIRCLE, PL, T for text, M to move, CO to copy.",
                  "Tippe REC und Eingabe, dann 100,80 und Eingabe für die erste Ecke, dann 40,20 und "
                  "Eingabe. Das zweite Paar ist Breite und Höhe, keine Position. Andere Kurzformen "
                  "folgen derselben Idee: CIRCLE, PL, T für Text, M zum Verschieben, CO zum Kopieren."),
          ziel=lambda: t._rect(a.frame_eingabe),
          vorher=lambda: z.update(f1=formen()),
          fertig=lambda: formen() > z.get("f1", 0),
          knoepfe=skip)
    w.add(titel=_x("Undo by typing", "Per Eingabe zurücknehmen"),
          text=_x("Remove your two test shapes so the sheet stays empty for lesson 4: type U and Enter, "
                  "and once more. U is the short form of UNDO, the same as Ctrl+Z.",
                  "Entferne deine beiden Testformen, damit das Blatt für Lektion 4 leer bleibt: Tippe U "
                  "und Eingabe, und noch einmal. U ist die Kurzform von UNDO, wie Strg+Z."),
          ziel=lambda: t._rect(a.frame_eingabe),
          nur_wenn=lambda: formen() > z.get("f0", 0),
          fertig=lambda: formen() <= z.get("f0", 0),
          knoepfe=skip)
    w.info(("The full command list", "Die vollständige Befehlsliste"),
           ("Press F1 now (or Help > Keyboard shortcuts and commands). The window lists every command with "
            "its short forms and has a search box. The guide docs/COMMAND_LINE.md covers typing exact "
            "sizes in more detail: relative points, length and angle (50<90) and exact positions.",
            "Drücke jetzt F1 (oder Hilfe > Tastenkürzel und Befehle). Das Fenster listet jeden Befehl "
            "mit seinen Kurzformen und hat ein Suchfeld. Die Anleitung docs/COMMAND_LINE.md beschreibt "
            "die Eingabe genauer Maße ausführlicher: relative Punkte, Länge und Winkel (50<90) und "
            "genaue Positionen."))

    # ---- 7 naming scheme and the device navigator
    w.info(("A designation scheme", "Ein Betriebsmittelkennzeichen-Schema"),
           ("Agree the letters once and keep them: Q = breakers and motor protection, K = contactors and "
            "relays, F = fuses and overloads, M = motors, S = push buttons and switches, B = sensors, "
            "H = lamps, X = terminals, A = PLC and drive modules, G = power supplies, Y = valves. "
            "Number inside each letter (K1, K2 ...). {menu.projekt} > {menu.projekt.nummerieren} can do the "
            "counting for you.",
            "Einigt euch einmal auf die Buchstaben und bleibt dabei: Q = Schutzschalter und "
            "Motorschutz, K = Schütze und Relais, F = Sicherungen und Überlastrelais, M = Motoren, "
            "S = Taster und Schalter, B = Sensoren, H = Leuchten, X = Klemmen, A = SPS und Antriebs"
            "module, G = Netzteile, Y = Ventile. Nummeriere in jedem Buchstaben (K1, K2 ...). "
            "{menu.projekt} > {menu.projekt.nummerieren} übernimmt das Zählen."))

    def navigator_rect():
        try:
            gt = a.seitenleiste.geraete_tree
            return t._rect(gt.master) if gt is not None and gt.winfo_ismapped() else None
        except Exception:
            return None

    w.add(titel=_x("The device navigator", "Der Geräte-Navigator"),
          text=_x("This list under the sheets shows the devices on the open sheet, with their tag and "
                  "type, sorted K1, K2, K10. It is empty now. From the next lesson on it fills as you "
                  "place devices, and a double-click on a device selects it and brings it to the middle "
                  "of the drawing.",
                  "Diese Liste unter den Blättern zeigt die Geräte des geöffneten Blatts mit Kennzeichen "
                  "und Typ, sortiert K1, K2, K10. Sie ist jetzt leer. Ab der nächsten Lektion füllt sie "
                  "sich beim Platzieren, und ein Doppelklick auf ein Gerät wählt es aus und holt es in "
                  "die Mitte der Zeichnung."),
          ziel=navigator_rect, nur_wenn=lambda: eplan() and navigator_rect() is not None,
          knoepfe=w.weiter())

    w.ende(("Your template is ready", "Deine Vorlage steht"),
           ("You have a project with an Overview sheet and a circuit sheet, plant data, a title block and "
            "a coordinate grid. Save the project (Ctrl+S). Keep it open: from here on every lesson adds one "
            "sheet to this project, so at the end you have a complete drawing set. Next: the 24 V DC supply "
            "that every control circuit hangs on.",
            "Du hast ein Projekt mit Übersichtsblatt und Schaltplanblatt, Anlagendaten, Schriftkopf und "
            "Koordinatenraster. Speichere das Projekt (Strg+S). Lass es offen: Ab jetzt ergänzt jede Lektion "
            "dieses Projekt um ein Blatt, am Ende hast du einen kompletten Plansatz. Als Nächstes: die "
            "24-V-DC-Versorgung, an der jeder Steuerstromkreis hängt."), 4)


def _en():
    from relaycad_skin.tutorial import SPRACHE
    return SPRACHE["aktuell"] != "de"


def _x(en, de):
    return sub(en if _en() else de)


# ================================================================== 4
@lektion(4, ("24 V DC supply", "24-V-DC-Versorgung"), ("24 V supply", "24-V-Versorgung"))
def l4(w):
    t = w.t
    w.intro(("Lesson 4: the 24 V DC supply", "Lektion 4: die 24-V-DC-Versorgung"),
            ("Almost every PLC panel hangs on a 24 V DC supply: a breaker, a power supply, a fuse per "
             "branch. You draw it, then let RelayCAD list the potentials. About ten minutes.",
             "Fast jeder SPS-Schrank hängt an einer 24-V-DC-Versorgung: Schutzschalter, Netzteil, eine "
             "Sicherung je Abgang. Du zeichnest sie und lässt dir die Potentiale auflisten. Etwa zehn "
             "Minuten."))
    w.projekt()
    w.blatt("24 V supply", "24-V-Versorgung")
    w.blockleiste()
    liste = [G(SCHUTZ, "Circuit breaker 2-pole", "Q1", "C6"),
             G(QUELLE, "Power supply AC-DC", "G1", "24 V 10 A"),
             G(SCHUTZ, "Fuse 1-pole", "F1", "6 A"),
             G(SPULE, "Indicator Lamp", "H1", "24 V")]
    w.geraete(liste, (60.0,), 160.0)
    q10, g1 = liste[0], liste[1]
    z = {"n": 0, "weg": False}

    def geloescht_und_zurueck():
        n = t._anzahl_leitungen()
        z["weg"] = z["weg"] or n < z["n"]
        return z["weg"] and n >= z["n"]

    w.add(titel=_x("Delete a wire that drew itself", "Eine selbst gezeichnete Leitung löschen"),
          text=_x("Click one of the red wires and press Delete. It stays deleted until you move one of its "
                  "two symbols. Now press Ctrl+Z to get it back.",
                  "Klicke eine der roten Leitungen an und drücke Entf. Sie bleibt gelöscht, bis du eines der "
                  "beiden Symbole verschiebst. Drücke jetzt Strg+Z, um sie zurückzuholen."),
          ziel=lambda: t._rect_mm(*g1.rahmen(), pad=12),
          vorher=lambda: z.update(n=t._anzahl_leitungen(), weg=False),
          fertig=geloescht_und_zurueck,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.drahtschritt(("Join the neutral", "Neutralleiter verbinden"),
                   ("The power supply's N input is 6 mm to the right of the breaker's second pole, so no "
                    "wire drew itself. Click the Wire tool, then pin 4 of Q1, then pin N of G1.",
                    "Der N-Anschluss des Netzteils liegt 6 mm rechts vom zweiten Pol des Schalters, deshalb "
                    "entstand keine Leitung. Klicke das Leitungs-Werkzeug, dann Anschluss 4 von Q1, dann "
                    "Anschluss N von G1."),
                   1, (q10.x, g1.y - 5, g1.x + 10, q10.y), "leitung")
    w.auswahl()
    h1 = liste[3]
    w.add(titel=_x("Move a symbol, the wires follow", "Symbol verschieben, Leitungen folgen"),
          text=_x("Drag the lamp H1 a few squares to the right. Its wires stay connected and bend to follow "
                  "it. Ctrl+Z puts it back.",
                  "Ziehe die Lampe H1 ein paar Kästchen nach rechts. Ihre Leitungen bleiben angeschlossen und "
                  "knicken mit. Strg+Z setzt sie zurück."),
          ziel=lambda: t._rect_mm(*h1.rahmen(), pad=12),
          vorher=lambda: z.update(x=h1.x),
          fertig=lambda: abs(h1.x - z["x"]) > 2.0,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Colour a whole wire", "Eine ganze Leitung färben"),
          text=_x("Double-click the wire you drew on N and pick black. Every wire and junction dot connected "
                  "to it turns black too.",
                  "Doppelklicke die Leitung, die du an N gezeichnet hast, und wähle Schwarz. Alle damit "
                  "verbundenen Leitungen und Verbindungspunkte werden ebenfalls schwarz."),
          ziel=lambda: t._rect_mm(*g1.rahmen(), pad=12),
          fertig=lambda: any(isinstance(e, Leitung) and str(e.farbe).lower() == "#000000"
                             for e in t.app.elemente),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("+24V and 0V", "+24V und 0V"),
           ("The + output of G1 feeds the 24 V rail, the - output is 0 V. Protect every branch (PLC, "
            "outputs, field devices) with its own fuse or breaker, like F1 here, so one fault does not "
            "take the whole supply down. In larger drawings the rails are cross-reference arrows named "
            "+24V and 0V, as you did with L1 L2 L3 in lesson 2.",
            "Der +-Ausgang von G1 speist die 24-V-Schiene, der --Ausgang ist 0 V. Sichere jeden Abgang "
            "(SPS, Ausgänge, Feldgeräte) einzeln ab, wie hier F1, damit ein Fehler nicht die ganze "
            "Versorgung abschaltet. In größeren Plänen sind die Schienen Querverweis-Pfeile mit den "
            "Namen +24V und 0V, wie du es in Lektion 2 mit L1 L2 L3 gemacht hast."),
           ziel=lambda: t._rect_mm(*g1.rahmen(), pad=6))
    w.bericht(["potenziale"], ("List the potentials", "Potentiale auflisten"))
    w.ende(("The supply is documented", "Die Versorgung ist dokumentiert"),
           ("The potential overview lists which devices sit on which potential. Next: a start/stop "
            "circuit with a latching contactor.",
            "Die Potenzialübersicht zeigt, welche Geräte an welchem Potential hängen. Als Nächstes: ein "
            "Start/Stopp-Stromkreis mit selbsthaltendem Schütz."), 5)


# ================================================================== 5
@lektion(5, ("start/stop circuit", "Start/Stopp-Stromkreis"), ("start/stop circuit", "Selbsthaltung"))
def l5(w):
    t = w.t
    w.intro(("Lesson 5: start/stop with a latching contactor", "Lektion 5: Start/Stopp mit Selbsthaltung"),
            ("The classic control circuit: an emergency stop, a stop button, the overload contact and a "
             "start button with a seal-in contact that holds the coil. About fifteen minutes.",
             "Der Klassiker: Not-Aus, Aus-Taster, Überlastkontakt und ein Start-Taster mit "
             "Selbsthaltekontakt, der die Spule hält. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Start/stop", "Start/Stopp")
    w.blockleiste()
    spalte = [G(KONT, "Emergency stop", "S0"),
              G(KONT, "NC  push-button switch", "S2"),
              G(KONT, "NO push-button switch", "S1"),
              G(ANTR, "Overload relay contact NC", "F2"),
              G(SPULE, "Coil", "K1")]
    w.geraete(spalte, (50.0,), 170.0)
    k1 = G(KONT, "NO contact", "K1", spalte=1, x=spalte[2].x + 25, y=spalte[2].y)
    w.geraete([k1], (50.0, 75.0), 170.0, draehte=False)
    # the main device of the overload contact, left of the circuit: lesson 6 copies it with the rest
    f2 = G(ANTR, "Overload relay 3-pole", "F2", spalte=2, x=15.0, y=spalte[3].y)
    w.geraete([f2], (50.0, 75.0, 15.0), 170.0, draehte=False)
    s1 = spalte[2]
    w.drahtschritt(("Close the seal-in loop", "Selbsthalteschleife schließen"),
                   ("The seal-in contact K1 sits beside the start button S1. Click the Wire tool and join "
                    "its two pins to the matching pins of S1: top to top, bottom to bottom. When S1 is "
                    "released, K1's own contact keeps the coil on.",
                    "Der Selbsthaltekontakt K1 steht neben dem Start-Taster S1. Klicke das Leitungs-"
                    "Werkzeug und verbinde seine beiden Anschlüsse mit denen von S1: oben mit oben, unten "
                    "mit unten. Lässt du S1 los, hält der eigene Kontakt K1 die Spule."),
                   2, (s1.x, s1.y - 15, k1.x, s1.y), "leitung")
    w.auswahl()
    w.info(("Contacts know their coil", "Kontakte kennen ihre Spule"),
           ("Both parts are called K1, so RelayCAD links them. The small numbers in brackets are the "
            "links: under the coil, the sheets where its contacts are; at the contact, the sheet where "
            "its coil is. RelayCAD writes them by itself. If you would rather see every contact listed "
            "under the coil, double-click the coil and set Display to Contact mirror below. The "
            "emergency stop S0 and the stop button S2 are normally closed: wire-break safe, the circuit "
            "drops out if a wire fails.",
            "Beide Teile heißen K1, deshalb verknüpft RelayCAD sie. Die kleinen Zahlen in Klammern sind "
            "diese Verknüpfungen: unter der Spule die Blätter ihrer Kontakte, am Kontakt das Blatt "
            "seiner Spule. RelayCAD schreibt sie selbst. Willst du lieber jeden Kontakt unter der Spule "
            "aufgelistet sehen, doppelklicke die Spule und stelle Darstellung auf Kontaktspiegel unten. "
            "Not-Aus S0 und Aus-Taster S2 sind Öffner: drahtbruchsicher, der Stromkreis fällt bei einem "
            "Leitungsfehler ab."),
           ziel=lambda: t._rect_mm(spalte[-1].rahmen()[0] - 4, spalte[-1].rahmen()[1] - 40,
                                   spalte[-1].rahmen()[2] + 30, spalte[-1].rahmen()[3] + 2, pad=4))
    w.ende(("A latching circuit", "Eine Selbsthalteschaltung"),
           ("You have the building block of every motor starter. Next: relay logic with a selector "
            "switch and timers.",
            "Du hast den Baustein jedes Motorstarters. Als Nächstes: Relaislogik mit Wahlschalter und "
            "Zeitgliedern."), 6)


# ================================================================== 6
@lektion(6, ("second motor", "Zweiter Motor"), ("copy and renumber", "Kopieren, nummerieren"))
def l6(w):
    t = w.t
    a = t.app
    z = {"c0": None}
    w.intro(("Lesson 6: a second motor", "Lektion 6: ein zweiter Motor"),
            ("The plant has two motors with the same start/stop circuit, and you do not draw it twice. "
             "You copy the circuit from lesson 5 onto a new sheet, let RelayCAD renumber the devices, "
             "fill in a type, and add an on-delay timer: motor 2 may only start once motor 1 has run for "
             "5 seconds. You finish with a complete circuit, supply included. About twenty minutes.",
             "Die Anlage hat zwei Motoren mit demselben Start/Stopp-Kreis, und du zeichnest ihn nicht "
             "zweimal. Du kopierst den Kreis aus Lektion 5 auf ein neues Blatt, lässt die Geräte von "
             "RelayCAD umnummerieren, trägst einen Typ ein und ergänzt ein Zeitrelais: Motor 2 darf erst "
             "starten, wenn Motor 1 seit 5 Sekunden läuft. Am Ende steht ein vollständiger Stromkreis samt "
             "Einspeisung. Etwa zwanzig Minuten."))
    w.projekt()

    def hat_start():
        return _startblatt(t) is not None

    def kopiert():
        zw = getattr(a, "_clipboard", None) or []
        return zw is not z["c0"] and len(zw) >= 6

    w.add(titel=_x("Lesson 5 first", "Erst Lektion 5"),
          text=_x("This lesson copies the start/stop circuit, and there is no \"Start/stop\" sheet in the "
                  "project yet. Do lesson 5 first, or skip this step and copy any circuit of your own.",
                  "Diese Lektion kopiert den Start/Stopp-Kreis, und im Projekt gibt es noch kein Blatt "
                  "\"Start/Stopp\". Mache erst Lektion 5 oder überspringe den Schritt und kopiere einen "
                  "eigenen Kreis."),
          nur_wenn=lambda: not hat_start(),
          fertig=hat_start,
          knoepfe=[(_x("Lesson 5: start/stop", "Lektion 5: Start/Stopp"), lambda: t.lektion_starten(5)),
                   (_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Copy the circuit", "Den Kreis kopieren"),
          text=_x("Click the sheet \"Start/stop\" in the sheet list. With the Select tool drag a window "
                  "from left to right around the whole circuit, from S0 down to the K1 coil, with its "
                  "seal-in contact and the overload relay F2 on the left. Left to right selects only what lies fully inside, so the frame stays "
                  "out. Then press Ctrl+C.",
                  "Klicke in der Blattliste auf das Blatt \"Start/Stopp\". Ziehe mit dem Auswahl-Werkzeug "
                  "ein Fenster von links nach rechts um den ganzen Kreis, von S0 bis zur Spule K1, mit "
                  "ihrem Selbsthaltekontakt und dem Überlastrelais F2 links. Von links nach rechts wird nur gewählt, was ganz darin "
                  "liegt, der Rahmen bleibt also draußen. Drücke dann Strg+C."),
          ziel=lambda: t._rect_baum(),
          nur_wenn=hat_start,
          vorher=lambda: z.update(c0=getattr(a, "_clipboard", None)),
          fertig=kopiert,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.blatt("Second motor", "Zweiter Motor")
    w.blockleiste()
    kg = G(SPULE, "Coil", "K1")
    kg.laden(a)

    def spulen():
        return [e for e in _bloecke(t) if e.block_name == kg.block]

    def spule_rect():
        s_ = spulen()
        return t._rect_mm(s_[0].x - 14, s_[0].y - 36, s_[0].x + 14, s_[0].y + 8, pad=4) if s_ else None

    w.add(titel=_x("Paste the circuit", "Den Kreis einfügen"),
          text=_x("Press Ctrl+V. The copy hangs on the mouse. Click in the left part of the sheet to drop "
                  "it; keep the right half and a strip above and below free, the next steps need them. Devices "
                  "and wires come together.",
                  "Drücke Strg+V. Die Kopie hängt an der Maus. Klicke im linken Teil des Blatts, um sie "
                  "abzulegen; lass die rechte Hälfte und oben und unten einen Streifen frei, die nächsten "
                  "Schritte brauchen sie. Geräte und Leitungen kommen zusammen."),
          nur_wenn=hat_start,
          fertig=lambda: len(_bloecke(t)) >= 6,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("The devices renumbered themselves", "Die Geräte haben sich selbst umnummeriert"),
           lambda: _x("The copy has new device names, so no two devices in the project share a name: %s. "
                      "RelayCAD takes the next free number of each letter. Look at the device list under "
                      "the sheets and at the status line. Project > Devices and terminals > Number devices automatically does the "
                      "same for a whole project."
                      % (", ".join(sorted({wert(b, "IND") for b in _bloecke(t) if wert(b, "IND")})) or "-"),
                      "Die Kopie hat neue Gerätenamen, damit kein Name im Projekt doppelt vorkommt: %s. "
                      "RelayCAD nimmt je Buchstabe die nächste freie Nummer. Sieh in die Geräteliste unter "
                      "den Blättern und in die Statuszeile. Projekt > Geräte und Klemmen > Geräte automatisch nummerieren "
                      "macht dasselbe für ein ganzes Projekt."
                      % (", ".join(sorted({wert(b, "IND") for b in _bloecke(t) if wert(b, "IND")})) or "-")),
           ziel=lambda: t._rect_baum())
    w.add(titel=_x("Fill in the type", "Den Typ eintragen"),
          text=_x("Press Esc for the Select tool, then double-click the coil of the copy and enter its TYP, "
                  "the order code of the contactor, for example LC1D09. The parts list will use it in a "
                  "later lesson.",
                  "Drücke Esc für das Auswahl-Werkzeug, doppelklicke dann die Spule der Kopie und trage ihren "
                  "TYP ein, die Bestellnummer des Schützes, zum Beispiel LC1D09. Die Stückliste nutzt ihn in "
                  "einer späteren Lektion."),
          dialog_text=_x("Fill in Type, then press OK.", "Fülle Typ aus und bestätige mit OK."),
          ziel=spule_rect,
          nur_wenn=lambda: bool(spulen()),
          fertig=lambda: any(wert(e, "TYP") for e in spulen()),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    timer = [G(KONT, "NO contact", "K1", x=215.0, y=100.0),
             G(SPULE, "Coil with pull-in delay", "K3", "5 s", x=215.0, y=30.0)]
    w.geraete(timer, (215.0,), 170.0)           # far right: the pasted circuit sits in the left third
    w.info(("An on-delay timer", "Ein anzugsverzögertes Zeitrelais"),
           ("K3 pulls in 5 seconds after its coil gets voltage. The contact above it, K1, belongs to the "
            "contactor of motor 1 on the Start/stop sheet: when motor 1 runs, K3 counts. Next you put "
            "K3's own contact into the circuit of motor 2, so that motor 2 cannot start before K3 has "
            "timed out. The two motors then never draw their inrush current at the same moment.",
            "K3 zieht 5 Sekunden nach Spannungszuschaltung an. Der Kontakt darüber, K1, gehört zum Schütz "
            "von Motor 1 auf dem Blatt Start/Stopp: Läuft Motor 1, zählt K3. Als Nächstes setzt du den "
            "Kontakt von K3 in den Stromkreis von Motor 2, sodass Motor 2 nicht starten kann, bevor K3 "
            "abgelaufen ist. So ziehen die Motoren nie im selben Moment ihren Anlaufstrom."),
           ziel=lambda: t._rect_mm(*timer[1].rahmen(), pad=8))

    # where the pasted circuit ended up is the user's choice, so everything from here is measured
    ueberlast = G(ANTR, "Overload relay contact NC", "F2")
    ueberlast.laden(a)

    def orte():
        """Pins of the sheet and the places that follow from them; None without the pasted circuit."""
        spule = spulen()
        relais = [e for e in _bloecke(t) if e.block_name == ueberlast.block]
        if not spule or not relais:
            return None
        pins = {}
        for b in _bloecke(t):
            for v in verbindungspunkte([b]):
                pins["%s:%s" % (wert(b, "IND"), v.wert)] = (v.x, v.y)
        k, f = wert(spule[0], "IND"), wert(relais[0], "IND")
        noetig = [k + ":A1", k + ":A2", f + ":96", "K1:13", "K3:A2"]
        if any(n not in pins for n in noetig):
            return None
        x = spule[0].x
        oben = max((p for p in pins.items() if abs(p[1][0] - x) < 0.5), key=lambda p: p[1][1])
        return dict(k=k, f=f, pins=pins, x=x, oben=oben[0], a2=pins[k + ":A2"], k13=pins["K1:13"],
                    t2=pins["K3:A2"], kontakt=(x, round((pins[f + ":96"][1] + pins[k + ":A1"][1]) / 10.0) * 5.0),
                    yo=max(oben[1][1], pins["K1:13"][1]) + 10, yu=max(2.5, min(pins[k + ":A2"][1], pins["K3:A2"][1]) - 5),
                    xp=max(10.0, x - 25))

    def freigabe():
        o = orte()
        return None if o is None else [{o["f"] + ":96", "K3:67"}, {"K3:68", o["k"] + ":A1"}]

    def freigabe_setzen():
        o = orte()
        if o is not None:
            G(KONT, "NO contact on-delay", "K3", x=o["kontakt"][0], y=o["kontakt"][1]).setzen(t)

    def freigabe_rect():
        o = orte()
        if o is None:
            return None
        x, y = o["kontakt"]
        return t._rect_mm(x - 8, y - 8, x + 8, y + 8, pad=4)

    def name(schluessel, sonst):
        o = orte()
        return o[schluessel] if o else sonst

    w.add(titel=_x("Let the timer act on motor 2", "Das Zeitrelais auf Motor 2 wirken lassen"),
          text=lambda: _x("From the folder \"%s\" take \"NO contact on-delay\" and drop it onto the wire "
                          "between the overload contact %s and the coil %s. Name it K3. The wire opens up and "
                          "the contact connects itself: now %s can only pull in once K3 has timed out."
                          % (KONT, name("f", "F3"), name("k", "K2"), name("k", "K2")),
                          "Nimm aus dem Ordner \"%s\" den \"NO contact on-delay\" und lege ihn auf die "
                          "Leitung zwischen dem Überlastkontakt %s und der Spule %s. Nenne ihn K3. Die "
                          "Leitung öffnet sich und der Kontakt schließt sich selbst an: %s kann jetzt erst "
                          "anziehen, wenn K3 abgelaufen ist."
                          % (KONT, name("f", "F3"), name("k", "K2"), name("k", "K2"))),
          ziel=freigabe_rect,
          nur_wenn=lambda: orte() is not None and not netz_ok(t._liste(), freigabe()),
          fertig=lambda: orte() is not None and netz_ok(t._liste(), freigabe()),
          knoepfe=[(_x("Place it for me", "Für mich platzieren"), freigabe_setzen),
                   (_x("Skip this step", "Schritt überspringen"), "weiter")])

    def pfeilorte():
        o = orte()
        return None if o is None else [("L1", o["xp"], o["yo"], 0), ("N", o["xp"], o["yu"], 0)]

    w.pfeile(("The supply", "Die Einspeisung"),
             ("A circuit without its supply is only half a drawing. Choose {menu.elektro} > "
              "{menu.elektro.querverweis} and place an incoming arrow L1 above the circuit and an incoming "
              "arrow N below it, both at its left. Tick Handover / external on each.",
              "Ein Stromkreis ohne Einspeisung ist nur eine halbe Zeichnung. Wähle {menu.elektro} > "
              "{menu.elektro.querverweis} und setze links einen ankommenden Pfeil L1 über den Stromkreis "
              "und einen ankommenden Pfeil N darunter. Hake bei beiden Übergabe / extern an."),
             pfeilorte,
             ("Type the name, tick Handover / external, then press OK.",
              "Namen eintippen, Übergabe / extern anhaken, OK."))

    def versorgung():
        o = orte()
        if o is None:
            return None
        return [{"@L1", o["oben"], "K1:13"}, {"@N", o["k"] + ":A2", "K3:A2"}]

    def versorgungswege():
        o = orte()
        if o is None:
            return None
        x, yo, yu = o["x"], o["yo"], o["yu"]
        (kx, ky), (tx, ty) = o["k13"], o["t2"]
        start = o["xp"] + 5
        return [[(start, yo), (x, yo), o["pins"][o["oben"]]], [(x, yo), (kx, yo), (kx, ky)],
                [(start, yu), (x, yu), o["a2"]], [(x, yu), (tx, yu), (tx, ty)]]

    w.netz(("Connect both branches", "Beide Zweige anschließen"),
           ("Both branches hang between L1 and N. With the Wire tool join L1 to the top of the emergency "
            "stop and to pin 13 of K1. Then join N to the lower pin A2 of both coils.",
            "Beide Zweige hängen zwischen L1 und N. Verbinde mit dem Leitungs-Werkzeug L1 mit dem oberen "
            "Anschluss des Not-Aus und mit Anschluss 13 von K1. Verbinde dann N mit dem unteren Anschluss "
            "A2 beider Spulen."),
           versorgung, versorgungswege)
    w.info(("Contacts and coils across sheets", "Kontakte und Spulen über Blätter hinweg"),
           ("Look at the contact K1 here: its reference names the sheet and column of the K1 coil on the "
            "other sheet, and the numbers under that coil now include this sheet. Open the Start/stop "
            "sheet and see it. Wherever you draw a device with the same name, RelayCAD keeps both sides "
            "in step.",
            "Sieh dir den Kontakt K1 hier an: Seine Referenz nennt Blatt und Spalte der Spule K1 auf dem "
            "anderen Blatt, und die Zahlen unter jener Spule nennen jetzt auch dieses Blatt. Öffne das Blatt "
            "Start/Stopp und sieh nach. Überall, wo du ein Gerät mit demselben Namen zeichnest, hält "
            "RelayCAD beide Seiten im Takt."),
           ziel=lambda: t._rect_mm(*timer[0].rahmen(), pad=8))
    w.ende(("A second motor, the quick way", "Der zweite Motor, auf die schnelle Art"),
           ("You copied a whole circuit across sheets, it renumbered itself, a contact on this sheet "
            "points back at a coil on another, and the timer decides when motor 2 may start. Next: forward "
            "and reverse with two contactors.",
            "Du hast einen ganzen Kreis über Blätter kopiert, er hat sich selbst umnummeriert, ein Kontakt "
            "auf diesem Blatt zeigt auf eine Spule auf einem anderen, und das Zeitrelais bestimmt, wann "
            "Motor 2 starten darf. Als Nächstes: Rechts- und Linkslauf mit zwei Schützen."), 7)


# ================================================================== 7
@lektion(7, ("forward / reverse", "Rechts-/Linkslauf"), ("reversing starter", "Wendestarter"))
def l7(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 7: forward and reverse", "Lektion 7: Rechts- und Linkslauf"),
            ("Two contactors, one motor. K5 swaps two phases to turn it the other way, and an electrical "
             "interlock makes sure K4 and K5 can never be on together. On the way you duplicate a device "
             "with Ctrl+D, see what the numbers under a coil are for, number the wires and run the "
             "project check. About twenty minutes.",
             "Zwei Schütze, ein Motor. K5 vertauscht zwei Phasen für die Gegenrichtung, und eine "
             "elektrische Verriegelung verhindert, dass K4 und K5 zugleich anziehen. Unterwegs "
             "duplizierst du ein Gerät mit Strg+D, siehst, wofür die Zahlen unter einer Spule da "
             "sind, nummerierst die Leitungen und startest die Projektprüfung. Etwa zwanzig Minuten."))
    w.projekt()
    w.blatt("Forward/reverse", "Rechts/Links")
    w.blockleiste()
    p = [G(SCHUTZ, "Circuit breaker 3-pole", "Q2", "C16"), G(KONT, "NO contact 3-pole", "K4"),
         G(MOTOR, "Motor 3 phase", "M1", "0.75 kW")]
    w.geraete(p, (30.0,), 160.0)
    k2 = G(KONT, "NO contact 3-pole", "K5", spalte=1, x=70.0, y=p[1].y)
    k2.laden(a)
    w.alle.append(k2)
    def k2_fertig():
        b_ = k2.finden(t)
        return b_ is not None and wert(b_, "IND") == "K5"

    w.add(titel=_x("Duplicate the contactor", "Das Schütz duplizieren"),
          text=_x("The reverse contactor is the same device again, so do not fetch it from the symbol bar. "
                  "Press Esc, click the K4 power contact, press Ctrl+D (Edit > Duplicate) and drag the copy "
                  "into the yellow ring, level with K4. A lone contact keeps the name of its coil (it "
                  "still belongs to K4), so double-click the copy and change the device tag to K5.",
                  "Das Wendeschütz ist dasselbe Gerät noch einmal, hole es also nicht aus der "
                  "Symbolleiste. Drücke Esc, klicke den Leistungskontakt K4, drücke Strg+D (Bearbeiten > "
                  "Duplizieren) und ziehe die Kopie in den gelben Ring, auf Höhe von K4. Ein einzelner "
                  "Kontakt behält den Namen seiner Spule (er gehört ja noch zu K4), also doppelklicke die "
                  "Kopie und ändere das Gerätekennzeichen auf K5."),
          dialog_text=_x("Type K5 as Device tag, then press OK.",
                         "Trage K5 als Gerätekennzeichen ein und bestätige mit OK."),
          ziel=lambda: t._rect_mm(*k2.rahmen(), pad=6),
          nur_wenn=lambda: not k2_fertig(),
          fertig=k2_fertig,
          knoepfe=[(_x("Place it for me", "Für mich platzieren"), lambda: k2.setzen(t))])
    c1 = [G(KONT, "NC contact", "K5", spalte=2, x=130.0, y=140.0), G(SPULE, "Coil", "K4", spalte=2)]
    c2 = [G(KONT, "NC contact", "K4", spalte=3, x=170.0, y=140.0), G(SPULE, "Coil", "K5", spalte=3)]
    w.geraete(c1 + c2, (30.0, 70.0, 130.0, 170.0), 160.0)
    m = p[2]
    w.drahtschritt(("Swap two phases", "Zwei Phasen vertauschen"),
                   ("Join K5's bottom pins to the motor, but swap two of them: pin 2 to motor W1 and pin 6 "
                    "to motor U1, pin 4 to V1 as before. A swap of any two phases reverses the field.",
                    "Verbinde die unteren Anschlüsse von K5 mit dem Motor, aber vertausche zwei: Anschluss 2 "
                    "an Motor W1 und Anschluss 6 an Motor U1, Anschluss 4 wie bisher an V1. Das Vertauschen "
                    "zweier Phasen kehrt das Drehfeld um."),
                   3, (k2.x, m.y, m.x + 12, k2.y), "leitung")
    w.auswahl()
    w.info(("The interlock", "Die Verriegelung"),
           ("The NC contact of K5 sits in the coil circuit of K4, and the NC of K4 in the circuit of K5. "
            "Whichever pulls in first opens the path to the other. Never rely only on the push-button "
            "interlock: the contactors themselves must lock each other out.",
            "Der Öffner von K5 liegt im Spulenkreis von K4, der Öffner von K4 im Kreis von K5. Wer "
            "zuerst anzieht, öffnet den Weg zum anderen. Verlasse dich nie nur auf die Taster-"
            "Verriegelung: Die Schütze müssen sich selbst gegenseitig sperren."),
           ziel=lambda: t._rect_mm(130, c1[1].y - 20, 185, c1[0].y + 10, pad=10))
    w.info(("What the numbers under a coil are", "Was die Zahlen unter einer Spule sind"),
           ("They say on which sheets this contactor's contacts are. Someone fault-finding asks \"when "
            "K4 pulls in, what else changes?\" and can turn straight to those pages. You did not type "
            "them and you do not maintain them. For more detail, double-click a coil and set Display to "
            "Contact mirror below: it then lists each contact with its pin numbers. That is the contact "
            "mirror, worth having on large drawings that get printed.",
            "Sie sagen, auf welchen Blättern die Kontakte dieses Schützes liegen. Wer einen Fehler "
            "sucht, fragt \"Was ändert sich noch, wenn K4 anzieht?\" und kann direkt diese Blätter "
            "aufschlagen. Du hast sie nicht getippt und musst sie nicht pflegen. Für mehr Details "
            "doppelklicke eine Spule und stelle Darstellung auf Kontaktspiegel unten: Dann steht jeder "
            "Kontakt mit seinen Anschlussnummern darunter. Das ist der Kontaktspiegel, nützlich bei "
            "großen Zeichnungen, die ausgedruckt werden."),
           ziel=lambda: t._rect_mm(c2[1].rahmen()[0] - 4, c2[1].rahmen()[1] - 40,
                                   c2[1].rahmen()[2] + 30, c2[1].rahmen()[3] + 2, pad=4))
    w.info(("Find every use of a device", "Alle Verwendungen eines Geräts finden"),
           ("The numbers under a coil only give sheets. To see every place a device "
            "is used, from any part, right-click it and choose Show all uses. Try it on K4: a list opens "
            "with the coil, the power contact and the interlock contact, each with its sheet and "
            "column. Double-click a row, or press Enter, to jump there; the list stays open so you can "
            "step through the uses, and it switches sheet for you. It works the same on a contact "
            "or on a motor, and it matches by device tag, so a misspelled tag shows up as a part that "
            "is missing from the list.",
            "Die Zahlen unter einer Spule nennen nur Blätter. Um jede Stelle zu sehen, an der "
            "ein Gerät vorkommt, von jedem Teil aus, klicke es mit der rechten Maustaste an und wähle "
            "Alle Verwendungen anzeigen. Probiere es an K4: Es öffnet sich eine Liste mit Spule, "
            "Leistungskontakt und Verriegelungskontakt, jeweils mit Blatt und Spalte. Ein Doppelklick "
            "auf eine Zeile oder Enter springt dorthin; die Liste bleibt offen, damit du die Stellen "
            "der Reihe nach durchgehen kannst, und wechselt dabei das Blatt. Es funktioniert genauso an "
            "einem Kontakt oder an einem Motor und gleicht über das Gerätekennzeichen ab, ein falsch "
            "geschriebenes Kennzeichen fehlt also in der Liste."),
           ziel=lambda: t._rect_mm(*c1[1].rahmen(), pad=6))

    def anderswo():
        b_ = c2[0].finden(t)
        return bool(getattr(b_, "attribute", {}).get("KZ_ORT")) if b_ is not None else False

    w.add(titel=_x("Same name, another place", "Gleicher Name, anderer Ort"),
          text=_x("A device is only the same if its location matches too. Double-click the K4 interlock "
                  "contact and set Location (+) to FIELD. It is now +FIELD-K4, another device: the coil's "
                  "references no longer count it, and the project check would report it.",
                  "Ein Gerät ist nur dasselbe, wenn auch der Einbauort passt. Doppelklicke den "
                  "Verriegelungskontakt K4 und trage bei Einbauort (+) FIELD ein. Er ist jetzt +FIELD-K4, "
                  "ein anderes Gerät: Die Querverweise der Spule zählen ihn nicht mehr, und die "
                  "Projektprüfung würde ihn melden."),
          ziel=lambda: t._rect_mm(*c2[0].rahmen(), pad=6),
          fertig=anderswo,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    def spule_gewaehlt():
        b_ = c1[1].finden(t)
        return b_ is not None and b_ in (getattr(a, "auswahl", None) or [])

    def geraeteliste_rect():
        try:
            gt = a.seitenleiste.geraete_tree
            return t._rect(gt.master) if gt is not None and gt.winfo_ismapped() else None
        except Exception:
            return None

    w.add(titel=_x("Read it in the list", "In der Liste ablesen"),
          text=_x("Look at the device list under the sheets. The contact is now listed as +FIELD-K4, the "
                  "others stay K4: the full designation appears only where the short tag would mean two "
                  "devices. Reports, the navigator and the netlist export do the same. Double-click the "
                  "line of the K4 coil to jump to it.",
                  "Sieh in die Geräteliste unter den Blättern. Der Kontakt steht jetzt als +FIELD-K4 darin, "
                  "die anderen bleiben K4: Das volle Kennzeichen erscheint nur, wo das kurze zwei Geräte "
                  "meinen würde. Auswertungen, Navigator und Netzlisten-Export machen es genauso. "
                  "Doppelklicke die Zeile der Spule K4, um zu ihr zu springen."),
          ziel=geraeteliste_rect,
          nur_wenn=lambda: anderswo() and geraeteliste_rect() is not None,
          fertig=spule_gewaehlt,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Put it back", "Wieder zurück"),
          text=_x("Double-click the contact again and empty Location (+). It follows the sheet once more "
                  "and belongs to the K4 coil again.",
                  "Doppelklicke den Kontakt noch einmal und leere Einbauort (+). Er folgt wieder dem "
                  "Blatt und gehört wieder zur Spule K4."),
          ziel=lambda: t._rect_mm(*c2[0].rahmen(), pad=6),
          nur_wenn=anderswo,
          fertig=lambda: not anderswo())
    w.info(("Number the wires", "Die Leitungen nummerieren"),
           ("Electricians trace wires by their numbers. Choose {menu.elektro} > Number wires "
            "and RelayCAD numbers every wire of the sheet, the same number along one potential. The "
            "numbers feed the connection list in a later lesson.",
            "Elektriker verfolgen Leitungen über ihre Nummern. Wähle {menu.elektro} > "
            "Drahtnummern vergeben, und RelayCAD nummeriert jede Leitung des Blatts, entlang eines "
            "Potentials mit derselben Nummer. Die Nummern speisen die Verbindungsliste in einer späteren "
            "Lektion."),
           ziel=lambda: t._rect_menue("menu.elektro"))
    w.info(("Run the project check", "Die Projektprüfung starten"),
           ("Choose {menu.projekt} > {menu.projekt.pruefen}. It looks for open pins, duplicate names and "
            "contacts without a coil. On a reverse starter, a pin you have not wired shows up here too. "
            "Double-click an entry to jump to the device.",
            "Wähle {menu.projekt} > {menu.projekt.pruefen}. Sie sucht offene Anschlüsse, doppelte Namen "
            "und Kontakte ohne Spule. Beim Wendestarter zeigt sich hier auch ein Anschluss, den du nicht "
            "verdrahtet hast. Ein Doppelklick auf einen Eintrag springt zum Gerät."),
           ziel=lambda: t._rect_menue(1))
    w.ende(("Forward and reverse", "Rechts- und Linkslauf"),
           ("Next: the star-delta starter for bigger motors.",
            "Als Nächstes: der Stern-Dreieck-Anlauf für größere Motoren."), 8)


# ================================================================== 8
@lektion(8, ("star-delta starter", "Stern-Dreieck-Anlauf"), ("star-delta starter", "Stern-Dreieck"))
def l8(w):
    t = w.t
    w.intro(("Lesson 8: the star-delta starter", "Lektion 8: Stern-Dreieck-Anlauf"),
            ("A fan motor starts in star at a third of the torque and current, then switches to delta. "
             "You draw the whole starter: the supply, the power circuit with K6 (mains), K7 (star) and "
             "K8 (delta), and the control circuit with the timer K9. At the end the project check has "
             "nothing to say about it. About thirty minutes; every step has a button that does it for "
             "you.",
             "Ein Lüftermotor läuft in Stern mit einem Drittel von Moment und Strom an und schaltet dann "
             "auf Dreieck. Du zeichnest den ganzen Anlauf: die Einspeisung, den Hauptstromkreis mit K6 "
             "(Netz), K7 (Stern) und K8 (Dreieck) und den Steuerstromkreis mit dem Zeitrelais K9. Am Ende "
             "hat die Projektprüfung nichts daran auszusetzen. Etwa dreißig Minuten; jeder Schritt hat "
             "einen Knopf, der ihn für dich erledigt."))
    w.projekt()
    w.blatt("Star-delta", "Stern-Dreieck")
    w.blockleiste()

    w.pfeile(("The supply", "Die Einspeisung"),
             ("Every circuit starts at its supply. Choose {menu.elektro} > {menu.elektro.querverweis} and "
              "place five incoming arrows at the left edge: L1, L2 and L3 near the top, one below the "
              "other, N near the bottom, and PE beside where the motor will go. Tick Handover / external "
              "on each: the supply comes from outside this drawing.",
              "Jeder Stromkreis beginnt an seiner Einspeisung. Wähle {menu.elektro} > "
              "{menu.elektro.querverweis} und setze fünf ankommende Pfeile an den linken Rand: L1, L2 und "
              "L3 oben untereinander, N unten und PE neben den Platz des Motors. Hake bei jedem Übergabe "
              "/ extern an: Die Einspeisung kommt von außerhalb dieser Zeichnung."),
             [("L1", 20.0, 195.0, 0), ("L2", 20.0, 190.0, 0), ("L3", 20.0, 185.0, 0), ("N", 20.0, 40.0, 0),
              ("PE", 65.0, 65.0, 180)],
             ("Type the name, tick Handover / external, then press OK.",
              "Namen eintippen, Übergabe / extern anhaken, OK."))

    # ---- power circuit
    haupt = [G(SCHUTZ, "Circuit breaker 3-pole", "Q3", "C25", x=40.0, y=170.0),
             G(KONT, "NO contact 3-pole", "K6", x=40.0, y=140.0),
             G(ANTR, "Overload relay 3-pole", "F4", x=40.0, y=100.0),
             G(MOTOR, "Motor 3 phase 6 terminals", "M2", "5.5 kW", x=45.0, y=65.0)]
    w.geraete(haupt, (40.0,), 170.0, draehte=False)
    k8 = G(KONT, "NO contact 3-pole", "K8", spalte=1, x=70.0, y=105.0)
    k7 = G(KONT, "NO contact 3-pole", "K7", spalte=2, x=100.0, y=105.0)
    k8.laden(w.a)
    k7.laden(w.a)
    w.alle.extend([k8, k7])

    def schuetze():
        return [e for e in _bloecke(t) if e.block_name == k8.block]

    w.add(titel=_x("Copy precisely", "Präzise kopieren"),
          text=_x("Delta and star need two more contactors that look exactly like K6. Do not fetch them: "
                  "press Esc, click the K6 power contact and choose {menu.bearbeiten.kopieren_praezise} "
                  "from the Edit menu. Click its top left pin as the base point, then click in the two "
                  "yellow rings and press Enter. The copies land exactly where you click.",
                  "Dreieck und Stern brauchen zwei weitere Schütze, die genau wie K6 aussehen. Hole sie "
                  "nicht aus der Leiste: Drücke Esc, klicke den Leistungskontakt K6 und wähle im Menü "
                  "Bearbeiten {menu.bearbeiten.kopieren_praezise}. Klicke den oberen linken Anschluss als "
                  "Basispunkt, klicke dann in die beiden gelben Ringe und drücke Eingabe. Die Kopien "
                  "liegen genau dort, wo du klickst."),
          ziel=lambda: t._rect_mm(k8.rahmen()[0], k8.rahmen()[1], k7.rahmen()[2], k7.rahmen()[3], pad=8),
          nur_wenn=lambda: len(schuetze()) < 3,
          fertig=lambda: len(schuetze()) >= 3,
          knoepfe=[(_x("Place them for me", "Für mich platzieren"),
                    lambda: (k8.setzen(t), k7.setzen(t))), (_x("Skip this step", "Schritt überspringen"), "weiter")])

    def umbenannt():
        return {"K6", "K7", "K8"} <= {wert(e, "IND") for e in schuetze()}

    w.add(titel=_x("Name the copies", "Die Kopien benennen"),
          text=_x("A lone copied contact keeps the name of its coil, so all three are still called K6. "
                  "Double-click the middle one and call it K8 (delta), the right one K7 (star).",
                  "Ein einzeln kopierter Kontakt behält den Namen seiner Spule, alle drei heißen also noch "
                  "K6. Doppelklicke den mittleren und nenne ihn K8 (Dreieck), den rechten K7 (Stern)."),
          dialog_text=_x("Type the new device tag, then press OK.", "Neues Gerätekennzeichen eintippen, OK."),
          ziel=lambda: t._rect_mm(k8.rahmen()[0], k8.rahmen()[1], k7.rahmen()[2], k7.rahmen()[3], pad=8),
          nur_wenn=lambda: not umbenannt(),
          fertig=umbenannt,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    w.netz(("Wire the main path", "Den Hauptstrompfad verdrahten"),
           ("Take the Wire tool and follow the current: L1, L2, L3 to the top of Q3, Q3 to K6, K6 to the "
            "overload relay F4, F4 to U1, V1 and W1 of the motor, and PE to the motor's PE. Click one pin, "
            "then the other. Wires that are already there do not need drawing again.",
            "Nimm das Leitungs-Werkzeug und folge dem Strom: L1, L2, L3 oben an Q3, Q3 an K6, K6 an das "
            "Überlastrelais F4, F4 an U1, V1 und W1 des Motors und PE an PE des Motors. Klicke erst einen "
            "Anschluss, dann den anderen. Vorhandene Leitungen musst du nicht noch einmal ziehen."),
           [{"@L1", "Q3:1"}, {"@L2", "Q3:3"}, {"@L3", "Q3:5"},
            {"Q3:2", "K6:1"}, {"Q3:4", "K6:3"}, {"Q3:6", "K6:5"},
            {"K6:2", "F4:1"}, {"K6:4", "F4:3"}, {"K6:6", "F4:5"},
            {"F4:2", "M2:U1"}, {"F4:4", "M2:V1"}, {"F4:6", "M2:W1"}, {"@PE", "M2:PE"}],
           [[(25, 195), (40, 195), (40, 170)], [(25, 190), (45, 190), (45, 170)],
            [(25, 185), (50, 185), (50, 170)],
            [(40, 155), (40, 140)], [(45, 155), (45, 140)], [(50, 155), (50, 140)],
            [(40, 125), (40, 107.5)], [(45, 125), (45, 107.5)], [(50, 125), (50, 107.5)],
            [(40, 92.5), (40, 72.5)], [(45, 92.5), (45, 72.5)],
            [(50, 92.5), (50, 72.5)], [(55, 65), (60, 65)]])
    w.netz(("Wire the delta contactor", "Das Dreieckschütz verdrahten"),
           ("Delta puts each winding between two phases. Feed K8's top pins 1, 3, 5 from K6's outputs 2, "
            "4, 6. Then join K8 to the far ends of the windings: pin 2 to V2, pin 4 to W2, pin 6 to U2. "
            "Lines that only cross are not connected; a dot marks a real junction.",
            "Im Dreieck liegt jede Wicklung zwischen zwei Phasen. Versorge die oberen Anschlüsse 1, 3, 5 "
            "von K8 aus den Abgängen 2, 4, 6 von K6. Verbinde dann K8 mit den Wicklungsenden: Anschluss 2 "
            "an V2, 4 an W2, 6 an U2. Leitungen, die sich nur kreuzen, sind nicht verbunden; ein Punkt "
            "zeigt eine echte Verbindung."),
           [{"K6:2", "K8:1"}, {"K6:4", "K8:3"}, {"K6:6", "K8:5"},
            {"K8:2", "M2:V2"}, {"K8:4", "M2:W2"}, {"K8:6", "M2:U2"}],
           [[(40, 119), (70, 119), (70, 105)], [(45, 116), (75, 116), (75, 105)],
            [(50, 113), (80, 113), (80, 105)],
            [(70, 90), (70, 53), (45, 53), (45, 57.5)], [(75, 90), (75, 49), (50, 49), (50, 57.5)],
            [(80, 90), (80, 45), (40, 45), (40, 57.5)]])
    w.netz(("Wire the star contactor", "Das Sternschütz verdrahten"),
           ("Star joins one end of all three windings to a common point. Link K7's top pins 1, 3 and 5 "
            "with each other: that is the star point. Then join its lower pins to the winding ends: 2 to "
            "V2, 4 to W2, 6 to U2.",
            "Im Stern liegt je ein Ende der drei Wicklungen an einem gemeinsamen Punkt. Verbinde die "
            "oberen Anschlüsse 1, 3 und 5 von K7 miteinander: Das ist der Sternpunkt. Verbinde dann die "
            "unteren mit den Wicklungsenden: 2 an V2, 4 an W2, 6 an U2."),
           [{"K7:1", "K7:3", "K7:5"}, {"K7:2", "M2:V2"}, {"K7:4", "M2:W2"}, {"K7:6", "M2:U2"}],
           [[(100, 105), (100, 109), (110, 109), (110, 105)], [(105, 105), (105, 109)],
            [(100, 90), (100, 53), (70, 53)], [(105, 90), (105, 49), (75, 49)],
            [(110, 90), (110, 45), (80, 45)]])

    # ---- control circuit
    w.info(("Now the control circuit", "Jetzt der Steuerstromkreis"),
           ("The right half decides when the contactors pull in. It runs from L1 through a fuse, the "
            "overload contact, the stop and start buttons and on to the coils, which all return to N. "
            "Start pulls in K6, which seals itself in, and starts the timer K9. While K9 runs, K7 (star) "
            "is in. After the delay K9 drops K7 and pulls in K8 (delta).",
            "Die rechte Hälfte entscheidet, wann die Schütze anziehen. Sie läuft von L1 über eine "
            "Sicherung, den Überlastkontakt, die Aus- und Ein-Taster zu den Spulen, die alle an N "
            "zurückgehen. Ein zieht K6 an, das sich selbst hält, und startet das Zeitrelais K9. Solange "
            "K9 läuft, ist K7 (Stern) angezogen. Nach der Zeit wirft K9 K7 ab und zieht K8 (Dreieck) an."))
    pfad = [G(SCHUTZ, "Fuse 1-pole", "F5", "6 A", x=150.0, y=185.0),
            G(ANTR, "Overload relay contact NC", "F4", x=150.0, y=160.0),
            G(KONT, "NC  push-button switch", "S6", x=150.0, y=145.0),
            G(KONT, "NO push-button switch", "S7", x=150.0, y=125.0),
            G(KONT, "NO contact", "K6", spalte=1, x=165.0, y=125.0)]
    st = [G(SPULE, "Coil with pull-in delay", "K9", "8 s", spalte=3, x=180.0, y=60.0),
          G(SPULE, "Coil", "K6", spalte=2, x=150.0, y=60.0)]
    zweige = [G(KONT, "NC contact on-delay", "K9", spalte=4, x=210.0, y=95.0),
              G(KONT, "NC contact", "K8", spalte=4, x=210.0, y=85.0),
              G(SPULE, "Coil", "K7", spalte=4, x=210.0, y=60.0),
              G(KONT, "NO contact on-delay", "K9", spalte=5, x=245.0, y=95.0),
              G(KONT, "NC contact", "K7", spalte=5, x=245.0, y=85.0),
              G(SPULE, "Coil", "K8", spalte=5, x=245.0, y=60.0)]
    spalten = (150.0, 165.0, 150.0, 180.0, 210.0, 245.0)
    w.geraete(pfad + st + zweige, spalten, 185.0, draehte=False)

    w.netz(("Wire start, stop and seal-in", "Aus, Ein und Selbsthaltung verdrahten"),
           ("Run one path down: L1 to the fuse F5, then the F4 contact 95-96, stop S6, start S7 and the "
            "coil K6. Put the K6 contact 13-14 across S7 so K6 holds itself in. Join both coils' A2, K6 "
            "and K9, to N, and feed K9's A1 from below S7.",
            "Ziehe einen Pfad nach unten: L1 an die Sicherung F5, dann Kontakt 95-96 von F4, Aus S6, Ein "
            "S7 und Spule K6. Lege den Kontakt 13-14 von K6 parallel zu S7, damit K6 sich hält. Lege A2 "
            "beider Spulen, K6 und K9, an N und versorge A1 von K9 von unterhalb S7."),
           [{"@L1", "F5:1"}, {"F5:2", "F4:95"}, {"F4:96", "S6:21"}, {"S6:22", "S7:13", "K6:13"},
            {"S7:14", "K6:14", "K6:A1", "K9:A1"}, {"@N", "K6:A2", "K9:A2"}],
           [[(40, 195), (150, 195), (150, 185)], [(150, 170), (150, 167.5)], [(150, 152.5), (150, 145)],
            [(150, 130), (150, 125)], [(150, 127.5), (165, 127.5), (165, 125)],
            [(150, 110), (150, 60)], [(165, 110), (165, 107), (150, 107)],
            [(150, 103), (180, 103), (180, 60)],
            [(25, 40), (150, 40), (150, 45)], [(150, 40), (180, 40), (180, 45)]])
    w.netz(("Wire the star branch", "Den Sternzweig verdrahten"),
           ("From the point below S7: the delayed NC contact of K9, then the NC contact of K8, then the "
            "coil K7, and K7's A2 to N. Star is in from the start, until K9 times out, and never while "
            "delta is in.",
            "Vom Punkt unter S7: der verzögerte Öffner von K9, dann der Öffner von K8, dann die Spule K7 "
            "und A2 von K7 an N. Stern ist von Beginn an ein, bis K9 abgelaufen ist, und nie, solange "
            "Dreieck ein ist."),
           [{"S7:14", "K9:55"}, {"K9:56", "K8:21"}, {"K8:22", "K7:A1"}, {"@N", "K7:A2"}],
           [[(180, 103), (210, 103), (210, 100)], [(210, 90), (210, 85)], [(210, 70), (210, 60)],
            [(180, 40), (210, 40), (210, 45)]])
    w.netz(("Wire the delta branch", "Den Dreieckzweig verdrahten"),
           ("The same again for delta: the delayed NO contact of K9, the NC contact of K7, the coil K8, "
            "and K8's A2 to N. The two NC contacts are the interlock: star and delta together would "
            "short-circuit the supply.",
            "Dasselbe für Dreieck: der verzögerte Schließer von K9, der Öffner von K7, die Spule K8 und "
            "A2 von K8 an N. Die beiden Öffner sind die Verriegelung: Stern und Dreieck zugleich wären "
            "ein Kurzschluss."),
           [{"S7:14", "K9:67"}, {"K9:68", "K7:21"}, {"K7:22", "K8:A1"}, {"@N", "K8:A2"}],
           [[(210, 103), (245, 103), (245, 100)], [(245, 90), (245, 85)], [(245, 70), (245, 60)],
            [(210, 40), (245, 40), (245, 45)]])

    w.add(titel=_x("Give K9 its delay", "K9 die Zeit geben"),
          text=_x("A timer keeps its delay in the Type field of the device. Double-click the coil K9 and "
                  "type 8 s as the Type, then press OK.",
                  "Ein Zeitrelais speichert seine Zeit im Feld Typ des Geräts. Doppelklicke die Spule K9 "
                  "und trage 8 s als Typ ein, dann OK."),
          dialog_text=_x("Type 8 s as the Type, then press OK.", "Trage 8 s als Typ ein, dann OK."),
          ziel=lambda: t._rect_mm(*st[0].rahmen(), pad=8),
          nur_wenn=lambda: wert(st[0].finden(t), "TYP") != "8 s",
          fertig=lambda: wert(st[0].finden(t), "TYP") == "8 s",
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Change the delay with Find and Replace", "Die Zeit mit Suchen und Ersetzen ändern"),
          text=_x("The fan is heavy and needs longer in star. Press Ctrl+F ({menu.bearbeiten.suchen}), "
                  "find 8 s, replace it with 12 s and press Replace all. It works on the whole project.",
                  "Der Lüfter ist schwer und braucht länger im Stern. Drücke Strg+F "
                  "({menu.bearbeiten.suchen}), suche 8 s, ersetze es durch 12 s und drücke Alle ersetzen. "
                  "Das wirkt im ganzen Projekt."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          fertig=lambda: wert(st[0].finden(t), "TYP") == "12 s",
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("Check what you built", "Prüfen, was du gebaut hast"),
           ("Choose {menu.projekt} > {menu.projekt.pruefen}. Every contact now has its coil and every "
            "coil its contacts. A pin you left without a wire is listed: double-click "
            "the entry to jump to it.",
            "Wähle {menu.projekt} > {menu.projekt.pruefen}. Jeder Kontakt hat jetzt seine Spule und jede "
            "Spule ihre Kontakte. Ein Anschluss ohne Leitung wird gelistet: Ein "
            "Doppelklick auf den Eintrag springt dorthin."),
           ziel=lambda: t._rect_menue(1))
    w.ende(("A complete star-delta starter", "Ein vollständiger Stern-Dreieck-Anlauf"),
           ("Supply, power circuit and control circuit on one sheet. Next: a soft starter, which "
            "replaces all that switching with electronics.",
            "Einspeisung, Haupt- und Steuerstromkreis auf einem Blatt. Als Nächstes: ein Sanftstarter, "
            "der das ganze Schalten durch Elektronik ersetzt."), 9)


# ================================================================== 9
@lektion(9, ("soft starter and cables", "Sanftstarter und Kabel"),
         ("soft starter, cables", "Sanftstarter, Kabel"))
def l9(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 9: soft starter and cables", "Lektion 9: Sanftstarter und Kabel"),
            ("You place a soft starter, power part and control terminals, and then learn the cable tool: "
             "placing a cable across wires, filling in its details, the core marks, and the cable plan "
             "RelayCAD writes from it. About fifteen minutes.",
             "Du setzt einen Sanftstarter, Leistungsteil und Steuerklemmen, und lernst dann das "
             "Kabel-Werkzeug: ein Kabel quer über Leitungen setzen, seine Angaben eintragen, die "
             "Aderstriche und den Kabelplan, den RelayCAD daraus schreibt. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Soft starter", "Sanftstarter")
    w.blockleiste()
    p = [G(SCHUTZ, "Circuit breaker 3-pole", "Q4", "C20"), G(ANTR, "Soft starter power", "T1", "15 kW"),
         G(MOTOR, "Motor 3 phase", "M3", "11 kW")]
    w.geraete(p, (30.0,), 170.0)
    st = G(ANTR, "Soft starter control terminals", "T1", spalte=1, x=100.0, y=165.0)
    s1 = G(KONT, "NO push-button switch", "S8", spalte=2, x=140.0, y=170.0)
    s2 = G(KONT, "NC  push-button switch", "S9", spalte=3, x=165.0, y=170.0)
    k9 = G(KONT, "NO contact 3-pole", "K10", spalte=4, x=190.0, y=120.0)
    k9s = G(SPULE, "Coil", "K10", spalte=4, x=210.0, y=60.0)
    w.geraete([st, s1, s2, k9, k9s], (30.0, 100.0, 140.0, 165.0, 190.0), 170.0, draehte=False)
    w.info(("One device, two symbols", "Ein Gerät, zwei Symbole"),
           ("The power part and the control terminals are both called T1. RelayCAD treats them as one "
            "device: the power part is the main device and the terminals are an auxiliary device, so "
            "the parts list shows one soft starter, not two.",
            "Leistungsteil und Steuerklemmen heißen beide T1. RelayCAD behandelt sie als ein Gerät: Das "
            "Leistungsteil ist das Hauptgerät, die Klemmen ein Hilfsgerät, die Stückliste zeigt also "
            "einen Sanftstarter, nicht zwei."),
           ziel=lambda: t._rect_mm(*st.rahmen(), pad=6))

    # ---- the feature: cables
    w.zaehlen(("Place a cable", "Ein Kabel setzen"),
              ("A cable is not a wire: it is a marker that says these wires run together in one cable. "
               "Choose {menu.elektro} > {menu.elektro.kabel} and click across the three wires between "
               "the soft starter and the motor.",
               "Ein Kabel ist keine Leitung: Es ist eine Markierung, die sagt, dass diese Leitungen in "
               "einem Kabel laufen. Wähle {menu.elektro} > {menu.elektro.kabel} und klicke quer über die "
               "drei Leitungen zwischen Sanftstarter und Motor."),
              Kabel, 1, key="kabel",
              ziel=lambda: t._rect_mm(p[1].x - 8, p[1].y - 24, p[1].x + 22, p[2].y + 4, pad=8),
              dialog=("Enter a cable tag such as W1, then press OK.",
                      "Trage eine Kabelkennung wie W1 ein und bestätige mit OK."))
    w.info(("Core marks appear by themselves", "Die Aderstriche entstehen von selbst"),
           ("Look at the cable: a small stroke appears where each wire crosses it, and the cable tag "
            "sits beside it. The strokes are the cores. Move a wire and the strokes follow, because the "
            "cable is recalculated from the wires.",
            "Sieh dir das Kabel an: Wo eine Leitung es kreuzt, erscheint ein kleiner Strich, daneben "
            "steht die Kabelkennung. Die Striche sind die Adern. Verschiebst du eine Leitung, folgen "
            "die Striche, denn das Kabel wird aus den Leitungen berechnet."),
           ziel=lambda: t._rect_mm(p[1].x - 8, p[1].y - 24, p[1].x + 22, p[2].y + 4, pad=8))

    def kabel_mit_typ():
        return any(str(e.werte.get("TYP", "")).strip() for e in t._liste() if isinstance(e, Kabel))

    w.add(titel=_x("Fill in the cable details", "Die Kabelangaben eintragen"),
          text=_x("Double-click the cable to reopen its dialog. Add a manufacturer and a type, for example "
                  "Lapp and Oelflex 4G2.5, then press OK. The type is what the cable plan and the parts "
                  "list use.",
                  "Doppelklicke das Kabel, um seinen Dialog erneut zu öffnen. Trage Hersteller und Typ "
                  "ein, zum Beispiel Lapp und Oelflex 4G2.5, und bestätige mit OK. Der Typ ist, was "
                  "Kabelplan und Stückliste verwenden."),
          ziel=lambda: t._rect_mm(p[1].x - 8, p[1].y - 24, p[1].x + 22, p[2].y + 4, pad=8),
          fertig=kabel_mit_typ,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("Single-pole and shared tags", "Einpolig und gleiche Kennung"),
           ("The dialog has a Single-pole representation box: tick it and the cable draws as one stroke "
            "for all cores, handy on overview drawings. But the cable plan ignores single-pole cables unless "
            "you also switch on {menu.projekt} > {menu.projekt.einpolig_mit}, so leave the box unticked "
            "for this lesson. Two cables with the same tag are one physical cable drawn twice, for "
            "example on two sheets. RelayCAD then fills in the reference between them for you.",
            "Der Dialog hat das Feld Einpolige Darstellung: Mit Haken zeichnet sich das Kabel als ein "
            "Strich für alle Adern, praktisch in Übersichtsplänen. Der Kabelplan übergeht einpolige Kabel "
            "aber, solange du nicht auch {menu.projekt} > {menu.projekt.einpolig_mit} einschaltest; lass "
            "das Feld in dieser Lektion also leer. Zwei Kabel mit derselben Kennung sind ein "
            "physisches Kabel, zweimal gezeichnet, etwa auf zwei Blättern. RelayCAD trägt dann den "
            "Verweis zwischen beiden für dich ein."))
    w.bericht(["kabel"], ("Create the cable plan", "Den Kabelplan erzeugen"))
    w.bericht(["kabel", "kabelbild"], ("Draw the cables", "Die Kabel zeichnen"),
              ("the drawing shows each cable with both ends and its cores",
               "die Zeichnung zeigt jedes Kabel mit beiden Enden und seinen Adern"))
    w.ende(("Cables done", "Kabel fertig"),
           ("The cable plan lists every cable with its tag, manufacturer, type and the wires it carries. "
            "Next: a variable frequency drive, and two sheets in one window.",
            "Der Kabelplan listet jedes Kabel mit Kennung, Hersteller, Typ und den Leitungen, die es "
            "trägt. Als Nächstes: ein Frequenzumrichter, und zwei Blätter in einem Fenster."), 10)


# ================================================================== 10
@lektion(10, ("VFD control", "Frequenzumrichter-Steuerung"),
         ("VFD, split view", "Umrichter, Kacheln"))
def l10(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 10: VFD control", "Lektion 10: Frequenzumrichter-Steuerung"),
            ("You place a variable frequency drive, power part and control terminals, and then "
             "compare it with the soft starter by showing both sheets side by side. About ten minutes.",
             "Du setzt einen Frequenzumrichter, Leistungsteil und Steuerklemmen, und "
             "vergleichst ihn dann mit dem Sanftstarter, indem du beide Blätter nebeneinander zeigst. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("VFD control", "Frequenzumrichter")
    w.blockleiste()
    p2 = [G(SCHUTZ, "Circuit breaker 3-pole", "Q5", "C10"), G(ANTR, "VFD power", "U1", "2.2 kW"),
          G(MOTOR, "Motor 3 phase with ground", "M4", "1.5 kW")]
    w.geraete(p2, (60.0,), 170.0)
    ctl = G(ANTR, "VFD control terminals", "U1", spalte=1, x=130.0, y=165.0)
    v1 = G(KONT, "NO push-button switch", "S10", spalte=2, x=170.0, y=170.0)
    w.geraete([ctl, v1], (60.0, 130.0, 170.0), 170.0, draehte=False)
    w.info(("A drive replaces a lot", "Ein Umrichter ersetzt vieles"),
           ("The drive replaces contactor and soft starter with one box that also makes the speed. Like "
            "the soft starter it has two symbols with one name, U1: the power part and the control "
            "terminals.",
            "Der Umrichter ersetzt Schütz und Sanftstarter durch eine Box, die auch die Drehzahl macht. "
            "Wie der Sanftstarter hat er zwei Symbole mit einem Namen, U1: Leistungsteil und "
            "Steuerklemmen."),
           ziel=lambda: t._rect_mm(*p2[1].rahmen(), pad=6))

    # ---- the feature: two sheets side by side
    def blatt_offen():
        return len(getattr(a, "_dokumente", ())) >= 2

    def nebeneinander():
        try:
            return bool(a.kacheln_aktiv())
        except Exception:
            return False

    def leiste_sichtbar():
        try:
            return bool(a.seitenleiste.ist_sichtbar())
        except Exception:
            return True

    w.info(("Two sheets, one window", "Zwei Blätter, ein Fenster"),
           ("The soft starter and the drive do the same job, so you will want to see them together. Every "
            "sheet of a project can be open in a tab of its own, and the tabs can be shown side by side.",
            "Sanftstarter und Umrichter erfüllen dieselbe Aufgabe, also willst du sie zusammen sehen. Jedes "
            "Blatt eines Projekts kann in einem eigenen Reiter offen sein, und die Reiter lassen sich "
            "nebeneinander zeigen."))
    w.add(titel=_x("Open a sheet in a new tab", "Ein Blatt in einem neuen Reiter öffnen"),
          text=_x("Right-click the sheet \"Soft starter\" in the sheet list and choose Open in new tab. "
                  "If you skipped lesson 9, use any other sheet of the project. A tab bar appears above the "
                  "drawing.",
                  "Klicke in der Blattliste mit der rechten Maustaste auf das Blatt \"Sanftstarter\" und "
                  "wähle In neuem Tab öffnen. Hast du Lektion 9 übersprungen, nimm ein anderes Blatt des "
                  "Projekts. Über der Zeichnung erscheint eine Reiterleiste."),
          ziel=lambda: t._rect_baum(),
          fertig=blatt_offen,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Show them side by side", "Nebeneinander anzeigen"),
          text=_x("Open the {menu.ansicht} menu and switch on {menu.ansicht.kacheln}. Both sheets now sit "
                  "in tiles of one window, each with its own header.",
                  "Öffne das Menü {menu.ansicht} und schalte {menu.ansicht.kacheln} ein. Beide Blätter "
                  "liegen jetzt in Kacheln eines Fensters, jede mit eigener Kopfzeile."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          fertig=nebeneinander,
          hinweis=lambda: (_x("Side by side needs two open sheets. Open the other sheet in a new tab first.",
                              "Nebeneinander braucht zwei offene Blätter. Öffne zuerst das andere Blatt "
                              "in einem neuen Reiter.") if not blatt_offen() else ""),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("Work in either tile", "In jeder Kachel arbeiten"),
           ("Click a tile to make it the active one: that is where your tools work. Drag the thin separator "
            "to change the widths, or choose {menu.ansicht} > {menu.ansicht.kacheln_gleich} to make the "
            "tiles equally wide. Drag a tile header to swap their places. Up to four tiles fit.",
            "Klicke eine Kachel an, damit sie die aktive wird: Dort arbeiten deine Werkzeuge. Ziehe den "
            "dünnen Trenner, um die Breiten zu ändern, oder wähle {menu.ansicht} > "
            "{menu.ansicht.kacheln_gleich}, damit alle Kacheln gleich breit sind. Ziehe eine Kopfzeile, "
            "um die Plätze zu tauschen. Bis zu vier Kacheln passen."),
           ziel=lambda: t._rect_menue("menu.ansicht"))
    w.add(titel=_x("Make room: collapse the side bar", "Platz schaffen: die Seitenleiste einklappen"),
          text=_x("Press F4, or click the arrow at the top of the side bar. It collapses to a thin strip "
                  "and the tiles take the freed space.",
                  "Drücke F4 oder klicke den Pfeil oben in der Seitenleiste. Sie klappt zu einem schmalen "
                  "Streifen ein, und die Kacheln nehmen den frei gewordenen Platz ein."),
          fertig=lambda: not leiste_sichtbar(),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Bring the side bar back", "Die Seitenleiste zurückholen"),
          text=_x("Press F4 again, or click the arrow on the strip. The sheet list is where you open "
                  "further sheets.",
                  "Drücke noch einmal F4 oder klicke den Pfeil auf dem Streifen. In der Blattliste öffnest "
                  "du weitere Blätter."),
          fertig=leiste_sichtbar,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Back to one drawing", "Zurück zu einer Zeichnung"),
          text=_x("Switch {menu.ansicht.kacheln} off again. The tabs stay open: click a tab to show that "
                  "sheet, and close it with the x on the tab.",
                  "Schalte {menu.ansicht.kacheln} wieder aus. Die Reiter bleiben offen: Klicke einen "
                  "Reiter, um dieses Blatt zu zeigen, und schließe ihn mit dem x am Reiter."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          fertig=lambda: not nebeneinander(),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.ende(("VFD done", "Umrichter fertig"),
           ("Next: protecting the motor itself with a thermistor relay.",
            "Als Nächstes: den Motor selbst mit einem Thermistor-Relais schützen."), 11)


# ================================================================== 11
@lektion(11, ("motor protection and variants", "Motorschutz und Varianten"),
         ("block variants", "Blockvarianten"))
def l10(w):
    t = w.t
    w.intro(("Lesson 11: motor protection and block variants", "Lektion 11: Motorschutz und Blockvarianten"),
            ("The hydraulic pump gets a motor feeder, a thermistor relay and a symbol of its own. You copy a "
             "feeder with a base point, then make one pump block with two variants and switch between them. "
             "About ten minutes.",
             "Die Hydraulikpumpe bekommt einen Motorabgang, ein Thermistor-Relais und ein eigenes Symbol. Du "
             "kopierst einen Abgang mit Basispunkt, machst dann einen Pumpenblock mit zwei Varianten und "
             "schaltest zwischen ihnen um. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Motor protection", "Motorschutz")
    w.blockleiste()
    z = {"c0": None, "n0": 0, "kreise": 0, "linien": 0}
    a = t.app

    def hat_wendestarter():
        return _blatt_von(t, "forward") is not None

    w.add(titel=_x("Lesson 7 first", "Erst Lektion 7"),
          text=_x("This lesson copies the motor feeder from the forward/reverse sheet, and there is none in "
                  "the project yet. Do lesson 7 first, or skip this step and place a breaker, a contactor "
                  "and a motor yourself.",
                  "Diese Lektion kopiert den Motorabgang vom Blatt Rechts/Links, und im Projekt gibt es "
                  "noch keines. Mache erst Lektion 7 oder überspringe den Schritt und setze Schalter, "
                  "Schütz und Motor selbst."),
          nur_wenn=lambda: not hat_wendestarter(),
          knoepfe=[(_x("Lesson 7: forward/reverse", "Lektion 7: Rechts/Links"), lambda: t.lektion_starten(7)),
                   (_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Copy the feeder with a base point", "Den Abgang mit Basispunkt kopieren"),
          text=_x("The base point is the handle of a copy: the spot of the drawing that sticks to your mouse "
                  "pointer when you paste. Click the sheet \"Forward/reverse\", drag a window from left to "
                  "right around the breaker, the contactor K4 and the motor, press Ctrl+Shift+C, then click "
                  "the breaker's top pin as base point. Nothing changes on screen: the copy waits on the "
                  "clipboard.",
                  "Der Basispunkt ist der Griff einer Kopie: die Stelle der Zeichnung, die beim Einfügen am "
                  "Mauszeiger hängt. Klicke das Blatt \"Rechts/Links\" an, ziehe ein Fenster von links nach "
                  "rechts um Schalter, Schütz K4 und Motor, drücke Strg+Umschalt+C und klicke dann den oberen "
                  "Anschluss des Schalters als Basispunkt. Auf dem Bildschirm ändert sich nichts: Die Kopie "
                  "wartet in der Zwischenablage."),
          ziel=lambda: t._rect_baum(),
          nur_wenn=hat_wendestarter,
          vorher=lambda: z.update(c0=getattr(a, "_clipboard", None)),
          fertig=lambda: (getattr(a, "_clipboard", None) is not z["c0"]
                          and len(getattr(a, "_clipboard", None) or []) >= 3),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    def auf_meinem_blatt():
        """This lesson's sheet (by name) or any empty drawing sheet is open."""
        p = projekt(t)
        if p is None or not (0 <= p.aktiv < len(p.blaetter)):
            return False
        blatt = p.blaetter[p.aktiv]
        if getattr(blatt, "bericht", False):
            return False
        return blatt.name.strip().lower() in ("motor protection", "motorschutz") or not t._liste()

    w.add(titel=_x("Copied. Now go back to your sheet", "Kopiert. Jetzt zurück zu deinem Blatt"),
          text=_x("The feeder is on the clipboard, you paste it in the next step. Click the sheet "
                  "\"Motor protection\" in the sheet list. No such sheet yet? Press the + button under "
                  "the list to add an empty one.",
                  "Der Abgang liegt in der Zwischenablage, du fügst ihn im nächsten Schritt ein. Klicke in "
                  "der Blattliste das Blatt \"Motorschutz\" an. Noch keins da? Lege mit dem Knopf + unter "
                  "der Liste ein leeres an."),
          ziel=lambda: t._rect_baum(),
          nur_wenn=lambda: hat_wendestarter() and not auf_meinem_blatt(),
          fertig=auf_meinem_blatt,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Paste it here", "Hier einfügen"),
          text=_x("Click the sheet you made for this lesson, press Ctrl+V and drop the feeder in the left "
                  "part of the sheet. The breaker and the motor get new names by themselves, so no two "
                  "devices share one. The contact keeps K4: a lone contact belongs to its coil.",
                  "Klicke das Blatt dieser Lektion an, drücke Strg+V und lege den Abgang im linken Teil "
                  "des Blatts ab. Schalter und Motor bekommen von selbst neue Namen, keine zwei Geräte "
                  "heißen gleich. Der Kontakt bleibt K4: Ein einzelner Kontakt gehört zu seiner Spule."),
          nur_wenn=hat_wendestarter,
          fertig=lambda: len(_bloecke(t)) >= 3,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    rel = G(REL, "Thermistor relay (PTC)", "F6", spalte=1, x=100.0, y=165.0)
    ptc = G(SENS, "PTC thermistor", "R1", spalte=2, x=140.0, y=165.0)
    kont = G(REL, "Thermistor relay contact", "F6", spalte=3, x=170.0, y=170.0)
    lamp = G(SPULE, "Indicator Lamp", "H2", "24 V", spalte=3)
    w.geraete([rel, ptc, kont, lamp], (30.0, 100.0, 140.0, 170.0), 170.0)
    w.info(("Two layers of protection", "Zwei Schutzebenen"),
           ("The breaker reacts to current, the PTC thermistor in the motor windings to temperature. Its "
            "contact would stop the contactor and light the lamp. Wiring it is the Wire tool again, so "
            "this lesson leaves it out.",
            "Der Schalter reagiert auf Strom, der PTC-Kaltleiter in den Motorwicklungen auf Temperatur. "
            "Sein Kontakt würde das Schütz stoppen und die Leuchte schalten. Das Anschließen ist wieder "
            "das Leitungs-Werkzeug und bleibt in dieser Lektion weg."),
           ziel=lambda: t._rect_mm(*rel.rahmen(), pad=8))

    # ---- the feature: one block with two variants
    def kopien():
        """Plain blocks on the sheet (devices carry a mask)."""
        return [b for b in _bloecke(t) if b.geraet_maske() is None]

    def anz(*klassen):
        return sum(1 for e in t._liste() if type(e) in klassen)

    def merken():
        z.update(kreise=anz(Kreis), linien=anz(Linie, Polylinie), n0=len(kopien()))

    def hat_varianten():
        lib = getattr(a, "block_bibliothek", None)
        return lib is not None and any(getattr(lib.get(b.block_name), "varianten", None) for b in kopien())

    w.info(("One symbol, several versions", "Ein Symbol, mehrere Ausführungen"),
           ("A hydraulic pump comes with a fixed or a variable displacement. Instead of two blocks that you "
            "have to tell apart, one block holds both as variants, and each copy shows the one you pick.",
            "Eine Hydraulikpumpe gibt es mit festem oder verstellbarem Fördervolumen. Statt zwei Blöcken, "
            "die du auseinanderhalten musst, trägt ein Block beide als Varianten, und jede Kopie zeigt die, "
            "die du wählst."))
    w.add(titel=_x("Draw the pump", "Die Pumpe zeichnen"),
          text=_x("In the free lower part of the sheet draw a circle of about 10 mm radius. Inside it, at the "
                  "top, draw a small triangle pointing up: draw it as one polyline and close it.",
                  "Zeichne im freien unteren Teil des Blatts einen Kreis mit etwa 10 mm Radius. Setze oben "
                  "hinein ein kleines Dreieck mit der Spitze nach oben: Zeichne es als eine Polylinie und "
                  "schließe sie."),
          vorher=merken,
          fertig=lambda: anz(Kreis) > z["kreise"] and anz(Linie, Polylinie) > z["linien"],
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Make it a block", "Einen Block daraus machen"),
          text=_x("Drag a window around the circle and the triangle and press B ({menu.bloecke} > "
                  "{menu.einfuegen.block_erzeugen}). Click the centre of the circle as base point. Name the "
                  "block \"Pump\", leave the box for saving it as a file ticked, and press OK. This is "
                  "variant A.",
                  "Ziehe ein Fenster um Kreis und Dreieck und drücke B ({menu.bloecke} > "
                  "{menu.einfuegen.block_erzeugen}). Klicke den Kreismittelpunkt als Basispunkt. Nenne den "
                  "Block \"Pumpe\", lass das Häkchen zum Speichern als Datei gesetzt und bestätige mit OK. "
                  "Das ist Variante A."),
          ziel=lambda: t._rect_menue("menu.bloecke"),
          vorher=merken,
          fertig=lambda: len(kopien()) > z["n0"],
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Draw the second version", "Die zweite Ausführung zeichnen"),
          text=_x("Start from a copy: select the pump, press Ctrl+D, move the copy clear of the first and "
                  "press X to explode it. Then draw a line slanting right across the circle, the sign for "
                  "variable displacement.",
                  "Beginne mit einer Kopie: Wähle die Pumpe, drücke Strg+D, schiebe die Kopie neben die "
                  "erste und löse sie mit X auf. Zeichne dann eine schräge Linie quer über den Kreis, das "
                  "Zeichen für verstellbares Fördervolumen."),
          vorher=merken,
          fertig=lambda: anz(Kreis) > z["kreise"] and anz(Linie, Polylinie) >= z["linien"] + 2,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Add it as variant B", "Als Variante B hinzufügen"),
          text=_x("Drag a window around the loose circle, triangle and line. Choose {menu.bloecke} > "
                  "{menu.bloecke.variante} and click the centre of the circle, the same base point as "
                  "before. Choose the file of your pump block, keep the name B and press OK.",
                  "Ziehe ein Fenster um den losen Kreis, das Dreieck und die Linie. Wähle {menu.bloecke} > "
                  "{menu.bloecke.variante} und klicke den Kreismittelpunkt, denselben Basispunkt wie "
                  "vorher. Wähle die Datei deines Pumpenblocks, behalte den Namen B und bestätige mit OK."),
          dialog_text=_x("Pick the pump's block file, then keep the name B.",
                         "Wähle die Blockdatei der Pumpe und behalte dann den Namen B."),
          ziel=lambda: t._rect_menue("menu.bloecke"),
          fertig=hat_varianten,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Switch the variant", "Die Variante umschalten"),
          text=_x("The loose drawing is still there: select it and press Del. Then double-click your first "
                  "pump, choose B in the Variant list and press OK. Only this copy changes, and you can "
                  "switch back at any time.",
                  "Die lose Zeichnung ist noch da: Wähle sie und drücke Entf. Doppelklicke dann deine erste "
                  "Pumpe, wähle in der Liste Variante das B und bestätige mit OK. Nur diese Kopie ändert "
                  "sich, und du kannst jederzeit zurückschalten."),
          dialog_text=_x("Choose B under Variant, then press OK.", "Wähle bei Variante das B und bestätige mit OK."),
          fertig=lambda: any(b.varianten and b.variante == 1 for b in kopien()),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    def verwaltung_genutzt():
        f = getattr(a, "_variantenfenster", None)
        try:
            return bool(f.winfo_exists()) and any(not e.ohne_varianten for e, _n in f._gewaehlt())
        except Exception:
            return False

    w.add(titel=_x("See all your variants", "Alle Varianten ansehen"),
          text=_x("Choose {menu.bloecke} > {menu.bloecke.varverw} and click your pump block: both versions "
                  "are drawn side by side. In this window you also rename, delete, copy, export and import "
                  "variants, and \"Only blocks without variants\" shows what is still missing. Close it "
                  "when you are done.",
                  "Wähle {menu.bloecke} > {menu.bloecke.varverw} und klicke deinen Pumpenblock an: Beide "
                  "Ausführungen stehen nebeneinander. Hier kannst du Varianten auch umbenennen, löschen, "
                  "kopieren, exportieren und importieren, und \"Nur Blöcke ohne Varianten\" zeigt, was noch "
                  "fehlt. Schließe das Fenster danach."),
          ziel=lambda: t._rect_menue("menu.bloecke"),
          fertig=verwaltung_genutzt,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.ende(("Motor protection done", "Motorschutz fertig"),
           ("Next: the PLC, and the view settings that change how the drawing looks on your screen.",
            "Als Nächstes: die SPS, und die Ansichtseinstellungen, die ändern, wie die Zeichnung auf "
            "deinem Bildschirm aussieht."), 12)


# ================================================================== 12
@lektion(12, ("PLC layout and view", "SPS-Aufbau und Ansicht"),
         ("PLC and view settings", "SPS und Ansicht"))
def l11(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 12: PLC layout and view settings", "Lektion 12: SPS-Aufbau und Ansichtseinstellungen"),
            ("You place a PLC with its modules, then learn the settings that change how the drawing looks "
             "on your screen: line weights, the colour scheme, reset view and zoom extents. About ten "
             "minutes.",
             "Du setzt eine SPS mit ihren Modulen und lernst dann die Einstellungen, die ändern, wie die "
             "Zeichnung auf deinem Bildschirm aussieht: Linienstärken, Farbschema, Ansicht zurücksetzen "
             "und Zoom Grenzen. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("PLC", "SPS")
    w.blockleiste()
    mods = [G(SPS, "PLC CPU", "A1", "CPU", spalte=0, x=40.0, y=150.0),
            G(SPS, "PLC DI 8", "A2", "DI 8", spalte=1, x=95.0, y=150.0),
            G(SPS, "PLC DO 8", "A3", "DO 8", spalte=2, x=160.0, y=150.0),
            G(SPS, "PLC AI4", "A4", "AI 4", spalte=3, x=225.0, y=150.0)]
    w.geraete(mods, (40.0, 95.0, 160.0, 225.0), 150.0, draehte=False)
    ch = [G(SPS, "PLC channel DI", "S11", spalte=0, x=60.0, y=80.0),
          G(SPS, "PLC channel DO", "K11", spalte=1, x=130.0, y=80.0)]
    w.geraete(ch, (60.0, 130.0), 80.0, draehte=False)
    w.info(("A PLC is a CPU plus modules", "Eine SPS ist eine CPU plus Module"),
           ("The CPU takes 24 V from the supply of lesson 4, and the modules carry the channels: inputs "
            "I0.0 and up, outputs Q0.0 and up. The two channel symbols below carry their address on their "
            "top pin. That is all the electrics you need here.",
            "Die CPU nimmt 24 V von der Versorgung aus Lektion 4, und die Module tragen die Kanäle: "
            "Eingänge ab I0.0, Ausgänge ab Q0.0. Die beiden Kanalsymbole unten tragen ihre Adresse am "
            "oberen Anschluss. Mehr Elektrik brauchst du hier nicht."),
           ziel=lambda: t._rect_mm(*mods[0].rahmen(), pad=6))

    def ausgang_gedreht():
        return any(b.varianten and b.variante and str(b.attribute.get("SPS", "")) == "DO" for b in _bloecke(t))

    w.add(titel=_x("Turn the outputs to the bottom", "Die Ausgänge nach unten setzen"),
          text=_x("The PLC symbols come in several layouts. Double-click the DO 8 module, choose "
                  "\"Channels at bottom, L+ and M\" under Variant and press OK. The outputs keep their "
                  "order and addresses, and the module now has its supply pins on top. Pick the layout "
                  "before you wire it: wires stay where they are.",
                  "Die SPS-Symbole gibt es in mehreren Aufbauten. Doppelklicke das Modul DO 8, wähle bei "
                  "Variante \"Kanäle unten, L+ und M\" und bestätige mit OK. Die Ausgänge behalten "
                  "Reihenfolge und Adressen, und die Versorgung sitzt jetzt oben. Wähle den Aufbau vor dem "
                  "Verdrahten: Leitungen bleiben, wo sie sind."),
          ziel=lambda: t._rect_mm(*mods[2].rahmen(), pad=6),
          dialog_text=_x("Choose \"Channels at bottom, L+ and M\" under Variant, then press OK.",
                         "Wähle bei Variante \"Kanäle unten, L+ und M\" und bestätige mit OK."),
          fertig=ausgang_gedreht,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    def alles_unten():
        return any(b.varianten and b.varianten[b.variante][0] == "Kanäle unten, L+ und M unten"
                   for b in _bloecke(t))

    w.add(titel=_x("Supply pins at the bottom too", "Auch die Versorgung nach unten"),
          text=_x("For a module wired from one side, double-click DO 8 again, choose \"Channels at bottom, "
                  "L+ and M at bottom\" under Variant and press OK. L+ and M move next to the last output.",
                  "Für ein Modul, das von einer Seite verdrahtet wird: Doppelklicke DO 8 noch einmal, wähle bei "
                  "Variante \"Kanäle unten, L+ und M unten\" und bestätige mit OK. L+ und M stehen dann neben "
                  "dem letzten Ausgang."),
          ziel=lambda: t._rect_mm(*mods[2].rahmen(), pad=6),
          dialog_text=_x("Choose \"Channels at bottom, L+ and M at bottom\" under Variant, then press OK.",
                         "Wähle bei Variante \"Kanäle unten, L+ und M unten\" und bestätige mit OK."),
          fertig=alles_unten,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    w.add(titel=_x("Place a real module", "Ein echtes Modul setzen"),
          text=_x("The library also has common hardware: in the {sym} list open 10 PLC, then Siemens S7-1200, "
                  "S7-1500, ET 200SP or Allen-Bradley 1769. Drag \"S7-1200 CPU 1214C outputs\" onto free space. "
                  "Its variants put the outputs on top or bottom, with 3L+ and 3M beside or opposite.",
                  "Die Bibliothek hat auch gängige Geräte: Öffne in der Symbolliste 10 PLC und darin Siemens "
                  "S7-1200, S7-1500, ET 200SP oder Allen-Bradley 1769. Ziehe \"S7-1200 CPU 1214C outputs\" "
                  "auf eine freie Stelle. Die Varianten setzen die Ausgänge oben oder unten, mit 3L+ und 3M "
                  "daneben oder gegenüber.").replace("{sym} list", "symbol list"),
          fertig=lambda: any(b.block_name.startswith(("S7-1200", "S7-1500", "ET 200SP", "1769-"))
                             for b in _bloecke(t)),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    def kommentiert():
        return any(k.endswith("_KOM") and str(v).strip() for b in _bloecke(t) for k, v in b.attribute.items())

    w.add(titel=_x("Name a channel", "Einen Kanal beschreiben"),
          text=_x("Double-click a PLC module, type a few words in \"Channel 1 comment\", for example Start "
                  "button, and press OK. The comment goes into the PLC list with its channel.",
                  "Doppelklicke ein SPS-Modul, trage bei \"Kommentar Kanal 1\" ein paar Worte ein, zum "
                  "Beispiel Start-Taster, und bestätige mit OK. Der Kommentar erscheint mit seinem Kanal in "
                  "der SPS-Liste."),
          ziel=lambda: t._rect_mm(*mods[1].rahmen(), pad=6),
          fertig=kommentiert,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    # ---- helpers that read real app state (safe where the app has no such attribute)
    def lw_an():
        try:
            return bool(a.lw_anzeigen.get())
        except Exception:
            return True

    def schema():
        from relaycad.model.core import FARBSCHEMA
        return FARBSCHEMA["aktuell"]

    def ansicht():
        try:
            v = a.view
            return (float(v["zoom"]), float(v["ox"]), float(v["oy"]))
        except Exception:
            return (0.0, 0.0, 0.0)

    def ansicht_standard():
        zoom, ox, _oy = ansicht()
        return abs(zoom - 1.5) < 1e-9 and abs(ox - 100.0) < 1e-9

    def anders_als(v0):
        return any(abs(x - y) > 1e-6 for x, y in zip(ansicht(), v0))

    z = {"schema0": "", "ansicht0": (0.0, 0.0, 0.0)}

    # ---- the features: line weights, colour scheme, reset view, zoom extents
    w.add(titel=_x("Switch line weights off", "Linienstärken ausschalten"),
          text=_x("Every line has a weight (thickness), and the screen shows it. Choose {menu.format} > "
                  "{menu.format.lst} to switch that off: all lines on the screen are then drawn equally "
                  "thin. In the Classic interface style the same switch is the {sb.lst} button at the "
                  "bottom of the window.",
                  "Jede Linie hat eine Stärke, und der Bildschirm zeigt sie. Wähle {menu.format} > "
                  "{menu.format.lst}, um das auszuschalten: Alle Linien erscheinen auf dem Bildschirm "
                  "gleich dünn. Im klassischen Oberflächenstil ist derselbe Schalter der Knopf {sb.lst} "
                  "unten im Fenster."),
          ziel=lambda: t._rect_menue("menu.format"),
          nur_wenn=lw_an,
          fertig=lambda: not lw_an(),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Switch them on again", "Wieder einschalten"),
          text=_x("Switch {menu.format.lst} on again. Heavy lines such as a frame are thick again.",
                  "Schalte {menu.format.lst} wieder ein. Kräftige Linien wie ein Rahmen sind wieder dick."),
          ziel=lambda: t._rect_menue("menu.format"),
          nur_wenn=lambda: not lw_an(),
          fertig=lw_an,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Try another colour scheme", "Ein anderes Farbschema ausprobieren"),
          text=_x("Choose {menu.einstellungen} > {menu.ansicht.farbschema} and pick a scheme other than the "
                  "current one, for example {menu.farbschema.hell}. Menus, side bars and dialogs change "
                  "colour at once; the drawing background does not. RelayCAD remembers the choice.",
                  "Wähle {menu.einstellungen} > {menu.ansicht.farbschema} und nimm ein anderes Schema als "
                  "das aktuelle, zum Beispiel {menu.farbschema.hell}. Menüs, Seitenleisten und Dialoge "
                  "wechseln sofort die Farbe, der Zeichnungshintergrund nicht. RelayCAD merkt sich die "
                  "Wahl."),
          ziel=lambda: t._rect_menue("menu.einstellungen"),
          vorher=lambda: z.update(schema0=schema()),
          fertig=lambda: schema() != z["schema0"],
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("And back again", "Und wieder zurück"),
          text=_x("Open {menu.einstellungen} > {menu.ansicht.farbschema} once more and pick the scheme you "
                  "had before ({menu.farbschema.violett} unless you changed it).",
                  "Öffne {menu.einstellungen} > {menu.ansicht.farbschema} noch einmal und nimm das Schema "
                  "von vorher ({menu.farbschema.violett}, wenn du es nicht geändert hattest)."),
          ziel=lambda: t._rect_menue("menu.einstellungen"),
          nur_wenn=lambda: bool(z["schema0"]) and schema() != z["schema0"],
          fertig=lambda: schema() == z["schema0"],
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Reset the view", "Die Ansicht zurücksetzen"),
          text=_x("Zoom and pan the drawing any way you like with the mouse wheel and the middle button. "
                  "Then choose {menu.ansicht} > {menu.ansicht.reset}: zoom and position return to the "
                  "standard view.",
                  "Zoome und verschiebe die Zeichnung beliebig mit Mausrad und mittlerer Taste. Wähle "
                  "dann {menu.ansicht} > {menu.ansicht.reset}: Zoom und Lage kehren zur Standardansicht "
                  "zurück."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          nur_wenn=lambda: not ansicht_standard(),
          fertig=ansicht_standard,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Zoom to the extents", "Auf die Zeichnung zoomen"),
          text=_x("Choose {menu.ansicht} > {menu.ansicht.zoom_grenzen}, or press G, or double-click the "
                  "middle mouse button. The view jumps to fit everything on the sheet. This is the "
                  "quickest way back when you are lost in a big drawing.",
                  "Wähle {menu.ansicht} > {menu.ansicht.zoom_grenzen}, drücke G oder doppelklicke die "
                  "mittlere Maustaste. Die Ansicht springt so, dass alles auf dem Blatt hineinpasst. Das "
                  "ist der schnellste Weg zurück, wenn du dich in einer großen Zeichnung verlaufen hast."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          vorher=lambda: z.update(ansicht0=ansicht()),
          fertig=lambda: anders_als(z["ansicht0"]),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.ende(("View settings done", "Ansichtseinstellungen fertig"),
           ("Next: wiring sensors and switches into the PLC inputs.",
            "Als Nächstes: Sensoren und Schalter in die SPS-Eingänge verdrahten."), 13)


# ================================================================== 13
@lektion(13, ("wiring the PLC inputs", "SPS-Eingänge verdrahten"),
         ("PLC input wiring", "SPS-Eingänge"))
def l12(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 13: wire the PLC inputs", "Lektion 13: SPS-Eingänge verdrahten"),
            ("You build one input sheet: a digital input card, two push-buttons, a limit switch, a selector "
             "switch and two sensors, all wired into the card from above. Place all for me on the first "
             "symbol card skips the placing. About fifteen minutes.",
             "Du baust ein Eingangsblatt: eine digitale Eingangskarte, zwei Taster, einen Endschalter, einen "
             "Wahlschalter und zwei Sensoren, alle von oben in die Karte verdrahtet. Mit Alle für mich "
             "platzieren auf der ersten Symbolkarte sparst du dir das Setzen. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Digital inputs", "Digitale Eingänge")
    w.blockleiste()
    karte = G(SPS, "PLC DI 8", "A7", "DI 8", x=130.0, y=80.0)
    s1 = G(KONT, "NO push-button switch", "S12", x=20.0, y=150.0)
    s2 = G(KONT, "NC  push-button switch", "S17", x=45.0, y=150.0)
    s3 = G(SENS, "Limit switch NO", "S13", x=70.0, y=145.0)
    s4 = G(SENS, "Selector switch 3-position", "S14", x=95.0, y=145.0)
    b1 = G(SENS, "Proximity sensor PNP", "B1", x=190.0, y=145.0)
    b2 = G(SENS, "Photoelectric sensor PNP", "B2", x=225.0, y=145.0)
    w.geraete([karte, s1, s2, s3, s4, b1, b2], (130.0,), 80.0, draehte=False)

    # ---- the two sensors have their connections on top; turned round they feed the card downwards
    def gedreht(g):
        e = g.finden(t)
        return e is not None and abs(e.winkel % 360.0 - 180.0) < 1.0

    def drehen(g):
        g.setzen(t)
        e = g.finden(t)
        if not gedreht(g):
            a._snapshot()
            e.drehen(e.x, e.y, 180.0 - e.winkel)
            a.redraw()

    for g in (b1, b2):
        w.add(titel=_x("Turn %s round" % g.ind, "%s umdrehen" % g.ind),
              text=_x("The card is below, but the connections of %s point up. Click %s to select it, then choose "
                      "{menu.bearbeiten} > {menu.bearbeiten.drehen} > {menu.bearbeiten.drehen_180}. It turns on "
                      "the spot." % (g.ind, g.ind),
                      "Die Karte liegt darunter, aber die Anschlüsse von %s zeigen nach oben. Klicke %s an und wähle "
                      "{menu.bearbeiten} > {menu.bearbeiten.drehen} > {menu.bearbeiten.drehen_180}. Es dreht sich "
                      "an Ort und Stelle." % (g.ind, g.ind)),
              ziel=lambda g=g: t._rect_mm(*g.rahmen(), pad=4),
              nur_wenn=lambda g=g: not gedreht(g),
              fertig=lambda g=g: gedreht(g),
              hinweis=lambda g=g: ("" if g.da(t) else _x(
                  "%s has moved. Press Ctrl+Z and click its exact middle as the centre." % g.ind,
                  "%s ist verrutscht. Drücke Strg+Z und klicke genau seine Mitte als Drehpunkt." % g.ind)),
              knoepfe=[(_x("Turn it for me", "Für mich drehen"), lambda g=g: drehen(g)),
                       (_x("Skip this step", "Schritt überspringen"), "weiter")])

    # ---- the wiring: +24 V on top, one signal by hand, the rest, then the sensor supply
    plus, null = 175.0, 167.5
    w.pfeile(("The two supply rails", "Die zwei Versorgungen"),
             ("Every input is fed from +24 V, and the sensors and the card also need 0 V. Choose Place them "
              "for me to get the two supply arrows at the left edge.",
              "Jeder Eingang wird aus +24 V gespeist, die Sensoren und die Karte brauchen auch 0 V. Mit Für "
              "mich platzieren bekommst du die zwei Versorgungspfeile am linken Rand."),
             [("+24V", 10.0, plus, 0), ("0V", 10.0, null, 0)],
             ("The arrows mark where +24 V and 0 V come from.",
              "Die Pfeile zeigen, woher +24 V und 0 V kommen."))
    w.werkzeug(("Pick the Wire tool", "Das Leitungs-Werkzeug wählen"),
               ("Click the Wire tool. A wire starts with a click, turns with a click and ends on a connection.",
                "Klicke das Leitungs-Werkzeug. Eine Leitung beginnt mit einem Klick, knickt mit einem Klick "
                "und endet an einem Anschluss."), "leitung")
    w.netz(("Feed the switches from +24 V", "Die Schalter an +24 V legen"),
           ("Draw a wire from the +24V arrow to the right, then from that rail straight down to the top of "
            "S12, S17, S13 and both sides of S14. A dot appears wherever a wire branches off.",
            "Zeichne eine Leitung vom Pfeil +24V nach rechts, dann von dieser Schiene senkrecht hinunter zum "
            "oberen Anschluss von S12, S17, S13 und beiden Seiten von S14. Wo eine Leitung abzweigt, "
            "erscheint ein Punkt."),
           [["@+24V", "S12:13", "S17:21", "S13:13", "S14:13", "S14:23"]],
           [[(10, plus), (100, plus)], [(20, plus), (20, 150)], [(45, plus), (45, 150)],
            [(70, plus), (70, 152.5)], [(95, plus), (95, 152.5)], [(100, plus), (100, 152.5)]])
    w.netz(("Wire the first input", "Den ersten Eingang verdrahten"),
           ("Now the signal of S12: click its lower connection (14), click a corner well below it, click a "
            "corner above I0.0, then click I0.0 on the card.",
            "Jetzt das Signal von S12: Klicke den unteren Anschluss (14), klicke eine Ecke weit darunter, "
            "eine Ecke über I0.0 und dann I0.0 an der Karte."),
           [["S12:14", "A7:I0.0"]], [[(20, 135), (20, 100), (130, 100), (130, 80)]])
    w.netz(("Wire the other switches", "Die anderen Schalter verdrahten"),
           ("Do the same in order: S17 to I0.1, S13 to I0.2, the two sides of S14 to I0.3 and I0.4. Turn "
            "each wire a little higher than the one before, so the signal wires never cross.",
            "Ebenso der Reihe nach: S17 nach I0.1, S13 nach I0.2, die beiden Seiten von S14 nach I0.3 und "
            "I0.4. Knicke jede Leitung etwas höher als die davor, dann kreuzen sich die Signale nie."),
           [["S17:22", "A7:I0.1"], ["S13:14", "A7:I0.2"], ["S14:14", "A7:I0.3"], ["S14:24", "A7:I0.4"]],
           [[(45, 135), (45, 105), (135, 105), (135, 80)], [(70, 137.5), (70, 110), (140, 110), (140, 80)],
            [(95, 137.5), (95, 115), (145, 115), (145, 80)], [(100, 137.5), (100, 120), (150, 120), (150, 80)]])
    w.netz(("Wire the sensor signals", "Die Sensorsignale verdrahten"),
           ("The black wire (BK) of a PNP sensor is its signal. Wire B1 to I0.5 and B2 to I0.6. On this side "
            "of the card the outer sensor turns lowest.",
            "Die schwarze Ader (BK) eines PNP-Sensors ist sein Signal. Verdrahte B1 nach I0.5 und B2 nach "
            "I0.6. Auf dieser Seite der Karte knickt der äußere Sensor am tiefsten."),
           [["B1:BK", "A7:I0.5"], ["B2:BK", "A7:I0.6"]],
           [[(190, 137.5), (190, 110), (155, 110), (155, 80)], [(225, 137.5), (225, 100), (160, 100), (160, 80)]])
    w.netz(("Give the sensors +24 V", "Den Sensoren +24 V geben"),
           ("Brown (BN) is the sensor's plus. From BN of B1 and B2 go down a little, to the right and up to "
            "the +24 V rail. Where the wire crosses the other rail it makes a small hop: not connected.",
            "Braun (BN) ist das Plus des Sensors. Gehe von BN bei B1 und B2 ein Stück nach unten, nach rechts "
            "und hinauf zur Schiene +24 V. Wo die Leitung die andere Schiene kreuzt, macht sie einen kleinen "
            "Bogen: nicht verbunden."),
           [["@+24V", "B1:BN", "B2:BN"]],
           [[(100, plus), (202.5, plus), (237.5, plus)], [(195, 137.5), (195, 132.5), (202.5, 132.5), (202.5, plus)],
            [(230, 137.5), (230, 132.5), (237.5, 132.5), (237.5, plus)]])
    w.netz(("Connect 0 V", "0 V anschließen"),
           ("Draw the 0 V rail from its arrow. Take blue (BU) of both sensors up to it, to the left of each "
            "sensor. Then wire M at the bottom of the card down, left and up to the 0V arrow.",
            "Zeichne die Schiene 0 V ab ihrem Pfeil. Führe Blau (BU) beider Sensoren links am Sensor hinauf. "
            "Verdrahte dann M unten an der Karte nach unten, nach links und hinauf zum Pfeil 0V."),
           [["@0V", "B1:BU", "B2:BU", "A7:M"]],
           [[(10, null), (177.5, null), (212.5, null)], [(185, 137.5), (185, 132.5), (177.5, 132.5), (177.5, null)],
            [(220, 137.5), (220, 132.5), (212.5, 132.5), (212.5, null)], [(130, 60), (130, 50), (10, 50), (10, null)]])
    w.auswahl()
    w.ende(("The inputs are wired", "Die Eingänge sind verdrahtet"),
           ("Next: analog signals, 4-20 mA and 0-10 V.",
            "Als Nächstes: analoge Signale, 4-20 mA und 0-10 V."), 14)


# ================================================================== 13
@lektion(14, ("analog I/O and the view", "Analoge E/A und die Ansicht"),
         ("analog I/O, navigation", "Analoge E/A, Navigation"))
def l13(w):
    import math
    t = w.t
    a = t.app
    z = {}
    w.intro(("Lesson 14: analog I/O and the view", "Lektion 14: Analoge E/A und die Ansicht"),
            ("You place two analog modules and two transmitters, then learn to find your way around a "
             "drawing: zoom with the wheel, pan, zoom extents, reset view and page view. About ten "
             "minutes. Press Place all for me on the first card to skip the placing.",
             "Du setzt zwei Analogmodule und zwei Messumformer und lernst dann, dich in einer Zeichnung "
             "zurechtzufinden: mit dem Rad zoomen, verschieben, alles zeigen, Ansicht zurücksetzen und "
             "Blattansicht. Etwa zehn Minuten. Mit Alle für mich platzieren auf der ersten Karte "
             "sparst du dir das Setzen."))
    w.projekt()
    w.blatt("Analog I/O", "Analoge E/A")
    w.blockleiste()
    dev = [G(SPS, "PLC AI4", "A5", "AI 4", spalte=0, x=50.0, y=150.0),
           G(SPS, "PLC AO 4", "A6", "AO 4", spalte=1, x=120.0, y=150.0),
           G(SENS, "Transmitter 2-wire 4-20 mA", "B3", "0-10 bar", spalte=2, x=80.0, y=70.0),
           G(SENS, "Transmitter 3-wire", "B4", "0-10 V", spalte=3, x=150.0, y=70.0)]
    w.geraete(dev, (50.0, 120.0, 80.0, 150.0), 150.0, draehte=False)
    w.info(("Two kinds of analog signal", "Zwei Arten von Analogsignal"),
           ("B3 is a 2-wire transmitter that reports 4-20 mA, B4 a 3-wire one with 0-10 V; the modules "
            "A5 and A6 read and send such signals. The pins are small, so first you learn to get close.",
            "B3 ist ein 2-Draht-Messumformer mit 4-20 mA, B4 einer mit 3 Drähten und 0-10 V; die Module "
            "A5 und A6 lesen und senden solche Signale. Die Anschlüsse sind klein, also lernst du "
            "zuerst, nah heranzugehen."),
           ziel=lambda: t._rect_mm(*dev[2].rahmen(), pad=8))

    # ---- the feature: the view
    skip = [(_x("Skip this step", "Schritt überspringen"), "weiter")]

    def zoom():
        return float(a.view["zoom"])

    def mitte_ok():
        """True when the view shows everything the way Zoom extents leaves it."""
        try:
            cw = a.canvas.winfo_width() or 1200
            ch = a.canvas.winfo_height() or 700
            v = a.view
            if a._blatt_modell():
                b, h = a._blatt_groesse()
                zz = min(cw * 0.92 / b, ch * 0.92 / h)
                return (abs(v["zoom"] - zz) < 0.005 * zz and abs(v["ox"] - (cw - b * zz) / 2) < 4
                        and abs(v["oy"] - (ch + h * zz) / 2) < 4)
            xs, ys = [], []
            for e in t._liste():
                try:
                    bb = e.bbox()
                    xs += [bb[0], bb[2]]
                    ys += [bb[1], bb[3]]
                except Exception:
                    pass
            if not xs:
                return False
            px, py = a.mm_to_px((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
            return abs(px - cw / 2) < 8 and abs(py - ch / 2) < 8
        except Exception:
            return False

    def grundansicht():
        v = a.view
        return abs(v["zoom"] - 1.5) < 1e-6 and abs(v["ox"] - 100) < 1e-6

    w.add(titel=_x("Zoom with the mouse wheel", "Mit dem Mausrad zoomen"),
          text=_x("Point at the transmitter B3 and turn the mouse wheel forward. The drawing zooms "
                  "towards the pointer, so the spot you point at stays where it is. Zoom in a good way.",
                  "Zeige auf den Messumformer B3 und drehe das Mausrad nach vorn. Die Zeichnung zoomt "
                  "zum Mauszeiger hin, die Stelle, auf die du zeigst, bleibt also, wo sie ist. Zoome "
                  "ein ganzes Stück hinein."),
          ziel=lambda: t._rect_mm(*dev[2].rahmen(), pad=8),
          vorher=lambda: z.update(z0=zoom()),
          fertig=lambda: zoom() >= 1.5 * z["z0"],
          knoepfe=skip)
    w.add(titel=_x("Pan with the right mouse button", "Mit der rechten Maustaste verschieben"),
          text=_x("Hold the right mouse button and drag: the drawing moves with the pointer. A right "
                  "click without dragging does something else, it opens the context menu of the Select "
                  "tool. Move the view a good distance.",
                  "Halte die rechte Maustaste gedrückt und ziehe: Die Zeichnung wandert mit dem Zeiger. "
                  "Ein rechter Klick ohne Ziehen tut etwas anderes: Er öffnet das Kontextmenü des "
                  "Auswahl-Werkzeugs. Verschiebe die Ansicht ein gutes Stück."),
          vorher=lambda: z.update(z1=zoom(), ox1=a.view["ox"], oy1=a.view["oy"]),
          fertig=lambda: (abs(zoom() / z["z1"] - 1.0) < 0.02
                          and math.hypot(a.view["ox"] - z["ox1"], a.view["oy"] - z["oy1"]) >= 60),
          knoepfe=skip)
    w.add(titel=_x("Lost? Zoom extents", "Verloren? Alles zeigen"),
          text=_x("Press G, or double-click with the middle or right mouse button, or choose "
                  "{menu.ansicht} > {menu.ansicht.zoom_grenzen}. With page view on it fits the whole "
                  "sheet into the window, with page view off it fits all your drawing.",
                  "Drücke G, oder doppelklicke mit der mittleren oder rechten Maustaste, oder wähle "
                  "{menu.ansicht} > {menu.ansicht.zoom_grenzen}. Mit Blattansicht passt es das ganze "
                  "Blatt ins Fenster, ohne Blattansicht deine ganze Zeichnung."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          fertig=mitte_ok,
          knoepfe=skip)
    w.add(titel=_x("Reset the view", "Die Ansicht zurücksetzen"),
          text=_x("Choose {menu.ansicht} > {menu.ansicht.reset}. This is not the same as zoom extents: "
                  "it always returns to the fixed starting view, whatever is on the sheet.",
                  "Wähle {menu.ansicht} > {menu.ansicht.reset}. Das ist nicht dasselbe wie alles "
                  "zeigen: Es kehrt immer zur festen Startansicht zurück, was auch auf dem Blatt "
                  "steht."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          fertig=grundansicht,
          knoepfe=skip)
    w.add(titel=_x("Switch page view off", "Die Blattansicht ausschalten"),
          text=_x("Open the {menu.ansicht} menu and switch off {tb.blattansicht}. The sheet edge is no "
                  "longer drawn as a page: you get an unlimited drawing area (the status bar says so).",
                  "Öffne das Menü {menu.ansicht} und schalte {tb.blattansicht} aus. Der Blattrand wird "
                  "nicht mehr als Seite gezeichnet: Du bekommst eine unbegrenzte Zeichenfläche (die "
                  "Statusleiste sagt es)."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          fertig=lambda: not getattr(a, "blatt_modus", True),
          knoepfe=skip)
    w.add(titel=_x("Switch page view on again", "Die Blattansicht wieder einschalten"),
          text=_x("Switch {tb.blattansicht} on again in the {menu.ansicht} menu. The page comes back "
                  "and the view fits it. Anything outside the page is faded and does not print, which "
                  "is why you keep page view on for real drawings.",
                  "Schalte {tb.blattansicht} im Menü {menu.ansicht} wieder ein. Die Seite kommt zurück "
                  "und die Ansicht passt sich an. Alles außerhalb der Seite wird abgeblendet und nicht "
                  "gedruckt, deshalb lässt du die Blattansicht bei echten Zeichnungen an."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          fertig=lambda: bool(getattr(a, "blatt_modus", False)),
          knoepfe=skip)
    w.ende(("You can find your way around", "Du findest dich zurecht"),
           ("Wheel, right-drag, G, Reset view and Page view are all you need to move around a "
            "drawing. Next: an emergency stop, and the Edit menu with Undo.",
            "Rad, Rechts-Ziehen, G, Ansicht zurücksetzen und Blattansicht reichen, um dich in einer "
            "Zeichnung zu bewegen. Als Nächstes: ein Not-Aus und das Menü Bearbeiten mit Rückgängig."),
           15)


# ================================================================== 14
@lektion(15, ("E-stop, select and undo", "Not-Aus, Markieren und Rückgängig"),
         ("E-stop, edit basics", "Not-Aus, Bearbeiten"))
def l14(w):
    t = w.t
    z = {"voll": 0}
    a = t.app
    w.intro(("Lesson 15: E-stop, select and undo", "Lektion 15: Not-Aus, Markieren und Rückgängig"),
            ("An emergency stop must always work, and your drawing has one too: Undo. You place an "
             "E-stop circuit, then practise the Edit menu: select all, delete, undo and redo, with no "
             "risk because you undo it all. About ten minutes.",
             "Ein Not-Aus muss immer funktionieren, und deine Zeichnung hat auch einen: Rückgängig. Du "
             "setzt einen Not-Aus-Kreis und übst dann das Menü Bearbeiten: alles markieren, löschen, "
             "rückgängig und wiederholen, ohne Risiko, denn du machst alles wieder rückgängig. Etwa "
             "zehn Minuten."))
    w.projekt()
    w.blatt("Safety", "Sicherheit")
    w.blockleiste()
    s0 = G(KONT, "Emergency stop 2-channel", "S15", spalte=0, x=40.0, y=150.0)
    k20 = G(REL, "Safety relay 2-channel", "K12", spalte=1, x=110.0, y=100.0)
    ct = G(REL, "Safety relay contact NO", "K12", spalte=2, x=170.0, y=100.0)
    k1 = G(SPULE, "Coil", "K13", spalte=3, x=210.0, y=100.0)
    w.geraete([s0, k20, ct, k1], (40.0, 110.0, 170.0, 210.0), 150.0, draehte=False)
    w.info(("What these four do", "Was diese vier tun"),
           ("The two channels of the E-stop S15 feed the safety relay K12, whose release contact "
            "enables the coil K13. This is a drawing exercise, not a safety design.",
            "Die zwei Kanäle des Not-Aus S15 speisen das Sicherheitsrelais K12, dessen Freigabekontakt "
            "die Spule K13 freigibt. Das ist eine Zeichenübung, kein Sicherheitsentwurf."),
           ziel=lambda: t._rect_mm(*ct.rahmen(), pad=8))

    # ---- the feature: select, delete, undo, redo
    skip = [(_x("Skip this step", "Schritt überspringen"), "weiter")]

    def n():
        return len(t._liste())

    def alles_markiert():
        return n() > 0 and len(getattr(a, "auswahl", ())) >= n()

    def geloescht():
        return n() <= z["voll"] // 2

    def zurueck():
        return z["voll"] > 0 and n() >= z["voll"]

    w.add(titel=_x("Select everything", "Alles markieren"),
          text=_x("Press Ctrl+A, or choose {menu.bearbeiten} > {menu.bearbeiten.alles_markieren}. "
                  "Every object on the sheet is selected, and the status bar counts them.",
                  "Drücke Strg+A oder wähle {menu.bearbeiten} > {menu.bearbeiten.alles_markieren}. "
                  "Jedes Objekt des Blatts ist markiert, und die Statusleiste zählt sie."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          vorher=lambda: z.update(voll=n()),
          fertig=alles_markiert,
          knoepfe=skip)
    w.add(titel=_x("Delete the selection", "Die Auswahl löschen"),
          text=_x("Press Del, or choose {menu.bearbeiten} > {menu.bearbeiten.auswahl_loeschen}. The "
                  "sheet is empty. ({menu.bearbeiten.ausschneiden} does the same and also keeps a copy "
                  "on the clipboard.)",
                  "Drücke Entf oder wähle {menu.bearbeiten} > {menu.bearbeiten.auswahl_loeschen}. Das "
                  "Blatt ist leer. ({menu.bearbeiten.ausschneiden} tut dasselbe und behält zusätzlich "
                  "eine Kopie in der Zwischenablage.)"),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          fertig=lambda: z["voll"] > 0 and geloescht(),
          knoepfe=skip)
    w.add(titel=_x("Undo", "Rückgängig"),
          text=_x("Press Ctrl+Z, or choose {menu.bearbeiten} > {menu.bearbeiten.undo}; the Undo button "
                  "at the top of the side bar does the same. Everything comes back.",
                  "Drücke Strg+Z oder wähle {menu.bearbeiten} > {menu.bearbeiten.undo}; der Knopf "
                  "Rückgängig oben in der Seitenleiste tut dasselbe. Alles kommt zurück."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          fertig=zurueck,
          knoepfe=skip)
    w.add(titel=_x("Redo", "Wiederholen"),
          text=_x("Undo can itself be undone: press Ctrl+Y, or choose {menu.bearbeiten} > "
                  "{menu.bearbeiten.redo}. The deletion happens again. Redo only works until you do "
                  "something new, so use it right away.",
                  "Auch Rückgängig lässt sich zurücknehmen: Drücke Strg+Y oder wähle "
                  "{menu.bearbeiten} > {menu.bearbeiten.redo}. Das Löschen geschieht erneut. Wiederholen "
                  "geht nur, bis du etwas Neues tust, nutze es also gleich."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          nur_wenn=lambda: z["voll"] > 0 and zurueck(),
          fertig=geloescht,
          knoepfe=skip)
    w.add(titel=_x("Bring everything back", "Alles zurückholen"),
          text=_x("Undo once more with Ctrl+Z. Your E-stop circuit is back, which is the point of the "
                  "step: nothing you do in the drawing area is final while Undo remembers it.",
                  "Mache noch einmal Rückgängig mit Strg+Z. Dein Not-Aus-Kreis ist zurück, und genau "
                  "darum geht es: Nichts, was du in der Zeichenfläche tust, ist endgültig, solange "
                  "Rückgängig es sich merkt."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          nur_wenn=lambda: z["voll"] > 0 and geloescht(),
          fertig=zurueck,
          knoepfe=skip)
    w.ende(("Edit basics done", "Bearbeiten-Grundlagen erledigt"),
           ("Select all, delete, cut, undo and redo are the moves you will use all day. Next: terminal "
            "strips, device numbering and the lists.",
            "Alles markieren, löschen, ausschneiden, rückgängig und wiederholen sind die Griffe, die du "
            "den ganzen Tag brauchst. Als Nächstes: Klemmenleisten, Gerätenummerierung und die "
            "Listen."), 16)


# ================================================================== 15
@lektion(16, ("terminals and lists", "Klemmen und Listen"),
         ("terminals and lists", "Klemmen und Listen"))
def l15(w):
    import re
    t = w.t
    a = t.app
    w.intro(("Lesson 16: terminals and lists", "Lektion 16: Klemmen und Listen"),
            ("Everything that leaves the panel goes through terminals, and electricians build from "
             "lists. You draw a terminal strip as numbered rectangles, let RelayCAD number a device "
             "and write the terminal diagram, connection list and labels. About fifteen minutes.",
             "Alles, was den Schrank verlässt, geht über Klemmen, und Elektriker bauen nach Listen. Du "
             "zeichnest eine Klemmleiste aus nummerierten Rechtecken, lässt RelayCAD ein Gerät "
             "nummerieren und Klemmenplan, Verbindungsliste und Etiketten schreiben. Etwa fünfzehn "
             "Minuten."))
    w.projekt()
    w.blatt("Terminals and lists", "Klemmen und Listen")
    w.blockleiste()
    dev = [G(MOTOR, "Motor 3 phase with ground", "M6", spalte=0, x=40.0, y=130.0),
           G(SENS, "Proximity sensor PNP", "B5", spalte=1, x=110.0, y=130.0),
           G(SENS, "Limit switch NO", "S16", spalte=2, x=160.0, y=130.0)]
    w.geraete(dev, (40.0, 110.0, 160.0), 130.0, draehte=False)
    dev2 = [G(SCHUTZ, "Circuit breaker 3-pole", "Q7", "C16"), G(KONT, "NO contact 3-pole", "K1"),
            G(MOTOR, "Motor 3 phase with ground", "M7", "0.75 kW")]
    w.geraete(dev2, (230.0,), 160.0)
    sensor = dev[1]
    skip = [(_x("Skip this step", "Schritt überspringen"), "weiter")]

    # ---- the feature: a terminal strip drawn as rectangles
    def kasten():
        return [e for e in t._liste() if isinstance(e, Klemme) and getattr(e, "darstellung", "") == "kasten"]

    def streifen():
        ks = kasten()
        for k in ks:
            n1 = any(abs(o.y - k.y) < 0.1 and abs(o.x - k.x - 5.0) < 0.1 for o in ks)
            n2 = any(abs(o.y - k.y) < 0.1 and abs(o.x - k.x - 10.0) < 0.1 for o in ks)
            if n1 and n2:
                return True
        return False

    def ind_versteckt():
        ks = kasten()
        return (any("IND" in (getattr(k, "ausgeblendet", None) or ()) for k in ks)
                and any("IND" not in (getattr(k, "ausgeblendet", None) or ()) for k in ks))

    w.add(titel=_x("A terminal strip from rectangles", "Eine Klemmleiste aus Rechtecken"),
          text=_x("Choose {menu.elektro} > {menu.elektro.klemme}. In the dialog set Appearance to "
                  "\"{dlg.klemme.darstellung.kasten}\", the device tag to X1 and the terminal number to "
                  "1, press OK and click under the motor. Place two more terminals right next to it, "
                  "5 mm apart: the grid snaps you there, and the number counts up by itself. Boxes "
                  "this close sit flush and form a strip.",
                  "Wähle {menu.elektro} > {menu.elektro.klemme}. Stelle im Dialog Darstellung auf "
                  "\"{dlg.klemme.darstellung.kasten}\", das Gerätekennzeichen auf X1 und die "
                  "Klemmennummer auf 1, bestätige mit OK und klicke unter den Motor. Setze zwei weitere "
                  "Klemmen direkt daneben, 5 mm Abstand: Das Raster rastet dich dort ein, und die Nummer "
                  "zählt von selbst hoch. So eng stehende Kästen schließen bündig ab und bilden eine "
                  "Leiste."),
          dialog_text=_x("Pick the rectangle appearance, type X1 as device tag and the number, then "
                         "press OK.",
                         "Wähle die Darstellung als Rechteck, trage X1 als Gerätekennzeichen und die "
                         "Nummer ein und bestätige mit OK."),
          ziel=lambda: t._rect_mm(30, 50, 100, 100, pad=6),
          fertig=streifen,
          hinweis=lambda: (_x("You have rectangle terminals, but three of them need to sit 5 mm apart "
                              "in one row. Move or place them again.",
                              "Du hast Rechteck-Klemmen, aber drei davon müssen mit 5 mm Abstand in "
                              "einer Reihe stehen. Verschiebe oder setze sie neu.")
                           if len(kasten()) >= 3 and not streifen() else ""),
          knoepfe=skip)
    w.add(titel=_x("Name the strip only once", "Die Leiste nur einmal benennen"),
          text=_x("Double-click the second and third terminal and untick show next to the device tag. "
                  "The strip name X1 then appears only once, in front of the row, and the numbers stay.",
                  "Doppelklicke die zweite und dritte Klemme und nimm den Haken bei anzeigen neben dem "
                  "Gerätekennzeichen weg. Der Leistenname X1 steht dann nur einmal vor der Reihe, die "
                  "Nummern bleiben."),
          dialog_text=_x("Untick show beside the device tag, then press OK.",
                         "Nimm den Haken bei anzeigen neben dem Gerätekennzeichen weg und bestätige mit "
                         "OK."),
          ziel=lambda: t._rect_mm(30, 50, 100, 100, pad=6),
          nur_wenn=streifen,
          fertig=ind_versteckt,
          knoepfe=skip)

    # ---- the feature: automatic device numbering
    def ind():
        return wert(sensor.finden(t), "IND")

    def offen():
        return bool(re.fullmatch(r"-?[A-Za-z]+\s*[?*]?", ind()))

    def nummeriert():
        return bool(re.fullmatch(r"-?[A-Za-z]+\d+", ind()))

    w.add(titel=_x("Leave a device without a number", "Ein Gerät ohne Nummer lassen"),
          text=_x("Automatic numbering fills in devices that have a letter but no number. Double-click "
                  "the proximity sensor B5 and change its device tag to B? (a letter and a question "
                  "mark), then press OK.",
                  "Die automatische Nummerierung füllt Geräte, die einen Buchstaben, aber keine Nummer "
                  "haben. Doppelklicke den Näherungssensor B5 und ändere sein Gerätekennzeichen in B? "
                  "(ein Buchstabe und ein Fragezeichen), bestätige mit OK."),
          dialog_text=_x("Type B? as device tag, then press OK.",
                         "Trage B? als Gerätekennzeichen ein und bestätige mit OK."),
          ziel=lambda: t._rect_mm(*sensor.rahmen(), pad=6),
          fertig=offen,
          knoepfe=skip)
    w.add(titel=_x("Number the devices", "Die Geräte nummerieren"),
          text=_x("Choose {menu.projekt} > {menu.projekt.nummerieren}. Devices without a number get "
                  "the next free one, continuing after the highest number in the project; numbers that "
                  "exist stay. If it asks whether to number the whole project or this sheet only, "
                  "answer No (this sheet only), then confirm.",
                  "Wähle {menu.projekt} > {menu.projekt.nummerieren}. Geräte ohne Nummer bekommen die "
                  "nächste freie, fortlaufend nach der höchsten Nummer im Projekt; vorhandene Nummern "
                  "bleiben. Fragt es, ob das ganze Projekt oder nur dieses Blatt nummeriert werden soll, "
                  "antworte mit Nein (nur dieses Blatt) und bestätige dann."),
          ziel=lambda: t._rect_menue("menu.projekt"),
          nur_wenn=offen,
          fertig=nummeriert,
          knoepfe=skip)
    w.bericht(["klemmen", "verbindungen", "etiketten"], ("Create the lists", "Die Listen erzeugen"))
    w.bericht(["klemmen", "verbindungen", "etiketten", "checkliste"],
              ("A tick list for the workshop", "Eine Checkliste für die Werkstatt"),
              ("print it: every part to mount and every wire, with columns to tick off",
               "zum Ausdrucken: jedes Bauteil und jede Ader, mit Spalten zum Abhaken"))
    def etiketten_da():
        return bool(getattr(a, "_etiketten_ziel", None))

    w.add(titel=_x("Data for the label printer","Daten für den Beschriftungsdrucker"),
          text=_x("Choose {menu.projekt} > {menu.projekt.etiketten} and save the Excel file. It has one row per "
                  "label to print, on separate sheets for devices, terminals, cables (two per cable) and wire "
                  "ends (with the far end). The software of a marker printer imports it.",
                  "Wähle {menu.projekt} > {menu.projekt.etiketten} und speichere die Excel-Datei. Sie hat je "
                  "Etikett eine Zeile, getrennt nach Geräten, Klemmen, Kabeln (zwei je Kabel) und Aderenden "
                  "(mit Gegenstelle). Die Software eines Beschriftungsdruckers liest sie ein."),
          ziel=lambda: t._rect_menue("menu.projekt"),
          fertig=etiketten_da,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.ende(("Build from lists", "Nach Listen bauen"),
           ("The terminal diagram shows every strip, the connection list says what goes where, and the "
            "label list gives the electrician every label to print. Next: the panel layout.",
            "Der Klemmenplan zeigt jede Leiste, die Verbindungsliste sagt, was wohin geht, und die "
            "Etikettenliste liefert dem Elektriker alle Beschriftungen zum Drucken. Als Nächstes: der "
            "Schrankaufbau."), 17)


# ================================================================== 16
@lektion(17, ("panel layout", "Schrankaufbau"),
         ("panel layout", "Schrankaufbau"))
def l16(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 17: panel layout", "Lektion 17: Schrankaufbau"),
            ("A circuit diagram says how things connect; a panel layout says where they sit. You place a "
             "DIN rail and the real footprints of the devices in millimetres, then set up the sheet for "
             "it: sheet size, sheet type, unit and chain dimensions. Press Place all for me on the "
             "first card to skip the placing. About fifteen minutes.",
             "Ein Stromlaufplan sagt, wie verbunden wird; ein Schrankaufbau sagt, wo etwas sitzt. Du "
             "setzt eine Hutschiene und die echten Grundrisse der Geräte in Millimetern und richtest "
             "dann das Blatt dafür ein: Blattgröße, Blattart, Einheit und Kettenbemaßung. Mit Alle für "
             "mich platzieren auf der ersten Karte sparst du dir das Setzen. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Panel layout", "Schrankaufbau")
    w.blockleiste()

    def fp(sym, ind, x, groesse=None):
        return G(SCHRANK, sym, ind, x=x, y=100.0, spalte=0, ind_tag="DEV", groesse=groesse)

    dev = [G(SCHRANK, "DIN rail 500 mm", "DIN", x=250.0, y=100.0),
           fp("Panel MCB 3-pole", "-Q2", 45.0),
           fp("Panel contactor 3-pole", "-K4", 100.0),
           fp("Panel motor protection switch", "-Q6", 150.0),
           fp("Panel power supply 24 V", "-G1", 210.0),
           fp("Panel interface relay", "-K11", 260.0),
           fp("Panel PLC module", "-A1", 320.0),
           fp("Panel terminal block", "-X1", 370.0),
           fp("Panel VFD", "-U1", 440.0)]
    for g in dev:
        g.ind_tag = "DEV"
    dev[0].groesse = (500.0, 35.0)
    dev[1].groesse = (52.5, 90.0)
    dev[2].groesse = (45.0, 85.0)
    dev[3].groesse = (45.0, 90.0)
    dev[4].groesse = (60.0, 125.0)
    dev[5].groesse = (15.5, 80.0)
    dev[6].groesse = (45.0, 100.0)
    dev[7].groesse = (6.2, 42.0)
    dev[8].groesse = (90.0, 190.0)
    # ---- the features: sheet size, sheet type, unit, dimensions
    skip = [(_x("Skip this step", "Schritt überspringen"), "weiter")]

    def breite():
        from relaycad.model.core import ZEICHNUNGSFORMATE
        try:
            return ZEICHNUNGSFORMATE[a.layout_format][0]
        except Exception:
            return 0

    def blatt():
        p = projekt(t)
        return p.blaetter[p.aktiv] if p is not None and p.blaetter else None

    def art():
        b = blatt()
        return a._art_schluessel(b.art) if b is not None else ""

    def format_ziel():
        try:
            for name in ("cb_fmt2", "cb_fmt"):
                wdg = getattr(a, name, None)
                if wdg is not None and wdg.winfo_ismapped():
                    return t._rect(wdg)
        except Exception:
            pass
        return t._rect_baum()

    w.info(("Real sizes, same names", "Echte Größen, dieselben Namen"),
           ("Footprints are drawn in real millimetres (a 3-pole breaker is 52.5 mm wide), and each one "
            "carries the device name of the circuit sheets, such as -Q2, so panel and diagrams stay one "
            "project. The rail is 500 mm long, longer than an A4 sheet: the sheet has to grow.",
            "Grundrisse sind in echten Millimetern gezeichnet (ein 3-poliger Schutzschalter ist 52,5 mm "
            "breit), und jeder trägt den Gerätenamen der Stromlaufpläne, etwa -Q2, so bleiben Aufbau "
            "und Pläne ein Projekt. Die Schiene ist 500 mm lang, länger als ein A4-Blatt: Das Blatt "
            "muss wachsen."),
           ziel=lambda: t._rect_mm(40, 40, 480, 160, pad=6))

    w.add(titel=_x("Make the sheet big enough", "Das Blatt groß genug machen"),
          text=_x("Set the sheet size to A2 or larger. With the EPLAN interface style press F2 and use "
                  "Sheet format under Page setup; with the Classic style use the Sheet format box in "
                  "the toolbar. With page view on, the page grows with it and the whole rail sits on it.",
                  "Stelle die Blattgröße auf A2 oder größer. Im EPLAN-Oberflächenstil drücke F2 und "
                  "nimm Blattformat unter Seite einrichten; im klassischen Stil nimm das Feld "
                  "Blattformat in der Werkzeugleiste. Mit Blattansicht wächst die Seite mit, und die "
                  "ganze Schiene liegt darauf."),
          ziel=format_ziel,
          fertig=lambda: breite() >= 594,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.geraete(dev, (250.0,), 100.0, draehte=False)
    w.add(titel=_x("Give the sheet its type", "Dem Blatt seine Art geben"),
          text=_x("Press F2 and set Sheet type to Panel layout. Grid and snap switch to 10 mm, a "
                  "sensible step for devices that are tens of millimetres wide; the status bar tells "
                  "you.",
                  "Drücke F2 und setze Art des Blatts auf Gestellansicht. Raster und Fang springen auf "
                  "10 mm, ein sinnvoller Schritt für Geräte, die zig Millimeter breit sind; die "
                  "Statusleiste sagt es dir."),
          ziel=lambda: t._rect_baum(),
          nur_wenn=lambda: bool(t._eplan()),
          fertig=lambda: art() == "gestell",
          knoepfe=skip)
    z = {"cm": False}

    def einheit():
        try:
            return str(a.einheit.get())
        except Exception:
            return ""

    def cm_dann_mm():
        if einheit() == "cm":
            z["cm"] = True
        return z["cm"] and einheit() == "mm"

    w.add(titel=_x("Try another unit", "Eine andere Einheit probieren"),
          text=_x("Open the {menu.format} menu (Classic style: the Unit box in the toolbar) and set Unit "
                  "to cm. Move the mouse over the drawing: the X and Y values in the status bar now "
                  "count in cm, and so do distances you type. Then set Unit back to mm, because "
                  "everything in this lesson is in millimetres.",
                  "Öffne das Menü {menu.format} (klassischer Stil: das Feld Einheit in der "
                  "Werkzeugleiste) und stelle Einheit auf cm. Bewege die Maus über die Zeichnung: Die "
                  "X- und Y-Werte in der Statusleiste zählen jetzt in cm, ebenso Abstände, die du "
                  "eintippst. Stelle die Einheit dann wieder auf mm, denn alles in dieser Lektion ist "
                  "in Millimetern."),
          ziel=lambda: t._rect_menue("menu.format"),
          vorher=lambda: z.update(cm=False),
          fertig=cm_dann_mm,
          hinweis=lambda: (_x("Now set the unit back to mm.", "Stelle die Einheit jetzt wieder auf mm.")
                           if einheit() == "cm" else ""),
          knoepfe=skip)

    def masse():
        from relaycad.model.core import Bemassung
        return [e for e in t._liste() if isinstance(e, Bemassung)]

    w.add(titel=_x("Dimension the row", "Die Reihe bemaßen"),
          text=_x("Choose {menu.einfuegen} > {menu.einfuegen.bemassung} > Chain dimension. With object "
                  "snap on (F3) click the left and right edge of the first device, then the height of "
                  "the dimension line. After that one click per further point is enough: click the "
                  "right edge of the next devices. Right-click or Esc ends it. You need at least three "
                  "dimensions.",
                  "Wähle {menu.einfuegen} > {menu.einfuegen.bemassung} > Kettenbemaßung. Klicke mit "
                  "Objektfang (F3) die linke und rechte Kante des ersten Geräts, dann die Höhe der "
                  "Maßlinie. Danach reicht ein Klick je weiterem Punkt: Klicke die rechte Kante der "
                  "nächsten Geräte. Rechtsklick oder Esc beendet es. Du brauchst mindestens drei "
                  "Maße."),
          ziel=lambda: t._rect_mm(40, 40, 480, 160, pad=6),
          fertig=lambda: len(masse()) >= 3,
          knoepfe=skip)
    w.add(titel=_x("Change a dimension's text", "Den Text eines Maßes ändern"),
          text=_x("Double-click one dimension. Its properties list the field Displayed text with the "
                  "measured value. Type your own text there, for example 52.5 wide, and press Enter. "
                  "Clearing the field shows the measurement again.",
                  "Doppelklicke ein Maß. Seine Eigenschaften zeigen das Feld Angezeigter Text mit dem "
                  "gemessenen Wert. Trage dort einen eigenen Text ein, etwa 52,5 breit, und bestätige "
                  "mit Enter. Ein leeres Feld zeigt wieder die Messung."),
          nur_wenn=lambda: len(masse()) >= 1,
          fertig=lambda: any(str(getattr(e, "text_override", "")).strip() for e in masse()),
          knoepfe=skip)
    w.ende(("The panel is laid out", "Der Schrank ist aufgebaut"),
           ("The ducts and the print scale come in lesson 19. Next: the real cabinet in 3D, to check "
            "that all of this fits.",
            "Die Kanäle und den Druckmaßstab behandelt Lektion 19. Als Nächstes: der echte Schrank in "
            "3D, um zu prüfen, ob das alles passt."), 18)


# ================================================================== 17
@lektion(18, ("3D cabinet", "3D-Schaltschrank"), ("cabinet in 3D", "Schaltschrank in 3D"))
def l17(w):
    from relaycad.model.core import Gruppe3D, Koerper3D, Skizze3D
    t = w.t
    a = t.app
    ueber = [(_x("Skip this step", "Schritt überspringen"), "weiter")]
    w.intro(("Lesson 18: the control cabinet in 3D", "Lektion 18: der Schaltschrank in 3D"),
            ("You build a control cabinet in 3D and then try the solid tools on it: boxes, round edges, "
             "holes, extrusions, merging, 3D blocks and the manipulator. There are no devices to place in "
             "this lesson. About twenty minutes.",
             "Du baust einen Schaltschrank in 3D und probierst daran die Körperwerkzeuge aus: Quader, "
             "Kanten abrunden, Löcher, Extrudieren, Verschmelzen, 3D-Blöcke und den Manipulator. In dieser "
             "Lektion setzt du keine Geräte. Etwa zwanzig Minuten."))
    w.projekt()
    w.blatt("Cabinet 3D", "Schrank 3D")
    w.reiter("3d", ("Click the {tb.ws.3d} tab. Its toolbar and the {menu.3d} menu hold the solid tools "
                    "and the cabinet.",
                    "Klicke den Reiter {tb.ws.3d}. Seine Werkzeugleiste und das Menü {menu.3d} enthalten "
                    "die Körperwerkzeuge und den Schaltschrank."))

    # ---- what is on the sheet (read from the model, not from what the user clicked)
    def dinge():
        return [e for e in t._liste() if isinstance(e, (Koerper3D, Gruppe3D))]

    def koerper():
        return [k for e in dinge() for k in e.koerper()]

    def frei(bez):
        return [e for e in t._liste() if isinstance(e, Koerper3D) and e.bez == bez]

    def schraenke():
        return [e for e in t._liste() if isinstance(e, Gruppe3D) and str(e.name).startswith("Schaltschrank")]

    def skizzen():
        return [e for e in t._liste() if isinstance(e, Skizze3D)]

    def netze():
        return [e for e in t._liste() if isinstance(e, Koerper3D) and e.art == "netz"]

    def gerundet():
        return sum(1 for k in koerper() if k.r_oben > 0 or k.r_unten > 0 or k.glatt)

    def locher():
        return sum(len(k.loecher) + len(k.ausschnitte) for k in koerper())

    def zaehl_gruppen(e):
        if not isinstance(e, Gruppe3D):
            return 0
        return 1 + sum(zaehl_gruppen(x) for x in e.teile)

    def gruppen():
        return sum(zaehl_gruppen(e) for e in dinge())

    def lage():
        out = []
        for e in dinge():
            try:
                b = e.bbox3()
                out.append(tuple(round(v, 1) for v in b) if b else None)
            except Exception:
                out.append(None)
        return tuple(out)

    def gewaehlt():
        return sum(1 for e in getattr(a, "auswahl", ()) if isinstance(e, (Koerper3D, Gruppe3D)))

    z = {"rund": 0, "loch": 0, "ex": 0, "gr": 0, "lage": ()}

    w.add(titel=_x("Build the cabinet", "Den Schrank bauen"),
          text=_x("Choose {menu.3d} > {menu.3d.schrank}. In the list pick 800 x 1800 x 300, keep the "
                  "mounting plate ticked, tick the door and press OK, then click in the view to place it. "
                  "This also opens the 3D view: drag with the middle mouse button to turn it, with the "
                  "right button to pan. The cabinet is one 3D block of housing, plate and door. "
                  "{menu.3d} > {menu.3d.oeffnen} switches the 3D view off and on again.",
                  "Wähle {menu.3d} > {menu.3d.schrank}. Wähle in der Liste 800 x 1800 x 300, lass die "
                  "Montageplatte angehakt, hake die Tür an und bestätige mit OK. Klicke dann in die "
                  "Ansicht, um den Schrank zu setzen. Dabei öffnet sich auch die 3D-Ansicht: Ziehe mit der "
                  "mittleren Maustaste, um sie zu drehen, mit der rechten Taste, um sie zu verschieben. Der "
                  "Schrank ist ein 3D-Block aus Gehäuse, Platte und Tür. {menu.3d} > {menu.3d.oeffnen} "
                  "schaltet die 3D-Ansicht aus und wieder ein."),
          dialog_text=_x("Pick the size, tick the door, press OK.", "Größe wählen, Tür anhaken, OK."),
          ziel=lambda: t._rect_menue("menu.3d"),
          fertig=lambda: bool(schraenke()),
          knoepfe=ueber)
    w.add(titel=_x("Add a box and round its edges", "Einen Quader setzen und seine Kanten abrunden"),
          text=_x("Choose {menu.3d} > {menu.3d.quader}, enter width 200, depth 150 and height 100, press OK "
                  "and click on the floor beside the cabinet. The box stands for a device that is not in "
                  "the symbol library. Then click the box to select it and choose {menu.3d} > "
                  "{menu.3d.abrunden}: radius 10, tick the top edges and press OK.",
                  "Wähle {menu.3d} > {menu.3d.quader}, trage Breite 200, Tiefe 150 und Höhe 100 ein, "
                  "bestätige mit OK und klicke auf den Boden neben dem Schrank. Der Quader steht für ein "
                  "Gerät, das nicht in der Symbolbibliothek ist. Klicke den Quader dann an, um ihn zu "
                  "wählen, und wähle {menu.3d} > {menu.3d.abrunden}: Radius 10, hake die oberen Kanten an "
                  "und bestätige mit OK."),
          dialog_text=_x("Fill in the size or the radius, then press OK.",
                         "Größe oder Radius eintragen, dann OK."),
          ziel=lambda: t._rect_menue("menu.3d"),
          vorher=lambda: z.update(rund=gerundet()),
          fertig=lambda: gerundet() > z["rund"],
          hinweis=lambda: (_x("First add the box: {menu.3d} > {menu.3d.quader}.",
                              "Setze zuerst den Quader: {menu.3d} > {menu.3d.quader}.")
                           if not frei("Quader") else
                           _x("Click the box to select it, then choose {menu.3d} > {menu.3d.abrunden}.",
                              "Klicke den Quader an und wähle dann {menu.3d} > {menu.3d.abrunden}.")
                           if not gewaehlt() else ""),
          knoepfe=ueber)
    w.add(titel=_x("Cut a hole", "Ein Loch schneiden"),
          text=_x("Pick the Circle tool in the toolbar and move the mouse over the top of the box: the face "
                  "under the cursor turns blue. Click for the centre, type a radius of 15 in the Value field "
                  "and press Enter. Then click the circle to select it and choose {menu.3d} > "
                  "{menu.3d.loch}. A depth of 0 cuts all the way through.",
                  "Wähle das Kreis-Werkzeug der Werkzeugleiste und fahre mit der Maus über die Oberseite "
                  "des Quaders: Die Fläche unter dem Zeiger wird blau. Klicke für den Mittelpunkt, tippe im "
                  "Feld Wert einen Radius von 15 ein und drücke Enter. Klicke dann den Kreis an, um ihn zu "
                  "wählen, und wähle {menu.3d} > {menu.3d.loch}. Die Tiefe 0 schneidet ganz durch."),
          dialog_text=_x("Type the depth (0 = through) and press OK.",
                         "Tiefe eintragen (0 = durchgehend) und OK."),
          ziel=lambda: t._rect_werkzeug("kreis"),
          vorher=lambda: z.update(loch=locher()),
          fertig=lambda: locher() > z["loch"],
          hinweis=lambda: (_x("Draw the circle on the top of the box first.",
                              "Zeichne zuerst den Kreis auf die Oberseite des Quaders.")
                           if not skizzen() else
                           _x("Now click the circle to select it and choose {menu.3d} > {menu.3d.loch}.",
                              "Klicke jetzt den Kreis an und wähle {menu.3d} > {menu.3d.loch}.")),
          knoepfe=ueber)
    w.add(titel=_x("Pull a shape up", "Eine Form hochziehen"),
          text=_x("Draw a second circle with a radius of 20 on the top of the box, away from the hole. "
                  "Select it and choose {menu.3d} > {menu.3d.extrudieren}, then enter a height of 30. The "
                  "flat shape becomes a solid boss on the box.",
                  "Zeichne einen zweiten Kreis mit Radius 20 auf die Oberseite des Quaders, entfernt vom "
                  "Loch. Wähle ihn und wähle {menu.3d} > {menu.3d.extrudieren}, dann gib die Höhe 30 ein. "
                  "Aus der flachen Form wird ein massiver Aufsatz auf dem Quader."),
          dialog_text=_x("Type the height and press OK.", "Höhe eintragen und OK."),
          ziel=lambda: t._rect_menue("menu.3d"),
          vorher=lambda: z.update(ex=len(frei("Extrusion"))),
          fertig=lambda: len(frei("Extrusion")) > z["ex"],
          hinweis=lambda: (_x("Draw the circle on the top of the box first.",
                              "Zeichne zuerst den Kreis auf die Oberseite des Quaders.")
                           if not skizzen() else
                           _x("Click the circle to select it, then choose {menu.3d} > {menu.3d.extrudieren}.",
                              "Klicke den Kreis an und wähle dann {menu.3d} > {menu.3d.extrudieren}.")),
          knoepfe=ueber)
    w.add(titel=_x("Merge the bodies", "Die Körper verschmelzen"),
          text=_x("Drag a window from right to left across the box, so that it touches the box and the boss "
                  "but not the cabinet, and choose {menu.3d} > {menu.3d.verschmelzen}. The two bodies become "
                  "one body, and the hole stays. A merged body can no longer be edited part by part; Ctrl+Z "
                  "gives you the two bodies back.",
                  "Ziehe ein Fenster von rechts nach links über den Quader, sodass es Quader und Aufsatz "
                  "berührt, aber nicht den Schrank, und wähle {menu.3d} > {menu.3d.verschmelzen}. Aus den "
                  "zwei Körpern wird ein Körper, das Loch bleibt. Ein verschmolzener Körper lässt sich nicht "
                  "mehr Teil für Teil bearbeiten; mit Strg+Z hast du die zwei Körper zurück."),
          ziel=lambda: t._rect_menue("menu.3d"),
          fertig=lambda: bool(netze()),
          hinweis=lambda: (_x("Select at least two bodies first: the box and the boss.",
                              "Wähle zuerst mindestens zwei Körper: Quader und Aufsatz.")
                           if gewaehlt() < 2 else ""),
          knoepfe=ueber)
    w.add(titel=_x("Make a 3D block", "Einen 3D-Block bilden"),
          text=_x("Drag a window from right to left across the cabinet and the merged body, and choose "
                  "{menu.3d} > {menu.3d.block}. Name it Cabinet with device. From now on both move as one "
                  "object; {menu.3d} > {menu.3d.aufloesen} splits a block into its parts again.",
                  "Ziehe ein Fenster von rechts nach links über Schrank und verschmolzenen Körper und wähle "
                  "{menu.3d} > {menu.3d.block}. Nenne ihn Schrank mit Gerät. Ab jetzt bewegen sich beide "
                  "als ein Objekt; {menu.3d} > {menu.3d.aufloesen} teilt einen Block wieder in seine Teile."),
          dialog_text=_x("Type a name for the block and press OK.", "Namen für den Block eintragen, OK."),
          ziel=lambda: t._rect_menue("menu.3d"),
          vorher=lambda: z.update(gr=gruppen()),
          fertig=lambda: gruppen() > z["gr"],
          hinweis=lambda: (_x("Select at least two 3D objects first: the cabinet and the merged body.",
                              "Wähle zuerst mindestens zwei 3D-Objekte: Schrank und verschmolzenen Körper.")
                           if gewaehlt() < 2 else ""),
          knoepfe=ueber)
    w.add(titel=_x("Move it with the manipulator", "Mit dem Manipulator verschieben"),
          text=_x("Click the block to select it. Arrows appear: X red, Y green, Z blue. Drag one arrow to "
                  "move the block along that axis only; type a number while dragging for an exact distance "
                  "and confirm with Enter. {menu.3d} > {menu.3d.pivot} moves the pivot point that rotating "
                  "uses, and {menu.3d} > {menu.3d.pivot_zentrum} puts it back in the middle.",
                  "Klicke den Block an, um ihn zu wählen. Pfeile erscheinen: X rot, Y grün, Z blau. Ziehe "
                  "einen Pfeil, um den Block nur entlang dieser Achse zu verschieben; tippe beim Ziehen eine "
                  "Zahl für einen genauen Abstand und bestätige mit Enter. {menu.3d} > {menu.3d.pivot} "
                  "versetzt den Drehpunkt, den das Drehen nutzt, und {menu.3d} > {menu.3d.pivot_zentrum} "
                  "setzt ihn zurück in die Mitte."),
          ziel=lambda: t._rect_menue("menu.3d"),
          vorher=lambda: z.update(lage=lage()),
          fertig=lambda: lage() != z["lage"],
          knoepfe=ueber)
    w.info(("More solid tools", "Weitere Körperwerkzeuge"),
           ("The {menu.3d} menu has more: {menu.3d.pyramide}, {menu.3d.kegel} and {menu.3d.kugel} make "
            "further bodies, {menu.3d.drehen} turns the selection about an axis, and {menu.3d.mass} changes "
            "the size of a body afterwards (a double click does the same).",
            "Das Menü {menu.3d} kann mehr: {menu.3d.pyramide}, {menu.3d.kegel} und {menu.3d.kugel} "
            "erzeugen weitere Körper, {menu.3d.drehen} dreht die Auswahl um eine Achse, und "
            "{menu.3d.mass} ändert die Größe eines Körpers nachträglich (ein Doppelklick tut dasselbe)."),
           ziel=lambda: t._rect_menue("menu.3d"))
    w.ende(("The cabinet is built", "Der Schrank ist gebaut"),
           ("Next: cable ducts, and a printed layout sheet at a proper scale.",
            "Als Nächstes: Kabelkanäle und ein gedrucktes Layoutblatt im richtigen Maßstab."), 19)


# ================================================================== 18
@lektion(19, ("ducts and layout sheet", "Kanäle und Layoutblatt"),
         ("cable ducts, layout", "Kabelkanäle, Layout"))
def l18(w):
    from relaycad.model.core import Kabelkanal, Viewport
    t = w.t
    a = t.app
    ueber = [(_x("Skip this step", "Schritt überspringen"), "weiter")]
    w.intro(("Lesson 19: ducts and a layout sheet", "Lektion 19: Kanäle und Layoutblatt"),
            ("You draw a run of cable ducts, join the pieces with a fitting, and then put the drawing on a "
             "layout: a print sheet with viewports, which are windows onto the drawing at a scale such as "
             "1:5. About fifteen minutes.",
             "Du zeichnest einen Kabelkanal-Zug, verbindest die Stücke mit einem Formstück und setzt die "
             "Zeichnung dann auf ein Layout: ein Druckblatt mit Ansichtsfenstern, das sind Fenster auf die "
             "Zeichnung in einem Maßstab wie 1:5. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Plate and ducts", "Platte und Kanäle")
    w.reiter("bau", ("Click the {tb.ws.bau} tab. The duct tools are on its toolbar and in the {menu.einfuegen} "
                     "menu.",
                     "Klicke den Reiter {tb.ws.bau}. Die Kanalwerkzeuge liegen in seiner Werkzeugleiste und "
                     "im Menü {menu.einfuegen}."))

    def geraden():
        return [e for e in t._liste() if isinstance(e, Kabelkanal) and e.art == "gerade"]

    def formstuecke():
        return [e for e in t._liste() if isinstance(e, Kabelkanal) and e.art != "gerade"]

    def viewports():
        try:
            return [e for e in a.layout_elemente if isinstance(e, Viewport)]
        except Exception:
            return []

    def im_layout():
        try:
            return bool(a._ist_layout())
        except Exception:
            return False

    z = {"n": 0, "vp": 0, "anders": False}

    w.add(titel=_x("Draw the ducts", "Die Kanäle zeichnen"),
          text=_x("Choose {menu.einfuegen} > {menu.einfuegen.kanal}. Type a width of 40 and press OK. Then "
                  "click three points that form an L (left, right, then below the right one) and press "
                  "Enter. Every piece between two clicks is a duct of its own. Ducts sit on their own "
                  "layer, CD.",
                  "Wähle {menu.einfuegen} > {menu.einfuegen.kanal}. Trage die Breite 40 ein und bestätige "
                  "mit OK. Klicke dann drei Punkte, die ein L bilden (links, rechts, dann unter dem rechten "
                  "Punkt), und drücke Enter. Jedes Stück zwischen zwei Klicks ist ein eigener Kanal. Kanäle "
                  "liegen auf einem eigenen Layer, CD."),
          dialog_text=_x("Width 40, then press OK.", "Breite 40, dann OK."),
          ziel=lambda: t._rect_menue("menu.einfuegen") or t._rect_tab("bau"),
          vorher=lambda: z.update(n=len(geraden())),
          fertig=lambda: len(geraden()) >= z["n"] + 2,
          knoepfe=ueber)
    w.add(titel=_x("Join the ducts", "Die Kanäle verbinden"),
          text=_x("Choose {menu.einfuegen} > {menu.einfuegen.kanalverb}, click one duct and then the other. "
                  "RelayCAD creates the matching fitting as a piece of its own: an elbow at a corner, a "
                  "coupler for two ducts in line, a tee where one duct ends at the side of another.",
                  "Wähle {menu.einfuegen} > {menu.einfuegen.kanalverb}, klicke einen Kanal und dann den "
                  "anderen. RelayCAD erzeugt das passende Formstück als eigenes Teil: einen Winkel an einer "
                  "Ecke, einen Verbinder für zwei Kanäle in einer Linie, ein T, wo ein Kanal an der Seite "
                  "eines anderen endet."),
          ziel=lambda: t._rect_menue("menu.einfuegen"),
          fertig=lambda: bool(formstuecke()),
          hinweis=lambda: (_x("Draw at least two ducts first.", "Zeichne zuerst mindestens zwei Kanäle.")
                           if len(geraden()) < 2 else ""),
          knoepfe=ueber)
    w.add(titel=_x("Open the layout", "Das Layout öffnen"),
          text=_x("Choose {menu.ansicht} > {menu.ansicht.layout}. A layout is a print sheet. It stays empty "
                  "until you give it a viewport: a window onto the drawing at a scale of your choice.",
                  "Wähle {menu.ansicht} > {menu.ansicht.layout}. Ein Layout ist ein Druckblatt. Es bleibt "
                  "leer, bis du ihm ein Ansichtsfenster gibst: ein Fenster auf die Zeichnung in einem "
                  "Maßstab deiner Wahl."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          fertig=im_layout,
          knoepfe=ueber)
    w.add(titel=_x("Place a viewport", "Ein Ansichtsfenster setzen"),
          text=_x("Choose {menu.einfuegen} > {menu.einfuegen.viewport}. Click one corner of the window, then "
                  "the opposite corner. The viewport shows the ducts you drew.",
                  "Wähle {menu.einfuegen} > {menu.einfuegen.viewport}. Klicke eine Ecke des Fensters, dann "
                  "die gegenüberliegende Ecke. Das Ansichtsfenster zeigt die Kanäle, die du gezeichnet "
                  "hast."),
          ziel=lambda: t._rect_menue("menu.einfuegen"),
          vorher=lambda: z.update(vp=len(viewports())),
          fertig=lambda: len(viewports()) > z["vp"],
          hinweis=lambda: (_x("A viewport only goes onto a layout: choose {menu.ansicht} > "
                              "{menu.ansicht.layout} first.",
                              "Ein Ansichtsfenster gehört auf ein Layout: Wähle zuerst {menu.ansicht} > "
                              "{menu.ansicht.layout}.") if not im_layout() else ""),
          knoepfe=ueber)

    def massstab_ok():
        vps = viewports()
        if any(abs(v.zoom - 0.2) > 1e-6 for v in vps):
            z["anders"] = True
        return z["anders"] and any(abs(v.zoom - 0.2) <= 1e-6 for v in vps)

    w.add(titel=_x("Set the scale to 1:5", "Den Maßstab auf 1:5 stellen"),
          text=_x("Double-click inside the viewport to activate it, then pick 1:5 in the Scale list of the "
                  "view bar above the sheet. At 1:5, 100 mm of the drawing are 20 mm on paper. If it "
                  "already reads 1:5, pick another scale first and then 1:5 again.",
                  "Doppelklicke ins Ansichtsfenster, um es zu aktivieren, und wähle dann 1:5 in der Liste "
                  "Maßstab der Ansichtsleiste über dem Blatt. Bei 1:5 sind 100 mm der Zeichnung 20 mm auf "
                  "dem Papier. Steht dort schon 1:5, wähle erst einen anderen Maßstab und dann noch einmal "
                  "1:5."),
          fertig=massstab_ok,
          knoepfe=ueber)
    w.add(titel=_x("Lock the scale", "Den Maßstab sperren"),
          text=_x("Tick {vp.leiste.sperren} in the view bar. A locked viewport keeps its scale, so nobody "
                  "changes it by mistake while zooming.",
                  "Hake {vp.leiste.sperren} in der Ansichtsleiste an. Ein gesperrtes Ansichtsfenster "
                  "behält seinen Maßstab, sodass ihn beim Zoomen niemand versehentlich ändert."),
          fertig=lambda: any(v.gesperrt for v in viewports()),
          hinweis=lambda: (_x("Activate the viewport first by double-clicking it.",
                              "Aktiviere das Ansichtsfenster zuerst mit einem Doppelklick.")
                           if getattr(a, "_aktiver_viewport", None) is None else ""),
          knoepfe=ueber)
    w.info(("One sheet, several views", "Ein Blatt, mehrere Ansichten"),
           ("Every viewport has its own scale, so one layout can hold an overview at 1:10 and a detail at "
            "1:2. A viewport can also show the model as a 3D view: select it and press the 3D symbol, as "
            "in lesson 18.",
            "Jedes Ansichtsfenster hat seinen eigenen Maßstab, ein Layout kann also eine Übersicht in 1:10 "
            "und ein Detail in 1:2 enthalten. Ein Ansichtsfenster kann das Modell auch als 3D-Ansicht "
            "zeigen: Wähle es und drücke das 3D-Symbol, wie in Lektion 18."))
    w.ende(("Layout sheet done", "Layoutblatt fertig"),
           ("Next: specify the parts and create the bill of materials.",
            "Als Nächstes: Bauteile festlegen und die Stückliste erzeugen."), 20)


# ================================================================== 19
def _meldung_gezeigt(a, *schluessel):
    """True while the status line shows one of these program messages. The texts have gaps like {n}
    for numbers and names, which match anything."""
    import re
    from relaycad.common.i18n import tr
    try:
        text = str(a.status.get())
    except Exception:
        return False
    for k in schluessel:
        teile = re.split(r"\{[a-z0-9_]+\}", tr(k))
        if re.fullmatch(".*".join(re.escape(x) for x in teile), text, re.S):
            return True
    return False


def _aktives_blatt_bericht(t):
    """Report type of the open sheet ("stueckliste" ...), or "" for a drawing sheet."""
    p = projekt(t)
    try:
        return str(p.blaetter[p.aktiv].bericht or "")
    except Exception:
        return ""


@lektion(20, ("parts and bill of materials", "Bauteile und Stückliste"),
         ("parts list", "Stückliste"))
def l19(w):
    t = w.t
    a = t.app
    ueber = [(_x("Skip this step", "Schritt überspringen"), "weiter")]
    w.intro(("Lesson 20: parts and bill of materials", "Lektion 20: Bauteile und Stückliste"),
            ("A drawing says what is needed; the bill of materials says what to buy. You record the "
             "manufacturer and order number of a motor type once in the parts catalogue, apply a catalogue "
             "part to a device, create the bill of materials and write the lists to CSV and Excel. "
             "About fifteen minutes.",
             "Eine Zeichnung sagt, was gebraucht wird; die Stückliste sagt, was einzukaufen ist. Du "
             "hinterlegst Hersteller und Bestellnummer eines Motortyps einmal im Bauteilkatalog, wendest "
             "ein Katalogteil auf ein Gerät an, erzeugst die Stückliste und schreibst die Listen als CSV "
             "und Excel. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Parts", "Bauteile")
    w.blockleiste()
    m = [G(MOTOR, "Motor 3 phase", "M8", "0.75 kW"), G(MOTOR, "Motor 3 phase", "M9", "0.75 kW")]
    w.geraete(m, (60.0, 120.0), 160.0, draehte=False)
    w.info(("Same part, same type", "Gleiches Teil, gleicher Typ"),
           ("M8 and M9 are two devices but one part: both carry the type 0.75 kW. The bill of materials "
            "groups by type, so it lists the motor once with a quantity of 2. Spell a type the same way "
            "every time.",
            "M8 und M9 sind zwei Geräte, aber ein Teil: Beide tragen den Typ 0.75 kW. Die Stückliste "
            "gruppiert nach Typ und führt den Motor deshalb einmal mit Menge 2 auf. Schreibe einen Typ "
            "immer gleich."),
           ziel=lambda: t._rect_mm(40, 40, 150, 190, pad=6))

    def katalog():
        p = projekt(t)
        return list(p.daten.get("bauteile", [])) if p is not None else []

    def zeile():
        return [e for e in katalog() if str(e.get("typ", "")).strip().upper() == "0.75 KW"]

    def katalog_ok():
        return any(str(e.get("bestellnr", "")).strip() and str(e.get("hersteller", "")).strip()
                   for e in zeile())

    w.add(titel=_x("The parts catalogue", "Der Bauteilkatalog"),
          text=_x("Choose {menu.projekt} > {menu.projekt.bauteile}. Press {txt.0247} so that the types of "
                  "your drawing appear, then double-click the line 0.75 kW. Fill in a manufacturer and an "
                  "order number, press OK, and press OK again in the catalogue. The catalogue holds this "
                  "once per type: every device of that type uses it.",
                  "Wähle {menu.projekt} > {menu.projekt.bauteile}. Drücke {txt.0247}, damit die Typen "
                  "deiner Zeichnung erscheinen, und doppelklicke dann die Zeile 0.75 kW. Trage Hersteller "
                  "und Bestellnummer ein, bestätige mit OK und noch einmal mit OK im Katalog. Der Katalog "
                  "hält das einmal je Typ: Jedes Gerät dieses Typs nutzt es."),
          ziel=lambda: t._rect_menue(1),
          fertig=katalog_ok,
          hinweis=lambda: (_x("The 0.75 kW line still needs both a manufacturer and an order number.",
                              "Die Zeile 0.75 kW braucht noch Hersteller und Bestellnummer.")
                           if zeile() else ""),
          knoepfe=ueber)

    def hersteller_gesetzt():
        return any(wert(g.finden(t), "MAN") for g in m)

    w.add(titel=_x("Apply a catalogue part to a device", "Ein Katalogteil auf ein Gerät anwenden"),
          text=_x("Click motor M8 to select it and choose {menu.projekt} > {menu.projekt.katteil}. Pick the "
                  "0.75 kW line and press {dlg.kat.waehlen}. The type and the manufacturer are written "
                  "into the device: double-click M8 to see them.",
                  "Klicke den Motor M8 an, um ihn zu wählen, und wähle {menu.projekt} > "
                  "{menu.projekt.katteil}. Wähle die Zeile 0.75 kW und drücke {dlg.kat.waehlen}. Typ und "
                  "Hersteller werden ins Gerät geschrieben: Doppelklicke M8, um sie zu sehen."),
          ziel=lambda: t._rect_mm(*m[0].rahmen(), pad=6),
          fertig=hersteller_gesetzt,
          hinweis=lambda: (_x("The catalogue has no 0.75 kW line with a manufacturer yet. Do the previous "
                              "step first.",
                              "Der Katalog hat noch keine Zeile 0.75 kW mit Hersteller. Mache zuerst den "
                              "vorigen Schritt.") if not katalog_ok() else ""),
          knoepfe=ueber)
    w.bericht(["stueckliste"], ("Create the bill of materials", "Die Stückliste erzeugen"),
              zusatz=("every device of the whole project, with quantities",
                      "alle Geräte des ganzen Projekts mit Mengen"))
    w.add(titel=_x("Read the list", "Die Liste lesen"),
          text=_x("Click the new sheet {rep.stueckliste} in the sheet list. Each line is one type with its "
                  "quantity, manufacturer and order number: the 0.75 kW motor stands once with a quantity "
                  "of 2. A line without an order number means that type is missing in the catalogue. A "
                  "list is a snapshot, so create it again after every change.",
                  "Klicke in der Blattliste das neue Blatt {rep.stueckliste} an. Jede Zeile ist ein Typ mit "
                  "Menge, Hersteller und Bestellnummer: Der 0,75-kW-Motor steht einmal mit der Menge 2 da. "
                  "Eine Zeile ohne Bestellnummer heißt: Der Typ fehlt im Katalog. Eine Liste ist eine "
                  "Momentaufnahme, erzeuge sie also nach jeder Änderung neu."),
          ziel=lambda: t._rect_baum(),
          nur_wenn=lambda: _aktives_blatt_bericht(t) != "stueckliste",
          fertig=lambda: _aktives_blatt_bericht(t) == "stueckliste",
          knoepfe=ueber)
    z = {"listen": False}

    def listen_fertig():
        z["listen"] = z["listen"] or _meldung_gezeigt(a, "msg.doku.listen_fertig")
        return z["listen"]

    w.add(titel=_x("Export the lists", "Die Listen exportieren"),
          text=_x("Choose {menu.projekt} > {menu.projekt.doku_listen}, tick the lists you want (at least the "
                  "parts list), press OK and choose a file name. The file type decides the format: one Excel "
                  "or OpenDocument workbook with a sheet per list, or one CSV file per list.",
                  "Wähle {menu.projekt} > {menu.projekt.doku_listen}, hake die gewünschten Listen an "
                  "(mindestens die Stückliste), bestätige mit OK und wähle einen Dateinamen. Der Dateityp "
                  "bestimmt das Format: eine Excel- oder OpenDocument-Mappe mit einem Blatt je Liste oder "
                  "eine CSV-Datei je Liste."),
          ziel=lambda: t._rect_menue(1),
          vorher=lambda: z.update(listen=False),
          fertig=listen_fertig,
          knoepfe=ueber)
    w.ende(("Parts specified", "Bauteile festgelegt"),
           ("Last lesson: check, document and export the whole project.",
            "Letzte Lektion: das ganze Projekt prüfen, dokumentieren und exportieren."), 21)


# ================================================================== 20
@lektion(21, ("finish the project", "Projekt abschließen"), ("finish the project", "Projekt abschließen"))
def l20(w):
    t = w.t
    a = t.app
    ueber = [(_x("Skip this step", "Schritt überspringen"), "weiter")]
    w.intro(("Lesson 21: finish the project", "Lektion 21: das Projekt abschließen"),
            ("A drawing set is done when it is checked, numbered, documented and exported. You run the "
             "project check, number the devices, record a revision, create the full documentation, read "
             "the revision overview and save the whole project as a PDF. About fifteen minutes.",
             "Ein Plansatz ist fertig, wenn er geprüft, nummeriert, dokumentiert und exportiert ist. Du "
             "startest die Projektprüfung, nummerierst die Geräte, trägst eine Revision ein, erzeugst die "
             "gesamte Dokumentation, liest die Revisionsübersicht und speicherst das ganze Projekt als "
             "PDF. Etwa fünfzehn Minuten."))
    w.projekt()

    def pruefung_offen():
        try:
            from relaycad.ui.dialogs import PruefungDialog
            return any(isinstance(c, PruefungDialog) and c.winfo_exists() for c in a.root.winfo_children())
        except Exception:
            return False

    z = {"offen": False, "num": False, "pdf": False}

    def pruefung_fertig():
        if pruefung_offen():
            z["offen"] = True
            return False
        return z["offen"]

    w.add(titel=_x("Check the project", "Projekt prüfen"),
          text=_x("Choose {menu.projekt} > {menu.projekt.pruefen}. The result list opens: it looks for "
                  "duplicate device names, open pins, missing cross references and similar slips. "
                  "Double-click a line to jump to the place. Fix what it finds and press {dlg.pr.neu} until "
                  "it is quiet, then close the list with {dlg.schliessen}.",
                  "Wähle {menu.projekt} > {menu.projekt.pruefen}. Die Ergebnisliste öffnet sich: Sie sucht "
                  "doppelte Gerätenamen, offene Anschlüsse, fehlende Querverweise und ähnliche Fehler. "
                  "Doppelklicke eine Zeile, um zur Stelle zu springen. Behebe die Funde und drücke "
                  "{dlg.pr.neu}, bis Ruhe ist, und schließe die Liste dann mit {dlg.schliessen}."),
          ziel=lambda: t._rect_menue(1),
          vorher=lambda: z.update(offen=pruefung_offen()),
          fertig=pruefung_fertig,
          knoepfe=ueber)

    def numeriert():
        z["num"] = z["num"] or _meldung_gezeigt(a, "txt.0052", "txt.0186", "txt.0187")
        return z["num"]

    w.add(titel=_x("Number the devices", "Geräte nummerieren"),
          text=_x("Choose {menu.projekt} > {menu.projekt.nummerieren}. RelayCAD tells you how many devices "
                  "it will number, for example K to K1, K2 and so on, and asks you to confirm: answer Yes. "
                  "Devices that already have a full name are left alone. Do this before the lists, not "
                  "after.",
                  "Wähle {menu.projekt} > {menu.projekt.nummerieren}. RelayCAD nennt dir, wie viele Geräte "
                  "es nummeriert, zum Beispiel K zu K1, K2 und so weiter, und bittet um Bestätigung: "
                  "Antworte mit Ja. Geräte, die schon einen vollen Namen haben, bleiben unberührt. Mache "
                  "das vor den Listen, nicht danach."),
          ziel=lambda: t._rect_menue(1),
          vorher=lambda: z.update(num=False),
          fertig=numeriert,
          knoepfe=ueber)

    def revision_da():
        p = projekt(t)
        rev = p.daten.get("rev") if p is not None else None
        return any(isinstance(r, dict) and str(r.get("stand", "")).strip() and str(r.get("aenderung", "")).strip()
                   for r in (rev if isinstance(rev, list) else []))

    w.add(titel=_x("Record a revision", "Eine Revision eintragen"),
          text=_x("Choose {menu.projekt} > {menu.projekt.eigenschaften}. In the revision table fill the "
                  "first row: an index such as A, what changed, your name and a date. Press OK. Every "
                  "change after release needs a row like this.",
                  "Wähle {menu.projekt} > {menu.projekt.eigenschaften}. Fülle im Änderungsindex die erste "
                  "Zeile: einen Stand wie A, was sich geändert hat, deinen Namen und ein Datum. Bestätige "
                  "mit OK. Jede Änderung nach der Freigabe braucht eine solche Zeile."),
          ziel=lambda: t._rect_menue(1),
          fertig=revision_da,
          knoepfe=ueber)
    w.bericht(["deckblatt", "inhalt", "geraete", "klemmen", "kabel", "verbindungen", "stueckliste",
               "sps", "revisionen"], ("Create the full documentation", "Die gesamte Dokumentation erzeugen"),
              zusatz=("cover sheet, contents, device list, terminals, cables, connections, parts list, "
                      "PLC list, revision overview", "Deckblatt, Inhalt, Geräteliste, Klemmen, Kabel, "
                      "Verbindungen, Stückliste, SPS-Liste, Revisionsübersicht"))
    w.add(titel=_x("Read the revision overview", "Die Revisionsübersicht lesen"),
          text=_x("Click the sheet {rep.revisionen} in the sheet list. It lists the revision rows you "
                  "just entered, so a reader sees at a glance what changed since release.",
                  "Klicke in der Blattliste das Blatt {rep.revisionen} an. Es listet die Revisionszeilen, "
                  "die du eben eingetragen hast, sodass man auf einen Blick sieht, was sich seit der "
                  "Freigabe geändert hat."),
          ziel=lambda: t._rect_baum(),
          nur_wenn=lambda: _aktives_blatt_bericht(t) != "revisionen",
          fertig=lambda: _aktives_blatt_bericht(t) == "revisionen",
          knoepfe=ueber)

    def pdf_fertig():
        z["pdf"] = z["pdf"] or _meldung_gezeigt(a, "msg.druckp.pdf_gespeichert")
        return z["pdf"]

    w.add(titel=_x("Save the whole project as a PDF", "Das ganze Projekt als PDF speichern"),
          text=_x("Choose {menu.projekt} > {menu.projekt.drucken}. Press {dlg.druckp.alle} to take every "
                  "sheet, then press {dlg.druck.pdf} and choose a file name. All sheets go into one PDF "
                  "for the customer. Open it and look at it.",
                  "Wähle {menu.projekt} > {menu.projekt.drucken}. Drücke {dlg.druckp.alle}, um alle Blätter "
                  "zu nehmen, drücke dann {dlg.druck.pdf} und wähle einen Dateinamen. Alle Blätter kommen "
                  "in ein PDF für den Kunden. Öffne es und sieh es dir an."),
          ziel=lambda: t._rect_menue(1),
          vorher=lambda: z.update(pdf=False),
          fertig=pdf_fertig,
          knoepfe=ueber)
    w.add(titel=_x("The checklist", "Die Checkliste"),
          text=_x("Before you hand it over: the project check is quiet, every device has a name and a type, "
                  "the lists and the PDF were created after the last change (they are snapshots, so write "
                  "the CSV and Excel files again too), and the revision table is up to date. You have "
                  "finished the series. Thank you for building with RelayCAD.",
                  "Bevor du übergibst: Die Projektprüfung ist ruhig, jedes Gerät hat einen Namen und "
                  "einen Typ, die Listen und das PDF wurden nach der letzten Änderung erzeugt (sie sind "
                  "Momentaufnahmen, schreibe also auch die CSV- und Excel-Dateien neu) und der "
                  "Änderungsindex ist aktuell. Du hast die Serie abgeschlossen. Danke, dass du mit "
                  "RelayCAD gebaut hast."),
          knoepfe=w.fertig_knopf())


# ================================================================== menu structure
SPUREN = (
    (("Foundations", "Grundlagen"), (3, 4)),
    (("Motor circuits", "Motorstromkreise"), (5, 6, 7, 8, 9, 10, 11)),
    (("PLC", "SPS"), (12, 13, 14)),
    (("Safety", "Sicherheit"), (15,)),
    (("Terminals and cables", "Klemmen und Kabel"), (16,)),
    (("Panel design", "Schrankbau"), (17, 18, 19)),
    (("Parts and finishing", "Bauteile und Abschluss"), (20, 21)),
)


# the CAD tools series (lessons 22 to 30) registers itself in the tables above
from relaycad_skin import lektionen_cad  # noqa: E402,F401
# series 3, the new features series (lessons 31 onward)
from relaycad_skin import lektionen_neu  # noqa: E402,F401
