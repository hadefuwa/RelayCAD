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
from relaycad.model.core import BlockReferenz, Kabel, Klemme, Koordinatenfeld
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
@lektion(3, ("project template", "Projektvorlage"), ("project template for controls",
                                                       "Projektvorlage für Steuerungen"))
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
          text=_x("Press the + button under the sheet list (or Project > New sheet) and name the sheet "
                  "\"24 V supply\". Lesson 4 draws on it, and every later lesson adds one more sheet to this project.",
                  "Klicke den Knopf + unter der Blattliste (oder Projekt > Neues Blatt) und nenne das "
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
@lektion(4, ("24 V DC supply", "24-V-DC-Versorgung"), ("24 V DC supply", "24-V-DC-Versorgung"))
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
    w.drahtschritt(("Join the neutral", "Neutralleiter verbinden"),
                   ("The power supply's N input is 6 mm to the right of the breaker's second pole, so no "
                    "wire drew itself. Click the Wire tool, then pin 4 of Q1, then pin N of G1.",
                    "Der N-Anschluss des Netzteils liegt 6 mm rechts vom zweiten Pol des Schalters, deshalb "
                    "entstand keine Leitung. Klicke das Leitungs-Werkzeug, dann Anschluss 4 von Q1, dann "
                    "Anschluss N von G1."),
                   1, (q10.x, g1.y - 5, g1.x + 10, q10.y), "leitung")
    w.auswahl()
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
@lektion(5, ("start/stop circuit", "Start/Stopp-Stromkreis"), ("start/stop latching circuit",
                                                                "Start/Stopp mit Selbsthaltung"))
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
@lektion(6, ("second motor", "Zweiter Motor"), ("second motor: copy, paste, renumber",
                                                 "Zweiter Motor: kopieren, einfügen, nummerieren"))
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
                      "the sheets and at the status line. Project > Number devices automatically does the "
                      "same for a whole project."
                      % (", ".join(sorted({wert(b, "IND") for b in _bloecke(t) if wert(b, "IND")})) or "-"),
                      "Die Kopie hat neue Gerätenamen, damit kein Name im Projekt doppelt vorkommt: %s. "
                      "RelayCAD nimmt je Buchstabe die nächste freie Nummer. Sieh in die Geräteliste unter "
                      "den Blättern und in die Statuszeile. Projekt > Geräte automatisch nummerieren "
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
@lektion(7, ("forward / reverse", "Rechts-/Linkslauf"), ("forward / reverse starter",
                                                          "Wendestarter Rechts-/Linkslauf"))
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
            "contacts without a coil. A reverse starter is a good test: it should find nothing on this "
            "sheet. If it lists something, double-click the entry to jump to the device.",
            "Wähle {menu.projekt} > {menu.projekt.pruefen}. Sie sucht offene Anschlüsse, doppelte Namen "
            "und Kontakte ohne Spule. Ein Wendestarter ist ein guter Test: Auf diesem Blatt sollte sie "
            "nichts finden. Listet sie etwas auf, springt ein Doppelklick auf den Eintrag zum Gerät."),
           ziel=lambda: t._rect_menue(1))
    w.ende(("Forward and reverse", "Rechts- und Linkslauf"),
           ("Next: the star-delta starter for bigger motors.",
            "Als Nächstes: der Stern-Dreieck-Anlauf für größere Motoren."), 8)


# ================================================================== 8
@lektion(8, ("star-delta starter", "Stern-Dreieck-Anlauf"), ("star-delta starter",
                                                              "Stern-Dreieck-Anlauf"))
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
            "coil its contacts, so nothing on this sheet should be listed. If something is, double-click "
            "the entry to jump to it.",
            "Wähle {menu.projekt} > {menu.projekt.pruefen}. Jeder Kontakt hat jetzt seine Spule und jede "
            "Spule ihre Kontakte, zu diesem Blatt sollte also nichts gelistet sein. Falls doch, springt "
            "ein Doppelklick auf den Eintrag dorthin."),
           ziel=lambda: t._rect_menue(1))
    w.ende(("A complete star-delta starter", "Ein vollständiger Stern-Dreieck-Anlauf"),
           ("Supply, power circuit and control circuit on one sheet. Next: a soft starter, which "
            "replaces all that switching with electronics.",
            "Einspeisung, Haupt- und Steuerstromkreis auf einem Blatt. Als Nächstes: ein Sanftstarter, "
            "der das ganze Schalten durch Elektronik ersetzt."), 9)


# ================================================================== 9
@lektion(9, ("soft starter and cables", "Sanftstarter und Kabel"),
         ("soft starter and the cable tool", "Sanftstarter und das Kabel-Werkzeug"))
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
    w.ende(("Cables done", "Kabel fertig"),
           ("The cable plan lists every cable with its tag, manufacturer, type and the wires it carries. "
            "Next: a variable frequency drive, and two sheets in one window.",
            "Der Kabelplan listet jedes Kabel mit Kennung, Hersteller, Typ und den Leitungen, die es "
            "trägt. Als Nächstes: ein Frequenzumrichter, und zwei Blätter in einem Fenster."), 10)


# ================================================================== 10
@lektion(10, ("VFD control", "Frequenzumrichter-Steuerung"),
         ("variable frequency drive and sheets side by side", "Frequenzumrichter und Blätter nebeneinander"))
def l10(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 10: VFD control", "Lektion 10: Frequenzumrichter-Steuerung"),
            ("You place a variable frequency drive, power part and control terminals, and then use "
             "then compare it with the soft starter by showing both sheets side by side. About ten minutes.",
             "Du setzt einen Frequenzumrichter, Leistungsteil und Steuerklemmen, und findest mit "
             "und vergleichst ihn dann mit dem Sanftstarter, indem du beide Blätter nebeneinander zeigst. Etwa zehn Minuten."))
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
    w.add(titel=_x("Make room: hide the side bar", "Platz schaffen: die Seitenleiste ausblenden"),
          text=_x("Press F4 to hide the side bar. The tiles take the freed space. A small button at the "
                  "bottom left of the status bar brings the bar back.",
                  "Drücke F4, um die Seitenleiste auszublenden. Die Kacheln nehmen den frei gewordenen Platz "
                  "ein. Ein kleiner Knopf links unten in der Statusleiste holt die Leiste zurück."),
          fertig=lambda: not leiste_sichtbar(),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Bring the side bar back", "Die Seitenleiste zurückholen"),
          text=_x("Press F4 again. The sheet list is where you open further sheets.",
                  "Drücke noch einmal F4. In der Blattliste öffnest du weitere Blätter."),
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
@lektion(11, ("motor protection and sheets", "Motorschutz und Blätter"),
         ("motor feeder, copy with base point, duplicate, rename and delete sheets",
          "Motorabgang, Kopieren mit Basispunkt, Blätter duplizieren, umbenennen und löschen"))
def l10(w):
    t = w.t
    w.intro(("Lesson 11: motor protection and sheets", "Lektion 11: Motorschutz und Blätter"),
            ("The hydraulic pump gets a motor feeder and a thermistor relay. Electrically that is quick: "
             "the lesson is about handling drawings. You copy a feeder with a base point, then duplicate, "
             "rename and delete a sheet. About ten minutes.",
             "Die Hydraulikpumpe bekommt einen Motorabgang und ein Thermistor-Relais. Elektrisch ist das "
             "schnell erledigt: In der Lektion geht es um den Umgang mit Zeichnungen. Du kopierst einen "
             "Abgang mit Basispunkt und duplizierst, benennst und löschst dann ein Blatt. Etwa zehn "
             "Minuten."))
    w.projekt()
    w.blatt("Motor protection", "Motorschutz")
    w.blockleiste()
    z = {"c0": None, "n0": 0, "orig": None, "kopie": None, "name0": ""}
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
          text=_x("Click the sheet \"Forward/reverse\" in the sheet list. Drag a window from left to right "
                  "around the breaker, the contactor K4 and the motor, and press Ctrl+Shift+C (copy with "
                  "base point). Then click the point that will hang on the mouse when you paste: take the "
                  "breaker's top pin. Plain Ctrl+C copies too, but without that choice.",
                  "Klicke in der Blattliste auf das Blatt \"Rechts/Links\". Ziehe ein Fenster von links "
                  "nach rechts um Schalter, Schütz K4 und Motor und drücke Strg+Umschalt+C (Kopieren mit "
                  "Basispunkt). Klicke dann den Punkt, an dem die Kopie beim Einfügen an der Maus hängt: "
                  "nimm den oberen Anschluss des Schalters. Strg+C kopiert auch, aber ohne diese Wahl."),
          ziel=lambda: t._rect_baum(),
          nur_wenn=hat_wendestarter,
          vorher=lambda: z.update(c0=getattr(a, "_clipboard", None)),
          fertig=lambda: (getattr(a, "_clipboard", None) is not z["c0"]
                          and len(getattr(a, "_clipboard", None) or []) >= 3),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.blatt("Motor protection", "Motorschutz")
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

    # ---- the feature: duplicate, rename and delete a sheet
    def blaetter():
        p = projekt(t)
        return [b for b in p.blaetter if not getattr(b, "bericht", False)] if p is not None else []

    def aktives_blatt():
        p = projekt(t)
        if p is None or not (0 <= p.aktiv < len(p.blaetter)):
            return None
        return p.blaetter[p.aktiv]

    def im_projekt(b):
        return b is not None and any(x is b for x in blaetter())

    def kopie_da():
        b = aktives_blatt()
        if b is None or z["orig"] is None or b is z["orig"] or len(blaetter()) != z["n0"] + 1:
            return False
        z["kopie"] = b
        return True

    w.info(("Sheets are the unit of a project", "Blätter sind die Einheit eines Projekts"),
           ("A project is a set of sheets. {menu.projekt} has the commands to duplicate, rename and delete "
            "them. You practise on a copy of this sheet, which you delete again at the end.",
            "Ein Projekt ist eine Menge von Blättern. {menu.projekt} hat die Befehle, sie zu duplizieren, "
            "umzubenennen und zu löschen. Du übst an einer Kopie dieses Blatts, die du am Ende wieder "
            "löschst."),
           ziel=lambda: t._rect_menue("menu.projekt"))
    w.add(titel=_x("Duplicate the sheet", "Das Blatt duplizieren"),
          text=_x("Open this lesson's sheet, then choose {menu.projekt} > {menu.projekt.blatt_duplizieren}. "
                  "A dialog suggests a name for the copy. Press OK: the copy appears in the sheet list "
                  "right after the original, and it opens at once.",
                  "Öffne das Blatt dieser Lektion und wähle {menu.projekt} > "
                  "{menu.projekt.blatt_duplizieren}. Ein Dialog schlägt einen Namen für die Kopie vor. "
                  "Bestätige mit OK: Die Kopie erscheint in der Blattliste direkt hinter dem Original und "
                  "wird gleich geöffnet."),
          dialog_text=_x("Keep the suggested name or type another, then press OK.",
                         "Behalte den vorgeschlagenen Namen oder tippe einen anderen und bestätige mit OK."),
          ziel=lambda: t._rect_menue("menu.projekt"),
          vorher=lambda: z.update(orig=aktives_blatt(), n0=len(blaetter()), kopie=None),
          fertig=kopie_da,
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Rename the copy", "Die Kopie umbenennen"),
          text=_x("Choose {menu.projekt} > {menu.projekt.blatt_umbenennen_f2} (or press F2). The dialog "
                  "holds the sheet name and its further properties. Give the copy a new name, for example "
                  "\"Spare pump\", and press OK. The sheet list shows the new name.",
                  "Wähle {menu.projekt} > {menu.projekt.blatt_umbenennen_f2} (oder drücke F2). Der Dialog "
                  "enthält den Blattnamen und weitere Eigenschaften. Gib der Kopie einen neuen Namen, "
                  "zum Beispiel \"Reservepumpe\", und bestätige mit OK. Die Blattliste zeigt den neuen "
                  "Namen."),
          dialog_text=_x("Change the sheet name, then press OK.", "Ändere den Blattnamen und bestätige mit OK."),
          nur_wenn=lambda: z["kopie"] is not None and im_projekt(z["kopie"]),
          ziel=lambda: t._rect_menue("menu.projekt"),
          vorher=lambda: z.update(name0=z["kopie"].name if z["kopie"] is not None else ""),
          fertig=lambda: z["kopie"] is not None and z["kopie"].name != z["name0"],
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    def delete_hinweis():
        k = z["kopie"]
        if k is None or not im_projekt(k):
            return ""
        if aktives_blatt() is not k:
            return _x("The copy is not the open sheet. Click it in the sheet list first: the command acts "
                      "on the sheet that is selected there.",
                      "Die Kopie ist nicht das geöffnete Blatt. Klicke sie zuerst in der Blattliste an: Der "
                      "Befehl wirkt auf das Blatt, das dort ausgewählt ist.")
        return ""

    w.add(titel=_x("Delete the copy", "Die Kopie löschen"),
          text=_x("The copy has the same device names as the original, so it is only for practice. With the "
                  "copy open, choose {menu.projekt} > {menu.projekt.blatt_loeschen}. RelayCAD asks first and "
                  "names the sheet: read the name, it must be the copy. Confirm with Yes.",
                  "Die Kopie hat dieselben Gerätenamen wie das Original, sie ist also nur zum Üben. "
                  "Wähle bei geöffneter Kopie {menu.projekt} > {menu.projekt.blatt_loeschen}. RelayCAD "
                  "fragt vorher nach und nennt das Blatt: Lies den Namen, es muss die Kopie sein. "
                  "Bestätige mit Ja."),
          nur_wenn=lambda: z["kopie"] is not None and im_projekt(z["kopie"]),
          ziel=lambda: t._rect_menue("menu.projekt"),
          hinweis=delete_hinweis,
          fertig=lambda: z["kopie"] is not None and not im_projekt(z["kopie"]),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("Back on your sheet", "Zurück auf deinem Blatt"),
           ("After a delete another sheet opens. Click the sheet of this lesson in the sheet list to carry on "
            "with it.",
            "Nach dem Löschen öffnet sich ein anderes Blatt. Klicke in der Blattliste das Blatt dieser "
            "Lektion an, um damit weiterzumachen."),
           ziel=lambda: t._rect_baum())
    w.ende(("Motor protection done", "Motorschutz fertig"),
           ("Next: the PLC, and the view settings that change how the drawing looks on your screen.",
            "Als Nächstes: die SPS, und die Ansichtseinstellungen, die ändern, wie die Zeichnung auf "
            "deinem Bildschirm aussieht."), 12)


# ================================================================== 12
@lektion(12, ("PLC layout and view", "SPS-Aufbau und Ansicht"),
         ("PLC layout; line weights, colour scheme, reset view and zoom extents",
          "SPS-Aufbau; Linienstärken, Farbschema, Ansicht zurücksetzen und Zoom Grenzen"))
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
    ch = [G(SPS, "PLC channel DI", "S11", spalte=0, x=60.0, y=80.0, felder={"SPS": "I0.0"}),
          G(SPS, "PLC channel DO", "K11", spalte=1, x=130.0, y=80.0, felder={"SPS": "Q0.0"})]
    w.geraete(ch, (60.0, 130.0), 80.0, draehte=False)
    w.info(("A PLC is a CPU plus modules", "Eine SPS ist eine CPU plus Module"),
           ("The CPU takes 24 V from the supply of lesson 4, and the modules carry the channels: inputs "
            "I0.0 and up, outputs Q0.0 and up. The two channel symbols below carry their address in the "
            "SPS field. That is all the electrics you need here.",
            "Die CPU nimmt 24 V von der Versorgung aus Lektion 4, und die Module tragen die Kanäle: "
            "Eingänge ab I0.0, Ausgänge ab Q0.0. Die beiden Kanalsymbole unten tragen ihre Adresse im "
            "Feld SPS. Mehr Elektrik brauchst du hier nicht."),
           ziel=lambda: t._rect_mm(*mods[0].rahmen(), pad=6))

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
           ("Next: digital inputs and outputs, and the drawing shapes of the Insert menu.",
            "Als Nächstes: digitale Ein- und Ausgänge, und die Zeichenformen des Menüs Einfügen."), 13)


# ================================================================== 13
@lektion(13, ("digital I/O and shapes", "Digitale E/A und Formen"),
         ("digital I/O; line, polyline, ellipse, arc, undo and redo",
          "Digitale E/A; Linie, Polylinie, Ellipse, Bogen, Rückgängig und Wiederholen"))
def l12(w):
    t = w.t
    from relaycad.model.core import Bogen, Ellipse, Linie, Polylinie
    w.intro(("Lesson 13: digital I/O and drawing shapes", "Lektion 13: Digitale E/A und Zeichenformen"),
            ("You place the buttons and sensors of the input side and the fuses, coils and diode of the "
             "output side, then mark up the sheet with the shapes of the Insert menu (line, polyline, "
             "ellipse, arc) and take them back with undo and redo. About fifteen minutes.",
             "Du setzt Taster und Sensoren der Eingangsseite und Sicherungen, Spulen und Diode der "
             "Ausgangsseite und beschriftest das Blatt dann mit den Formen des Menüs Einfügen (Linie, "
             "Polylinie, Ellipse, Bogen). Mit Rückgängig und Wiederholen nimmst du sie zurück und holst "
             "sie wieder. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Digital I/O", "Digitale E/A")
    w.blockleiste()
    dev = [G(KONT, "NO push-button switch", "S12", spalte=0, x=40.0, y=150.0),
           G(SENS, "Limit switch NO", "S13", spalte=1, x=80.0, y=150.0),
           G(SENS, "Proximity sensor PNP", "B1", spalte=2, x=125.0, y=150.0),
           G(SENS, "Photoelectric sensor PNP", "B2", spalte=3, x=170.0, y=150.0),
           G(SENS, "Selector switch 3-position", "S14", spalte=4, x=215.0, y=150.0)]
    w.geraete(dev, (40.0, 80.0, 125.0, 170.0, 215.0), 150.0, draehte=False)
    a = [G(SCHUTZ, "Fuse 1-pole", "F7", "2 A"), G(SPULE, "Coil", "K12"), G(HALBL, "Diode", "V1")]
    b = [G(SCHUTZ, "Fuse 1-pole", "F8", "2 A", spalte=1), G(SPULE, "Soelnoid valve coil", "Y1", "24 V")]
    c = [G(SCHUTZ, "Fuse 1-pole", "F9", "1 A", spalte=2), G(SPULE, "Indicator Lamp", "H3", "24 V")]
    w.geraete(a + b + c, (260.0, 310.0, 360.0), 160.0)
    w.info(("Inputs left, outputs right", "Eingänge links, Ausgänge rechts"),
           ("Sensors and buttons bring a signal in; each output sends power out through a fuse. The diode "
            "across coil K12 absorbs the voltage spike when the coil switches off. That is the electrics "
            "of this lesson; the rest is drawing.",
            "Sensoren und Taster bringen ein Signal herein; jeder Ausgang schickt Leistung über eine "
            "Sicherung hinaus. Die Diode über der Spule K12 nimmt die Spannungsspitze beim Abschalten auf. "
            "Das ist die Elektrik dieser Lektion; der Rest ist Zeichnen."),
           ziel=lambda: t._rect_mm(*a[2].rahmen(), pad=8))

    # ---- the features: the shapes of the Insert menu, then undo and redo
    def anzahl_form(klasse):
        return sum(1 for e in t._liste() if type(e) is klasse)

    def formen():
        return sum(anzahl_form(k) for k in (Linie, Polylinie, Ellipse, Bogen))

    z = {}

    def form(titel, text, klasse, ziel=None):
        w.add(titel=_x(*titel), text=_x(*text),
              ziel=ziel or (lambda: t._rect_menue("menu.einfuegen")),
              vorher=lambda: z.update(**{klasse.__name__: anzahl_form(klasse)}),
              fertig=lambda: anzahl_form(klasse) > z.get(klasse.__name__, 0),
              knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])

    form(("Draw a line", "Eine Linie zeichnen"),
         ("Choose {menu.einfuegen} > {menu.einfuegen.linie}, click a start point and then an end point: a "
          "plain line, not a wire. Draw a divider between the input side on the left and the output "
          "side on the right.",
          "Wähle {menu.einfuegen} > {menu.einfuegen.linie}, klicke einen Anfangs- und dann einen "
          "Endpunkt: eine einfache Linie, keine Leitung. Zeichne eine Trennlinie zwischen die "
          "Eingangsseite links und die Ausgangsseite rechts."),
         Linie, ziel=lambda: t._rect_mm(238, 40 + w.dy, 252, 200 + w.dy, pad=4))
    form(("Draw a polyline", "Eine Polylinie zeichnen"),
         ("Choose {menu.einfuegen} > {menu.einfuegen.polylinie} and click the corners of an outline around "
          "the three output columns. Finish with a right-click (or Enter). All segments are one object "
          "that you can select in one click.",
          "Wähle {menu.einfuegen} > {menu.einfuegen.polylinie} und klicke die Ecken eines Umrisses um die "
          "drei Ausgangsspalten. Beende mit einem Rechtsklick (oder Enter). Alle Teilstücke sind ein "
          "Objekt, das du mit einem Klick wählst."),
         Polylinie, ziel=lambda: t._rect_mm(255, 40 + w.dy, 420, 200 + w.dy, pad=4))
    form(("Draw an ellipse", "Eine Ellipse zeichnen"),
         ("Choose {menu.einfuegen} > {menu.einfuegen.ellipse}. Click the centre, then the end of the first "
          "axis, then a point for the length of the second semi-axis. Put it around the diode V1.",
          "Wähle {menu.einfuegen} > {menu.einfuegen.ellipse}. Klicke den Mittelpunkt, dann das Ende der "
          "ersten Achse und dann einen Punkt für die Länge der zweiten Halbachse. Lege sie um die Diode "
          "V1."),
         Ellipse, ziel=lambda: t._rect_mm(*a[2].rahmen(), pad=10))
    form(("Draw an arc", "Einen Bogen zeichnen"),
         ("Choose {menu.einfuegen} > {menu.einfuegen.bogen} and click three points. The status line at the "
          "bottom tells you what each click means. Draw it anywhere free, for example as a curved "
          "arrow above the sensors.",
          "Wähle {menu.einfuegen} > {menu.einfuegen.bogen} und klicke drei Punkte. Die Statuszeile unten "
          "sagt dir, was jeder Klick bedeutet. Zeichne ihn an eine freie Stelle, zum Beispiel als "
          "gebogenen Pfeil über den Sensoren."),
         Bogen)
    w.add(titel=_x("Take the last shape back", "Die letzte Form zurücknehmen"),
          text=_x("Choose {menu.bearbeiten} > {menu.bearbeiten.undo}, or press Ctrl+Z. The arc disappears. "
                  "Every drawing step has its own undo step.",
                  "Wähle {menu.bearbeiten} > {menu.bearbeiten.undo} oder drücke Strg+Z. Der Bogen "
                  "verschwindet. Jeder Zeichenschritt hat seinen eigenen Rückgängig-Schritt."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          vorher=lambda: z.update(n_undo=formen()),
          fertig=lambda: formen() < z.get("n_undo", 0),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("And bring it back", "Und wieder zurückholen"),
          text=_x("Choose {menu.bearbeiten} > {menu.bearbeiten.redo}, or press Ctrl+Y. The arc is back.",
                  "Wähle {menu.bearbeiten} > {menu.bearbeiten.redo} oder drücke Strg+Y. Der Bogen ist "
                  "wieder da."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          nur_wenn=lambda: z.get("n_undo") is not None and formen() < z["n_undo"],
          vorher=lambda: z.update(n_redo=formen()),
          fertig=lambda: formen() > z.get("n_redo", 0),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.ende(("Outputs drawn", "Ausgänge gezeichnet"),
           ("Next: analog signals, 4-20 mA and 0-10 V.",
            "Als Nächstes: analoge Signale, 4-20 mA und 0-10 V."), 14)


# ================================================================== 13
@lektion(14, ("analog I/O and the view", "Analoge E/A und die Ansicht"),
         ("analog I/O and moving around the drawing", "Analoge E/A und sich in der Zeichnung bewegen"))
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
         ("E-stop and the Edit basics: select all, delete, undo, redo",
          "Not-Aus und die Bearbeiten-Grundlagen: alles markieren, löschen, rückgängig, wiederholen"))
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
    k20 = G(REL, "Safety relay 2-channel", "K13", spalte=1, x=110.0, y=100.0)
    ct = G(REL, "Safety relay contact NO", "K13", spalte=2, x=170.0, y=100.0)
    k1 = G(SPULE, "Coil", "K14", spalte=3, x=210.0, y=100.0)
    w.geraete([s0, k20, ct, k1], (40.0, 110.0, 170.0, 210.0), 150.0, draehte=False)
    w.info(("What these four do", "Was diese vier tun"),
           ("The two channels of the E-stop S15 feed the safety relay K13, whose release contact "
            "enables the coil K14. This is a drawing exercise, not a safety design.",
            "Die zwei Kanäle des Not-Aus S15 speisen das Sicherheitsrelais K13, dessen Freigabekontakt "
            "die Spule K14 freigibt. Das ist eine Zeichenübung, kein Sicherheitsentwurf."),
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
         ("terminal strips, numbering and lists", "Klemmenleisten, Nummerierung und Listen"))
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
          ziel=lambda: t._rect_mm(30, 50 + w.dy, 100, 100 + w.dy, pad=6),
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
          ziel=lambda: t._rect_mm(30, 50 + w.dy, 100, 100 + w.dy, pad=6),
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
    w.ende(("Build from lists", "Nach Listen bauen"),
           ("The terminal diagram shows every strip, the connection list says what goes where, and the "
            "label list gives the electrician every label to print. Next: the panel layout.",
            "Der Klemmenplan zeigt jede Leiste, die Verbindungsliste sagt, was wohin geht, und die "
            "Etikettenliste liefert dem Elektriker alle Beschriftungen zum Drucken. Als Nächstes: der "
            "Schrankaufbau."), 17)


# ================================================================== 16
@lektion(17, ("panel layout", "Schrankaufbau"),
         ("panel layout: sheet size, unit and dimensions", "Schrankaufbau: Blattgröße, Einheit und Bemaßung"))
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
           fp("Panel interface relay", "-K12", 260.0),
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
    w.geraete(dev, (250.0,), 100.0, draehte=False)
    w.info(("Real sizes, same names", "Echte Größen, dieselben Namen"),
           ("Footprints are drawn in real millimetres (a 3-pole breaker is 52.5 mm wide), and each one "
            "carries the device name of the circuit sheets, such as -Q2, so panel and diagrams stay one "
            "project. The rail is 500 mm long, longer than an A4 sheet: the sheet has to grow.",
            "Grundrisse sind in echten Millimetern gezeichnet (ein 3-poliger Schutzschalter ist 52,5 mm "
            "breit), und jeder trägt den Gerätenamen der Stromlaufpläne, etwa -Q2, so bleiben Aufbau "
            "und Pläne ein Projekt. Die Schiene ist 500 mm lang, länger als ein A4-Blatt: Das Blatt "
            "muss wachsen."),
           ziel=lambda: t._rect_mm(40, 40 + w.dy, 480, 160 + w.dy, pad=6))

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
          knoepfe=skip)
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
          ziel=lambda: t._rect_mm(40, 40 + w.dy, 480, 160 + w.dy, pad=6),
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
@lektion(18, ("3D cabinet", "3D-Schaltschrank"), ("the control cabinet in 3D", "Der Schaltschrank in 3D"))
def l17(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 18: the control cabinet in 3D", "Lektion 18: der Schaltschrank in 3D"),
            ("Lesson 17 laid the devices out on a plate. Now you build the cabinet around that plate in "
             "3D and check three things: the plate fits, the plate is big enough for your rails, and "
             "there is depth for the deepest device. About fifteen minutes.",
             "Lektion 17 hat die Geräte auf einer Platte angeordnet. Jetzt baust du den Schrank um diese "
             "Platte in 3D und prüfst drei Dinge: Die Platte passt, sie ist für deine Schienen groß "
             "genug, und die Tiefe reicht für das tiefste Gerät. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Cabinet 3D", "Schrank 3D")
    w.reiter("3d", ("Click the {tb.ws.3d} tab. Its toolbar and the {menu.3d} menu hold the solid tools "
                    "and the cabinet.",
                    "Klicke den Reiter {tb.ws.3d}. Seine Werkzeugleiste und das Menü {menu.3d} enthalten "
                    "die Körperwerkzeuge und den Schaltschrank."))

    def schraenke():
        from relaycad.model.core import Gruppe3D
        return [e for e in t._liste() if isinstance(e, Gruppe3D)]

    w.add(titel=_x("Size the cabinet from the layout", "Den Schrank aus dem Aufbau bemessen"),
          text=_x("Look back at lesson 17: the rail is 500 mm, the drive 190 mm tall, and you want 40 mm of "
                  "duct above and below plus 20 percent spare. So the mounting plate needs about 600 mm "
                  "of width and 300 mm of height or more. The standard 800 x 1800 x 300 cabinet has a "
                  "plate of 699 x 1696 mm: plenty. A 600 x 1800 cabinet (plate 499) would be too narrow.",
                  "Sieh zurück auf Lektion 17: Die Schiene ist 500 mm, der Umrichter 190 mm hoch, dazu "
                  "40 mm Kanal oben und unten und 20 Prozent Reserve. Die Montageplatte braucht also etwa "
                  "600 mm Breite und mindestens 300 mm Höhe. Der Standardschrank 800 x 1800 x 300 hat eine "
                  "Platte von 699 x 1696 mm: reichlich. Ein Schrank 600 x 1800 (Platte 499) wäre zu "
                  "schmal."),
          knoepfe=w.weiter())
    w.add(titel=_x("Build the cabinet", "Den Schrank bauen"),
          text=_x("Choose {menu.3d} > {menu.3d.schrank}. In the list pick 800 x 1800 x 300, keep the "
                  "mounting plate ticked, tick the door and press OK. Then click in the drawing to place it.",
                  "Wähle {menu.3d} > {menu.3d.schrank}. Wähle in der Liste 800 x 1800 x 300, lass die "
                  "Montageplatte angehakt, hake die Tür an und bestätige mit OK. Klicke dann in die "
                  "Zeichnung, um ihn zu setzen."),
          dialog_text=_x("Pick the size, tick the door, press OK.", "Größe wählen, Tür anhaken, OK."),
          ziel=lambda: t._rect_menue("menu.3d"),
          nur_wenn=lambda: not schraenke(),
          fertig=lambda: bool(schraenke()),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Look at it in 3D", "In 3D ansehen"),
          text=_x("Choose {menu.3d} > {menu.3d.oeffnen} to switch the 3D view on. Turn the view and look "
                  "at the cabinet from the front, the side and above.",
                  "Wähle {menu.3d} > {menu.3d.oeffnen}, um die 3D-Ansicht einzuschalten. Drehe die Ansicht "
                  "und betrachte den Schrank von vorn, von der Seite und von oben."),
          ziel=lambda: t._rect_menue("menu.3d"),
          nur_wenn=lambda: not a.ansicht3d_aktiv(),
          fertig=lambda: a.ansicht3d_aktiv(),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("What the 3D model tells you", "Was das 3D-Modell dir sagt"),
           ("The mounting plate sits 15 mm in front of the rear wall, so a device that is 120 mm deep "
            "leaves about 160 mm in a 300 mm cabinet before it touches the door. Check the deepest "
            "device: a drive or a PLC with its connectors can be 150 mm or more. If the door would "
            "touch, choose a deeper cabinet or a plinth. Also keep air space: heat from drives and "
            "power supplies has to leave the cabinet.",
            "Die Montageplatte sitzt 15 mm vor der Rückwand, ein 120 mm tiefes Gerät lässt in einem "
            "300-mm-Schrank also noch etwa 160 mm bis zur Tür. Prüfe das tiefste Gerät: Ein Umrichter "
            "oder eine SPS mit Steckern kann 150 mm und mehr messen. Würde die Tür anstoßen, nimm einen "
            "tieferen Schrank oder einen Sockel. Halte auch Luftraum frei: Die Wärme von Umrichtern und "
            "Netzteilen muss den Schrank verlassen."),
           ziel=lambda: t._rect_menue("menu.3d"))
    w.info(("Plinth, door and side panels", "Sockel, Tür und Seitenwände"),
           ("The same dialog adds a plinth of 100 to 200 mm, the door handle on either side, and side "
            "panels. A plinth lifts the cabinet off the floor, which matters in damp rooms and for "
            "cable entry from below. Pick them to match the real cabinet you will order.",
            "Derselbe Dialog ergänzt einen Sockel von 100 bis 200 mm, den Türgriff auf beliebiger "
            "Seite und Seitenwände. Ein Sockel hebt den Schrank vom Boden, wichtig in feuchten Räumen "
            "und für Kabeleinführung von unten. Wähle sie passend zum Schrank, den du bestellst."))
    w.ende(("The cabinet fits", "Der Schrank passt"),
           ("Next: cable ducts, and a printed layout sheet at a proper scale.",
            "Als Nächstes: Kabelkanäle und ein gedrucktes Layoutblatt im richtigen Maßstab."), 19)


# ================================================================== 18
@lektion(19, ("ducts and layout sheet", "Kanäle und Layoutblatt"),
         ("cable ducts and a scaled layout sheet", "Kabelkanäle und maßstäbliches Layoutblatt"))
def l18(w):
    t = w.t
    w.intro(("Lesson 19: ducts and a layout sheet", "Lektion 19: Kanäle und Layoutblatt"),
            ("Wires need ducts, and the workshop needs a drawing at a known scale. You draw cable ducts "
             "round the plate, join them, and put the plate on a layout sheet at 1:5. About fifteen "
             "minutes.",
             "Leitungen brauchen Kanäle, und die Werkstatt braucht eine Zeichnung in bekanntem Maßstab. "
             "Du zeichnest Kabelkanäle um die Platte, verbindest sie und setzt die Platte in einem "
             "Layoutblatt im Maßstab 1:5 aufs Papier. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Plate and ducts", "Platte und Kanäle")
    w.add(titel=_x("Copy the plate layout", "Den Plattenaufbau kopieren"),
          text=_x("Open the sheet \"Panel layout\" from lesson 17, select the DIN rail and all footprints, "
                  "press Ctrl+C, open this sheet and press Ctrl+V. This is the plate you will put ducts "
                  "round.",
                  "Öffne das Blatt \"Schrankaufbau\" aus Lektion 17, wähle Hutschiene und alle Grundrisse, "
                  "drücke Strg+C, öffne dieses Blatt und drücke Strg+V. Das ist die Platte, um die du "
                  "Kanäle legst."),
          ziel=lambda: t._rect_baum(),
          knoepfe=[(_x("Done", "Fertig"), "weiter"), (_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Draw the ducts", "Die Kanäle zeichnen"),
          text=_x("Choose {menu.einfuegen} > {menu.einfuegen.kanal}. Set a width of 40 mm and a height of "
                  "60 mm, then click along the top of the plate, 40 mm above the rail, and again along "
                  "the bottom. Ducts are on layer CD.",
                  "Wähle {menu.einfuegen} > {menu.einfuegen.kanal}. Stelle 40 mm Breite und 60 mm Höhe ein "
                  "und klicke dann oben an der Platte entlang, 40 mm über der Schiene, und noch einmal "
                  "unten. Kanäle liegen auf Layer CD."),
          dialog_text=_x("Width 40, height 60, then press OK.", "Breite 40, Höhe 60, dann OK."),
          ziel=lambda: t._rect_menue("menu.einfuegen") or t._rect_tab("bau"),
          knoepfe=[(_x("Done", "Fertig"), "weiter"), (_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Join the ducts", "Die Kanäle verbinden"),
          text=_x("Choose {menu.einfuegen} > {menu.einfuegen.kanalverb} and pick two ducts that meet. "
                  "RelayCAD cuts the corner so the two pieces join properly. Ducts at both sides plus one "
                  "across make a frame the wires can follow.",
                  "Wähle {menu.einfuegen} > {menu.einfuegen.kanalverb} und wähle zwei Kanäle, die "
                  "aneinanderstoßen. RelayCAD schneidet die Ecke passend, damit beide Stücke sauber "
                  "verbunden sind. Kanäle an beiden Seiten und einer quer ergeben einen Rahmen, dem die "
                  "Leitungen folgen."),
          ziel=lambda: t._rect_menue("menu.einfuegen"),
          knoepfe=[(_x("Done", "Fertig"), "weiter"), (_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Open a layout", "Ein Layout öffnen"),
          text=_x("Choose {menu.ansicht} > {menu.ansicht.layout}. A layout is a printed sheet. It is empty "
                  "until you put a viewport on it: a window onto the model at a chosen scale.",
                  "Wähle {menu.ansicht} > {menu.ansicht.layout}. Ein Layout ist ein Druckblatt. Es ist "
                  "leer, bis du ein Ansichtsfenster daraufsetzt: ein Fenster auf das Modell in einem "
                  "gewählten Maßstab."),
          ziel=lambda: t._rect_menue("menu.ansicht"),
          knoepfe=[(_x("Done", "Fertig"), "weiter"), (_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.add(titel=_x("Place the viewport at 1:5", "Das Ansichtsfenster in 1:5 setzen"),
          text=_x("Choose {menu.einfuegen} > {menu.einfuegen.viewport} and drag a rectangle on the sheet. "
                  "Then set the viewport scale to 1:5, so 100 mm on the plate is 20 mm on paper. The "
                  "workshop can now measure the drawing.",
                  "Wähle {menu.einfuegen} > {menu.einfuegen.viewport} und ziehe ein Rechteck auf dem "
                  "Blatt. Stelle dann den Maßstab des Ansichtsfensters auf 1:5, sodass 100 mm auf der "
                  "Platte 20 mm auf dem Papier sind. Die Werkstatt kann die Zeichnung jetzt ausmessen."),
          ziel=lambda: t._rect_menue("menu.einfuegen"),
          knoepfe=[(_x("Done", "Fertig"), "weiter"), (_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.info(("A drawing the workshop can build from", "Eine Zeichnung, nach der die Werkstatt baut"),
           ("A good panel drawing has the plate at a known scale, every device with its name, the ducts "
            "and the rail dimensioned. Print it with {menu.projekt} > {menu.projekt.drucken}. Next: the "
            "parts list that goes with it.",
            "Eine gute Schrankzeichnung zeigt die Platte in bekanntem Maßstab, jedes Gerät mit Namen, "
            "die Kanäle und die bemaßte Schiene. Drucke sie mit {menu.projekt} > {menu.projekt.drucken}. "
            "Als Nächstes: die Stückliste dazu."),
           ziel=lambda: t._rect_menue(1))
    w.ende(("Layout sheet done", "Layoutblatt fertig"),
           ("Next: specify the parts and create the bill of materials.",
            "Als Nächstes: Bauteile festlegen und die Stückliste erzeugen."), 20)


# ================================================================== 19
@lektion(20, ("parts and bill of materials", "Bauteile und Stückliste"),
         ("specify parts and create the bill of materials", "Bauteile festlegen und Stückliste erzeugen"))
def l19(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 20: parts and bill of materials", "Lektion 20: Bauteile und Stückliste"),
            ("A drawing says what is needed; the bill of materials says what to buy. You give two identical "
             "motors the same type, record the manufacturer and order number once in the parts catalogue, "
             "and let RelayCAD count them. About fifteen minutes.",
             "Eine Zeichnung sagt, was gebraucht wird; die Stückliste sagt, was einzukaufen ist. Du gibst "
             "zwei gleichen Motoren denselben Typ, hinterlegst Hersteller und Bestellnummer einmal im "
             "Bauteilkatalog und lässt RelayCAD zählen. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Parts", "Bauteile")
    w.blockleiste()
    m = [G(MOTOR, "Motor 3 phase", "M8", "0.75 kW"), G(MOTOR, "Motor 3 phase", "M9", "0.75 kW")]
    w.geraete(m, (60.0, 120.0), 160.0, draehte=False)
    w.info(("Same part, same type", "Gleiches Teil, gleicher Typ"),
           ("M8 and M9 are two devices but one part: both carry the type 0.75 kW. The bill of materials "
            "groups by type, so it will list the motor once with a quantity of 2. If you typed one type "
            "differently (0,75 kW, 0.75kW) it would become a second line. Use the same spelling every "
            "time, or pick it from the type list.",
            "M8 und M9 sind zwei Geräte, aber ein Teil: Beide tragen den Typ 0.75 kW. Die Stückliste "
            "gruppiert nach Typ und führt den Motor deshalb einmal mit Menge 2 auf. Hättest du einen Typ "
            "anders geschrieben (0,75 kW, 0.75kW), gäbe es eine zweite Zeile. Schreibe immer gleich oder "
            "wähle aus der Typliste."),
           ziel=lambda: t._rect_mm(40, 40 + w.dy, 150, 190 + w.dy, pad=6))

    def katalog():
        p = projekt(t)
        return list(p.daten.get("bauteile", [])) if p is not None else []

    w.add(titel=_x("The parts catalogue", "Der Bauteilkatalog"),
          text=_x("Choose {menu.projekt} > Parts catalogue. Every type in the project is listed. Add a "
                  "manufacturer, an order number and a description for 0.75 kW, then press OK. Do it once "
                  "per type: all devices of that type share it.",
                  "Wähle {menu.projekt} > Bauteilkatalog. Jeder Typ des Projekts steht in der Liste. "
                  "Trage für 0.75 kW Hersteller, Bestellnummer und Beschreibung ein und bestätige mit "
                  "OK. Das gilt einmal je Typ: Alle Geräte dieses Typs teilen es."),
          ziel=lambda: t._rect_menue(1),
          fertig=lambda: any(str(e.get("bestellnr", "")).strip() for e in katalog()),
          knoepfe=[(_x("Skip this step", "Schritt überspringen"), "weiter")])
    w.bericht(["stueckliste"], ("Create the bill of materials", "Die Stückliste erzeugen"),
              zusatz=("every device of the whole project, with quantities",
                      "alle Geräte des ganzen Projekts mit Mengen"))
    w.info(("Read the list", "Die Liste lesen"),
           ("Open the new parts list sheet. Each line is one type with its quantity, manufacturer and "
            "order number: the 0.75 kW motor appears once with 2, the contactor type from lesson 6 once "
            "per copy. A line with no order number means that type is missing from the catalogue.",
            "Öffne das neue Blatt Stückliste. Jede Zeile ist ein Typ mit Menge, Hersteller und "
            "Bestellnummer: Der 0,75-kW-Motor erscheint einmal mit 2, der Schütztyp aus Lektion 6 je "
            "Kopie einmal. Eine Zeile ohne Bestellnummer heißt: Der Typ fehlt im Katalog."),
           ziel=lambda: t._rect_baum())
    w.info(("Excel for purchasing", "Excel für den Einkauf"),
           ("{menu.projekt} > {menu.projekt.doku_excel} writes the same lists to a spreadsheet, and "
            "{menu.projekt.doku_csv} to CSV, for purchasing or a tender. Regenerate after every change: "
            "a list is a snapshot, not a live link.",
            "{menu.projekt} > {menu.projekt.doku_excel} schreibt dieselben Listen in eine Tabelle und "
            "{menu.projekt.doku_csv} in CSV, für Einkauf oder Ausschreibung. Erzeuge nach jeder Änderung "
            "neu: Eine Liste ist eine Momentaufnahme, keine lebendige Verknüpfung."),
           ziel=lambda: t._rect_menue(1))
    w.ende(("Parts specified", "Bauteile festgelegt"),
           ("Last lesson: check, document and export the whole project.",
            "Letzte Lektion: das ganze Projekt prüfen, dokumentieren und exportieren."), 21)


# ================================================================== 20
@lektion(21, ("finish the project", "Projekt abschließen"), ("finish the project", "Projekt abschließen"))
def l20(w):
    t = w.t
    w.intro(("Lesson 21: finish the project", "Lektion 21: das Projekt abschließen"),
            ("A drawing set is done when it is checked, numbered, documented and exported. You run the "
             "checks and produce every list in one go. About ten minutes.",
             "Ein Plansatz ist fertig, wenn er geprüft, nummeriert, dokumentiert und exportiert ist. Du "
             "startest die Prüfungen und erzeugst alle Listen auf einmal. Etwa zehn Minuten."))
    w.projekt()
    w.info(("Check the project", "Projekt prüfen"),
           ("Choose {menu.projekt} > {menu.projekt.pruefen}. It looks for duplicate device names, unconnected pins, "
            "missing cross references and similar slips. Fix what it finds, then run it again until it "
            "is quiet.",
            "Wähle {menu.projekt} > {menu.projekt.pruefen}. Es sucht doppelte Gerätenamen, offene Anschlüsse, fehlende "
            "Querverweise und ähnliche Fehler. Behebe die Funde und starte erneut, bis Ruhe ist."),
           ziel=lambda: t._rect_menue(1))
    w.info(("Number the devices", "Geräte nummerieren"),
           ("{menu.projekt} > {menu.projekt.nummerieren} fills in any missing names in your scheme "
            "(Q, K, F, M, S, B, H, X, A, G, Y). Do it before the lists, not after.",
            "{menu.projekt} > {menu.projekt.nummerieren} ergänzt fehlende Namen nach deinem Schema (Q, K, "
            "F, M, S, B, H, X, A, G, Y). Mache das vor den Listen, nicht danach."),
           ziel=lambda: t._rect_menue(1))
    w.bericht(["deckblatt", "inhalt", "geraete", "klemmen", "kabel", "verbindungen", "stueckliste",
               "sps"], ("Create the full documentation", "Die gesamte Dokumentation erzeugen"),
              zusatz=("cover sheet, contents, device list, terminals, cables, connections, parts list, "
                      "PLC list", "Deckblatt, Inhalt, Geräteliste, Klemmen, Kabel, Verbindungen, "
                      "Stückliste, SPS-Liste"))
    w.info(("Revisions", "Revisionen"),
           ("Every change after release needs a revision: letter, date, who and what. Fill in the "
            "revision in the title block fields and tick the revision overview in the documentation to "
            "list them all.",
            "Jede Änderung nach der Freigabe braucht eine Revision: Buchstabe, Datum, wer und was. Trage "
            "die Revision in den Schriftfeldern ein und hake die Revisionsübersicht in der "
            "Dokumentation an, um alle aufzulisten."))
    w.info(("Export", "Export"),
           ("{menu.projekt} > {menu.projekt.drucken} exports every sheet to one PDF for the customer. {menu.projekt} > "
            "{menu.projekt.doku_excel} gives the parts list for purchasing. File > Export as DXF hands a sheet to "
            "colleagues with other CAD programs.",
            "{menu.projekt} > {menu.projekt.drucken} exportiert alle Blätter in ein PDF für den Kunden. {menu.projekt} > "
            "{menu.projekt.doku_excel} liefert die Stückliste für den Einkauf. Datei > Als DXF "
            "exportieren übergibt ein Blatt an Kollegen mit anderen CAD-Programmen."),
           ziel=lambda: t._rect_menue(1))
    w.add(titel=_x("The checklist", "Die Checkliste"),
          text=_x("Before you hand it over: (1) the project check is quiet, (2) every device has a "
                  "unique name and a type, (3) every terminal and cable has a name, (4) the lists were "
                  "generated after the last change, (5) the PDF was opened and looked at, (6) the "
                  "revision is up to date. You have finished the series. Thank you for building with "
                  "RelayCAD.",
                  "Bevor du übergibst: (1) die Projektprüfung ist ruhig, (2) jedes Gerät hat einen "
                  "eindeutigen Namen und einen Typ, (3) jede Klemme und jedes Kabel hat einen Namen, (4) "
                  "die Listen wurden nach der letzten Änderung erzeugt, (5) das PDF wurde geöffnet und "
                  "angesehen, (6) die Revision ist aktuell. Du hast die Serie abgeschlossen. Danke, dass "
                  "du mit RelayCAD gebaut hast."),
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
