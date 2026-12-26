"""relaycad_skin/lektionen_cad.py - the CAD tools series, lessons 22 to 30 (BSD-3-Clause).

Lessons for everything the program does besides the PLC-controls circuits of lessons 3 to 21:
the drawing and editing tools, layers and blocks, your own symbols, single-pole drawings,
function texts and bridges, file import and export, title block templates, installation and
floor plans, and the AI assistant bridge. They continue the same project, one sheet each.

The lessons are registered in the same tables as lessons 3 to 21 (lektionen_plc.LEKTIONEN ...);
this module only adds the new numbers and the list of tracks for the Help menu."""
from relaycad.model.core import (Bemassung, BlockReferenz, Kreis, Linie, Polylinie, Rechteck,
                                 Schraffur, Text)
from relaycad_skin.lektionen_plc import _x, lektion

SPUREN = (
    (("Drawing and editing", "Zeichnen und Bearbeiten"), (22, 23)),
    (("Symbols and drawing types", "Symbole und Zeichnungsarten"), (24, 25, 26)),
    (("Files and templates", "Dateien und Vorlagen"), (27, 28)),
    (("Installation and AI", "Installation und KI"), (29, 30)),
)


def _anz(t, *klassen):
    return sum(1 for e in t._liste() if isinstance(e, klassen))


def _ueberspringen():
    return [(_x("Skip this step", "Schritt überspringen"), "weiter")]


def _fertig():
    return [(_x("Done", "Fertig"), "weiter"), (_x("Skip this step", "Schritt überspringen"), "weiter")]


def _zeichnen(w, titel, text, klassen, ziel=None):
    """A step that waits until one more element of these classes is on the sheet."""
    t = w.t
    z = {}
    w.add(titel=_x(*titel), text=_x(*text), ziel=ziel or (lambda: t._rect_menue("menu.einfuegen")),
          vorher=lambda: z.update(n=_anz(t, *klassen)),
          fertig=lambda: _anz(t, *klassen) > z.get("n", 0),
          knoepfe=_ueberspringen())


def _tun(w, titel, text, ziel=None):
    """A step for a tool you try yourself; you press Done when you have seen it work."""
    t = w.t
    w.add(titel=_x(*titel), text=_x(*text), ziel=ziel or (lambda: t._rect_menue("menu.bearbeiten")),
          knoepfe=_fertig())


# ---------------------------------------------------------------- checks for lessons 22 to 25
# Every feature step of these lessons waits for a real result in the program: one more object of a
# kind, a changed object or a state (layers, blocks, attributes, project options). These helpers read it.
from relaycad.model.core import (AttributDefinition, Bogen, ElektroMaske, Ellipse, FARBEN, Spline,
                                 Verbindungspunkt, XrefElement)
from relaycad_skin.lektionen import Geraet as G, projekt as _projekt_von

ZEICHENFORMEN = (Linie, Polylinie, Ellipse, Spline, Kreis, Bogen, Rechteck)
ORDNER_EINPOLIG = "12 Single-pole"


def _exakt(t, *klassen):
    """Number of elements of exactly these classes: a spline or an ellipse is not a polyline here."""
    return sum(1 for e in t._liste() if type(e) in klassen)


def _bem_anz(t, *arten):
    """Number of dimensions of these kinds (horizontal, vertikal, ausgerichtet, radius, durchmesser, winkel)."""
    return sum(1 for e in t._liste() if type(e) is Bemassung and e.richtung in arten)


def _form_sig(t):
    """What the drawn shapes look like right now: changes when one is moved, stretched, scaled ..."""
    return tuple(sorted(repr(sorted(e.to_dict().items(), key=lambda kv: kv[0]))
                        for e in t._liste() if type(e) in ZEICHENFORMEN))


def _eig_sig(t):
    """Layer, colour, line type and weight of every object."""
    return tuple(sorted((id(e), str(e.layer), str(e.farbe), bool(e.eig_farbe), str(e.linientyp), str(e.staerke))
                        for e in t._liste() if hasattr(e, "layer")))


def _blockkopien(t):
    """Plain blocks of the sheet (no devices with a mask, no external references)."""
    return [e for e in t._liste() if type(e) is BlockReferenz and e.geraet_maske() is None]


def _geraeteblocks(t):
    """Devices of the sheet: blocks that carry a device mask."""
    return [e for e in t._liste() if type(e) is BlockReferenz and e.geraet_maske() is not None]


def _gerkenn(b):
    """The device tag of a device block (empty when not filled in)."""
    m = b.geraet_maske()
    v = str(b.attribute.get("IND", m.werte.get("IND", "") if m is not None else "")).strip()
    return "" if v in ("", "IND") else v


def _op_wache(t, typ):
    """True once the editing command typ (rotate, scale, mirror, stretch) has run and changed a shape."""
    s = {"basis": None, "ok": False}

    def pruef():
        if s["ok"]:
            return True
        op = getattr(t.app, "_op", None)
        if isinstance(op, dict) and op.get("typ") == typ:
            if s["basis"] is None:
                s["basis"] = _form_sig(t)
        elif s["basis"] is not None:
            if _form_sig(t) != s["basis"]:
                s["ok"] = True
            else:
                s["basis"] = None
        return s["ok"]

    pruef.zuruecksetzen = lambda: s.update(basis=None, ok=False)
    return pruef


def _t_mehr(name, fn, n=1):
    """Part of a step: fn() must be n higher than when the step began."""
    return (name, fn, "mehr", n)


def _t_weniger(name, fn, n=1):
    return (name, fn, "weniger", n)


def _t_anders(name, fn):
    """Part of a step: fn() must differ from what it was when the step began."""
    return (name, fn, "anders", 0)


def _t_ist(name, fn):
    """Part of a step: fn() must be true."""
    return (name, fn, "ist", 0)


def _schritt_pruefen(w, titel, text, teile, ziel=None, vorher=None):
    """A feature step. It is done when every part is met, read from the real state of the program.
    While some parts are met and others not, a hint names what is still missing."""
    t = w.t
    basis = {}

    def vor():
        basis.clear()
        for i, (_n, fn, _art, _k) in enumerate(teile):
            z = getattr(fn, "zuruecksetzen", None)
            if z is not None:
                z()
        if vorher is not None:
            vorher()
        for i, (_n, fn, _art, _k) in enumerate(teile):
            try:
                basis[i] = fn()
            except Exception:
                basis[i] = None

    def offen():
        fehlt = []
        for i, (name, fn, art, k) in enumerate(teile):
            try:
                v = fn()
                if art == "mehr":
                    ok = v >= basis[i] + k
                elif art == "weniger":
                    ok = v <= basis[i] - k
                elif art == "anders":
                    ok = v != basis[i]
                else:
                    ok = bool(v)
            except Exception:
                ok = False
            if not ok:
                fehlt.append(name)
        return fehlt

    def hinweis():
        f = offen()
        if f and len(f) < len(teile):
            return _x("Still to do: ", "Noch offen: ") + ", ".join(_x(*n) for n in f)
        return ""

    w.add(titel=_x(*titel), text=_x(*text), ziel=ziel or (lambda: t._rect_menue("menu.einfuegen")),
          vorher=vor, fertig=lambda: not offen(), hinweis=hinweis, knoepfe=_ueberspringen())


def _schritt_doku(w, titel, text, berichte=(), einpolig=None):
    """A step that waits until the documentation was created again (with these report types ticked and,
    when einpolig is True or False, the single-pole option in that state)."""
    t = w.t
    z = {}

    def vorher():
        p = _projekt_von(t)
        z["doku"] = p.doku if p is not None else None

    def fertig():
        p = _projekt_von(t)
        if p is None or p.doku is z.get("doku"):
            return False
        if not set(berichte) <= set(p.doku.get("berichte", [])):
            return False
        return einpolig is None or bool(p.doku.get("einpolig_auswerten")) == einpolig

    w.add(titel=_x(*titel), text=_x(*text), ziel=lambda: t._rect_menue("menu.projekt"),
          vorher=vorher, fertig=fertig, knoepfe=_ueberspringen())


# ================================================================== 21
@lektion(22, ("drawing and editing tools", "Zeichen- und Bearbeitungswerkzeuge"),
         ("drawing and editing tools", "Zeichen- und Bearbeitungswerkzeuge"))
def l21(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 22: drawing and editing tools", "Lektion 22: Zeichen- und Bearbeitungswerkzeuge"),
            ("A schematic needs more than symbols: frames, notes, outlines of a panel, dimensions. On a "
             "practice sheet you use every 2D drawing tool once and then the editing tools that change what "
             "you drew. Each step waits until RelayCAD sees your result, so nothing is skipped by "
             "accident. About thirty minutes.",
             "Ein Schaltplan braucht mehr als Symbole: Rahmen, Hinweise, Umrisse eines Schranks, Maße. "
             "Auf einem Übungsblatt nutzt du jedes 2D-Zeichenwerkzeug einmal und dann die "
             "Bearbeitungswerkzeuge, die das Gezeichnete verändern. Jeder Schritt wartet, bis RelayCAD dein "
             "Ergebnis sieht, es wird also nichts versehentlich übersprungen. Etwa dreißig Minuten."))
    w.projekt()
    w.blatt("Drawing tools", "Zeichenwerkzeuge")

    # ---- drawing tools
    _schritt_pruefen(w, ("Line and polyline", "Linie und Polylinie"),
             ("Draw one of each. Choose {menu.einfuegen} > {menu.einfuegen.linie} and click the start and "
              "the end of the line. Then choose {menu.einfuegen} > {menu.einfuegen.polylinie} and click "
              "several corners: Enter or a right-click finishes, typing C closes the shape. A polyline "
              "stays one object however many corners it has. In the command line a line is L, then 100,50, "
              "then @50,0 (50 to the right of the start).",
              "Zeichne von beiden eins. Wähle {menu.einfuegen} > {menu.einfuegen.linie} und klicke Anfang "
              "und Ende der Linie. Wähle dann {menu.einfuegen} > {menu.einfuegen.polylinie} und klicke "
              "mehrere Ecken: Enter oder ein Rechtsklick beendet, die Eingabe C schließt die Form. Eine "
              "Polylinie bleibt ein Objekt, egal wie viele Ecken sie hat. In der Befehlszeile ist eine Linie "
              "L, dann 100,50, dann @50,0 (50 nach rechts vom Start)."),
             [_t_mehr(("Line", "Linie"), lambda: _exakt(t, Linie)),
              _t_mehr(("Polyline", "Polylinie"), lambda: _exakt(t, Polylinie))])
    _schritt_pruefen(w, ("Arc, ellipse and spline", "Bogen, Ellipse und Spline"),
             ("Curves have their own tools in the same menu. Arc ({menu.einfuegen.bogen}): click the centre, "
              "the start point and the end point (the toolbar can switch to 3 points on the arc). Ellipse "
              "({menu.einfuegen.ellipse}): click the centre, the end of the first axis and a point that sets "
              "the second half axis. Spline ({menu.einfuegen.spline}): click support points, the smooth "
              "curve runs through them, finish like a polyline.",
              "Kurven haben eigene Werkzeuge im selben Menü. Bogen ({menu.einfuegen.bogen}): Klicke den "
              "Mittelpunkt, den Startpunkt und den Endpunkt (die Werkzeugleiste kann auf 3 Punkte auf dem "
              "Bogen umschalten). Ellipse ({menu.einfuegen.ellipse}): Klicke den Mittelpunkt, das Ende der "
              "ersten Achse und einen Punkt, der die zweite Halbachse festlegt. Spline "
              "({menu.einfuegen.spline}): Klicke Stützpunkte, die glatte Kurve läuft durch sie, beende wie "
              "bei einer Polylinie."),
             [_t_mehr(("Arc", "Bogen"), lambda: _exakt(t, Bogen)),
              _t_mehr(("Ellipse", "Ellipse"), lambda: _exakt(t, Ellipse)),
              _t_mehr(("Spline", "Spline"), lambda: _exakt(t, Spline))])
    _schritt_pruefen(w, ("Rectangle and circle", "Rechteck und Kreis"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.rechteck} and click two opposite corners. Or type "
              "REC in the command line, then 100,50 and 40,20 (a corner, then width and height). Then "
              "{menu.einfuegen} > {menu.einfuegen.kreis}: click the centre, then a point on the circle. "
              "CIRCLE, 100,50 and 10 gives the same circle with radius 10; the toolbar switches between "
              "radius and diameter. Draw the circle next to the rectangle.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.rechteck} und klicke zwei gegenüberliegende Ecken. "
              "Oder tippe REC in die Befehlszeile, dann 100,50 und 40,20 (eine Ecke, dann Breite und Höhe). "
              "Dann {menu.einfuegen} > {menu.einfuegen.kreis}: Klicke den Mittelpunkt, dann einen Punkt auf "
              "dem Kreis. CIRCLE, 100,50 und 10 ergibt denselben Kreis mit Radius 10; die Werkzeugleiste "
              "schaltet zwischen Radius und Durchmesser um. Zeichne den Kreis neben das Rechteck."),
             [_t_mehr(("Rectangle", "Rechteck"), lambda: _exakt(t, Rechteck)),
              _t_mehr(("Circle", "Kreis"), lambda: _exakt(t, Kreis))])
    _schritt_pruefen(w, ("Hatch the rectangle", "Das Rechteck schraffieren"),
             ("Click the rectangle to select it, then choose {menu.einfuegen} > {menu.einfuegen.schraffur}. "
              "The dialog offers a line pattern or a solid fill, the spacing and the angle. Hatching marks "
              "a cut face or a mounting plate. Without a selection the same command asks you to click "
              "inside a closed area instead.",
              "Klicke das Rechteck an, um es zu wählen, und wähle dann {menu.einfuegen} > "
              "{menu.einfuegen.schraffur}. Der Dialog bietet ein Linienmuster oder eine Volltonfläche, den "
              "Abstand und den Winkel. Eine Schraffur kennzeichnet eine Schnittfläche oder eine "
              "Montageplatte. Ohne Auswahl fordert derselbe Befehl dich auf, in einen geschlossenen "
              "Bereich zu klicken."),
             [_t_mehr(("Hatch", "Schraffur"), lambda: _exakt(t, Schraffur))])

    # ---- dimensions and text
    _schritt_pruefen(w, ("Linear dimensions and a chain", "Längenmaße und eine Maßkette"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.bemassung} > {menu.einfuegen.bemassung_linear}, "
              "click both ends of the rectangle's long side and then where the dimension line goes: sideways "
              "gives a horizontal, up or down a vertical dimension, a slanted line is measured along itself. "
              "Then pick Chain dimension in the same submenu: after the first one every further click adds "
              "the next dimension in the same row (Esc or a right-click ends). Make three dimensions in "
              "total.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.bemassung} > {menu.einfuegen.bemassung_linear}, "
              "klicke beide Enden der langen Rechteckseite und dann dorthin, wo die Maßlinie liegen soll: "
              "seitlich ergibt ein waagerechtes, nach oben oder unten ein senkrechtes Maß, eine schräge "
              "Linie wird entlang ihrer selbst gemessen. Wähle dann im selben Untermenü Kettenbemaßung: Nach "
              "dem ersten Maß fügt jeder weitere Klick das nächste Maß in derselben Reihe hinzu (Esc oder "
              "Rechtsklick beendet). Setze insgesamt drei Maße."),
             [_t_mehr(("three dimensions", "drei Maße"),
                    lambda: _bem_anz(t, "horizontal", "vertikal", "ausgerichtet"), 3)])
    _schritt_pruefen(w, ("Radius, diameter and angle", "Radius, Durchmesser und Winkel"),
             ("The same submenu has more kinds. {menu.einfuegen.radius} and {menu.einfuegen.durchmesser}: "
              "click the circle, then where the text goes (DR and DD in the command line). "
              "{menu.einfuegen.winkel}: click the corner point, a point on each leg and then the arc position; "
              "draw two lines from one corner first to have an angle to measure. "
              "{menu.einfuegen.winkel_linien} takes the two lines instead of the points. The toolbar shows "
              "which kind is active.",
              "Dasselbe Untermenü hat weitere Arten. {menu.einfuegen.radius} und "
              "{menu.einfuegen.durchmesser}: Klicke den Kreis, dann dorthin, wo der Text stehen soll (DR und "
              "DD in der Befehlszeile). {menu.einfuegen.winkel}: Klicke den Scheitelpunkt, je einen Punkt "
              "auf den beiden Schenkeln und dann die Lage des Bogens; zeichne vorher zwei Linien von einer "
              "Ecke aus, damit es einen Winkel zu messen gibt. {menu.einfuegen.winkel_linien} nimmt statt "
              "der Punkte die beiden Linien. Die Werkzeugleiste zeigt, welche Art gerade aktiv ist."),
             [_t_mehr(("Radius", "Radius"), lambda: _bem_anz(t, "radius")),
              _t_mehr(("Diameter", "Durchmesser"), lambda: _bem_anz(t, "durchmesser")),
              _t_mehr(("Angle", "Winkel"), lambda: _bem_anz(t, "winkel"))])
    _schritt_pruefen(w, ("Add a note", "Einen Hinweis schreiben"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.text} and click where it goes. The dialog holds the "
              "text, the font, bold, the height, the angle and the insertion point. ISO and ISO italic are "
              "the standard single-stroke lettering. Type a note such as Mounting plate.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.text} und klicke an die Stelle. Der Dialog enthält "
              "den Text, die Schrift, Fett, die Höhe, den Winkel und den Einfügepunkt. ISO und ISO kursiv "
              "sind die genormte Strichschrift. Tippe einen Hinweis wie Montageplatte."),
             [_t_mehr(("Text", "Text"), lambda: _exakt(t, Text))])

    # ---- editing tools
    def trim_wache():
        s = {"basis": None, "ok": False}

        def pruef():
            if s["ok"]:
                return True
            aktiv = getattr(a, "_trim_status", "none") != "none"
            if aktiv and s["basis"] is None:
                s["basis"] = _form_sig(t)
            if aktiv and getattr(a, "_trim_anzahl", 0) > 0:
                s["ok"] = True
            elif s["basis"] is not None and _form_sig(t) != s["basis"]:
                s["ok"] = True
            return s["ok"]

        pruef.zuruecksetzen = lambda: s.update(basis=None, ok=False)
        return pruef

    _schritt_pruefen(w, ("Offset and trim", "Versetzen und Stutzen"),
             ("Offset makes a parallel copy: choose Offset in the Edit menu or type OFFSET, enter a "
              "distance such as 10, click an object (line, circle, arc, rectangle or polyline) and then click "
              "the side where the copy goes. Trim cuts objects back at others: choose {tb.wz.stutzen} in "
              "the Edit menu or type TR, click the cutting edge, press Enter (without a pick every object "
              "is a cutting edge), then click the part to remove. Esc ends both.",
              "Versetzen macht eine parallele Kopie: Wähle Versatz im Menü Bearbeiten oder tippe OFFSET, gib "
              "einen Abstand wie 10 ein, klicke ein Objekt (Linie, Kreis, Bogen, Rechteck oder Polylinie) "
              "und dann die Seite, auf der die Kopie entstehen soll. Stutzen kürzt Objekte an anderen: Wähle "
              "{tb.wz.stutzen} im Menü Bearbeiten oder tippe TR, klicke die Schnittkante, drücke Enter (ohne "
              "Auswahl ist jedes Objekt eine Schnittkante) und klicke dann das Stück, das weg soll. Esc "
              "beendet beides."),
             [_t_mehr(("Offset copy", "Versatzkopie"), lambda: sum(1 for e in t._liste() if type(e) in ZEICHENFORMEN)),
              _t_ist(("Trim", "Stutzen"), trim_wache())],
             ziel=lambda: t._rect_menue("menu.bearbeiten"))
    _schritt_pruefen(w, ("Array", "Reihe"),
             ("Click the circle to select it, then choose Edit > {menu.bearbeiten.reihe}. The dialog asks "
              "for columns, rows and the distance between copies; 3 columns, 1 row and 10 mm is the default. "
              "The copies are ordinary objects. Ctrl+Z undoes it.",
              "Klicke den Kreis an, um ihn zu wählen, und wähle dann Bearbeiten > {menu.bearbeiten.reihe}. "
              "Der Dialog fragt nach Spalten, Zeilen und dem Abstand der Kopien; Standard sind 3 Spalten, 1 "
              "Zeile und 10 mm. Die Kopien sind gewöhnliche Objekte. Strg+Z macht es rückgängig."),
             [_t_mehr(("copies", "Kopien"), lambda: sum(1 for e in t._liste() if type(e) in ZEICHENFORMEN), 2)],
             ziel=lambda: t._rect_menue("menu.bearbeiten"))
    _schritt_pruefen(w, ("Scale, rotate and mirror", "Skalieren, Drehen und Spiegeln"),
             ("Select an object, then use each command from the Edit menu. {menu.bearbeiten.skalieren}: "
              "click a base point and type a factor such as 2 or 0.5. {menu.bearbeiten.drehen}: click a base "
              "point away from the object's own centre, then type an angle in degrees or click a direction. "
              "{menu.bearbeiten.spiegeln}: click two points of the mirror line, then answer whether to "
              "delete the original (No leaves a mirrored copy). Without a selection the command first "
              "asks you to pick objects: finish with Enter or a right-click.",
              "Wähle ein Objekt und nutze dann jeden Befehl aus dem Menü Bearbeiten. "
              "{menu.bearbeiten.skalieren}: Klicke einen Basispunkt und tippe einen Faktor wie 2 oder 0,5. "
              "{menu.bearbeiten.drehen}: Klicke einen Basispunkt abseits des Objektmittelpunkts, tippe dann "
              "einen Winkel in Grad oder klicke eine Richtung. {menu.bearbeiten.spiegeln}: Klicke zwei "
              "Punkte der Spiegellinie und antworte dann, ob das Original gelöscht werden soll (Nein "
              "lässt eine gespiegelte Kopie stehen). Ohne Auswahl fordert der Befehl dich zuerst auf, "
              "Objekte zu wählen: Beende mit Enter oder Rechtsklick."),
             [_t_ist(("Scale", "Skalieren"), _op_wache(t, "scale")),
              _t_ist(("Rotate", "Drehen"), _op_wache(t, "rotate")),
              _t_ist(("Mirror", "Spiegeln"), _op_wache(t, "mirror"))],
             ziel=lambda: t._rect_menue("menu.bearbeiten"))
    _schritt_pruefen(w, ("Stretch", "Strecken"),
             ("Stretch moves only the points inside a window, so the rest of the shape follows like a "
              "rubber band. Choose Stretch in the Edit menu or type STRETCH, drag a window around one end "
              "of the rectangle or of a line, click a base point and then the target point.",
              "Strecken verschiebt nur die Punkte innerhalb eines Fensters, der Rest der Form folgt wie ein "
              "Gummiband. Wähle Strecken im Menü Bearbeiten oder tippe STRETCH, ziehe ein Fenster um ein "
              "Ende des Rechtecks oder einer Linie, klicke einen Basispunkt und dann den Zielpunkt."),
             [_t_ist(("Stretch", "Strecken"), _op_wache(t, "stretch"))],
             ziel=lambda: t._rect_menue("menu.bearbeiten"))
    _schritt_pruefen(w, ("Grips", "Griffe"),
             ("Press Esc, then click a line: small grips appear at its ends and middle. Drag an end grip to "
              "change the line, drag the middle grip to move it. Every object has its own: a rectangle its "
              "corners, a circle its centre and a point on the circle. Left-to-right selection windows pick "
              "only what lies fully inside, right-to-left everything they touch.",
              "Drücke Esc und klicke dann eine Linie: An ihren Enden und in der Mitte erscheinen kleine "
              "Griffe. Ziehe einen Endgriff, um die Linie zu ändern, den Mittelgriff, um sie zu "
              "verschieben. Jedes Objekt hat eigene: ein Rechteck seine Ecken, ein Kreis seinen Mittelpunkt "
              "und einen Punkt auf dem Kreis. Auswahlfenster von links nach rechts wählen nur, was ganz "
              "darin liegt, von rechts nach links alles, was sie berühren."),
             [_t_anders(("Shape changed", "Form geändert"), lambda: _form_sig(t))],
             ziel=lambda: None)
    _schritt_pruefen(w, ("Match properties", "Eigenschaften übertragen"),
             ("Dimensions and notes sit on layers of their own. Choose Match properties in the Edit menu or "
              "type MA, click a dimension as the source and then click the rectangle: it takes the layer, "
              "colour, line type and line weight of the source. Esc or a right-click ends the command.",
              "Maße und Hinweise liegen auf eigenen Ebenen. Wähle Eigenschaften übertragen im Menü "
              "Bearbeiten oder tippe MA, klicke ein Maß als Quelle und dann das Rechteck: Es übernimmt "
              "Ebene, Farbe, Linientyp und Linienstärke der Quelle. Esc oder Rechtsklick beendet den "
              "Befehl."),
             [_t_anders(("Properties copied", "Eigenschaften übertragen"), lambda: _eig_sig(t))],
             ziel=lambda: t._rect_menue("menu.bearbeiten"))
    w.ende(("Drawing tools done", "Zeichenwerkzeuge geschafft"),
           ("You have drawn every kind of 2D object, dimensioned, hatched and labelled them, and used the "
            "editing tools on them. Next: layers, blocks and attributes.",
            "Du hast jede Art von 2D-Objekt gezeichnet, bemaßt, schraffiert und beschriftet und die "
            "Bearbeitungswerkzeuge darauf angewendet. Als Nächstes: Ebenen, Blöcke und Attribute."), 23)


# ================================================================== 22
@lektion(23, ("layers and blocks", "Ebenen und Blöcke"), ("layers, blocks and attributes",
                                                          "Ebenen, Blöcke und Attribute"))
def l22(w):
    t = w.t
    a = t.app
    z = {"namen": set()}
    w.intro(("Lesson 23: layers, blocks and attributes", "Lektion 23: Ebenen, Blöcke und Attribute"),
            ("Layers sort a drawing so you can colour, hide and print parts of it separately. Blocks turn "
             "a group of objects into one reusable object, attributes are text fields in it that differ per "
             "copy, and an external reference shows another drawing without copying it. Each step waits "
             "until you have really done it. About twenty-five minutes.",
             "Ebenen sortieren eine Zeichnung, damit du Teile getrennt einfärben, ausblenden und drucken "
             "kannst. Blöcke machen aus einer Gruppe von Objekten ein wiederverwendbares Objekt, Attribute "
             "sind Textfelder darin, die je Kopie anders sind, und eine externe Referenz zeigt eine andere "
             "Zeichnung, ohne sie zu kopieren. Jeder Schritt wartet, bis du es wirklich getan hast. Etwa "
             "fünfundzwanzig Minuten."))
    w.projekt()
    w.blatt("Layers and blocks", "Ebenen und Blöcke")

    def neue_layer():
        """The layers made since the first step began."""
        return [n for n in a.layers if n not in z["namen"]]

    def eigene_werte():
        for n in neue_layer():
            l = a.layers[n]
            if abs(float(l.staerke) - 0.35) > 1e-9 or str(l.farbe).lower() != str(FARBEN["cyan"]).lower():
                return True
        return False

    def form_auf_neuer_ebene():
        neu = neue_layer()
        return sum(1 for e in t._liste() if type(e) in ZEICHENFORMEN and e.layer in neu)

    def versteckt_wache():
        s = {"aus": False}

        def pruef():
            neu = neue_layer()
            if any(not a.layers[n].sichtbar for n in neu):
                s["aus"] = True
            return s["aus"] and bool(neu) and all(a.layers[n].sichtbar for n in neu)

        pruef.zuruecksetzen = lambda: s.update(aus=False)
        return pruef

    # ---- layers
    _schritt_pruefen(w, ("A layer of your own", "Eine eigene Ebene"),
             ("Open the layer manager with {menu.format} > {tb.layer_btn} (in the Classic interface style it "
              "is the Layers button of the toolbar). Press New..., call the layer NOTES, pick a colour other "
              "than the default and another line weight, and press OK. Then close the manager. Electrical "
              "objects go on layers RelayCAD makes itself (E_DEVICES, E_LINES ...); everything you draw "
              "yourself goes on the active layer.",
              "Öffne die Ebenenverwaltung mit {menu.format} > {tb.layer_btn} (im klassischen "
              "Oberflächenstil ist es der Knopf Ebenen der Werkzeugleiste). Drücke Neu..., nenne die Ebene "
              "HINWEISE, wähle eine andere Farbe als die vorgegebene und eine andere Linienstärke und "
              "bestätige mit OK. Schließe dann die Verwaltung. Elektrische Objekte liegen auf Ebenen, die "
              "RelayCAD selbst anlegt (E_DEVICES, E_LINES ...); alles, was du selbst zeichnest, liegt auf "
              "der aktiven Ebene."),
             [_t_mehr(("New layer", "Neue Ebene"), lambda: len(a.layers)),
              _t_ist(("Colour or line weight", "Farbe oder Linienstärke"), eigene_werte)],
             ziel=lambda: t._rect_menue("menu.format"), vorher=lambda: z.update(namen=set(a.layers)))
    _schritt_pruefen(w, ("Draw on the active layer", "Auf der aktiven Ebene zeichnen"),
             ("Press Esc so nothing is selected (with a selection the list moves the selected objects "
              "instead), then choose {menu.format} > {menu.format.ebene} and pick your new layer. Everything "
              "you draw next goes on it and takes its colour. Draw a small shape of your own: a rectangle "
              "about 20 mm wide with a line through it.",
              "Drücke Esc, damit nichts gewählt ist (bei einer Auswahl verschiebt die Liste die gewählten "
              "Objekte stattdessen), wähle dann {menu.format} > {menu.format.ebene} und deine neue Ebene. "
              "Alles, was du als Nächstes zeichnest, liegt darauf und hat ihre Farbe. Zeichne eine kleine "
              "eigene Form: ein Rechteck von etwa 20 mm Breite mit einer Linie darin."),
             [_t_ist(("Active layer", "Aktive Ebene"), lambda: a.aktiver_layer.get() in neue_layer()),
              _t_ist(("Two shapes on it", "Zwei Formen darauf"), lambda: form_auf_neuer_ebene() >= 2)],
             ziel=lambda: t._rect_menue("menu.format"))
    _schritt_pruefen(w, ("Hide and show a layer", "Eine Ebene aus- und einblenden"),
             ("Open the layer manager again, select your layer, press Edit... and untick Visible: the shape "
              "disappears from the sheet but is not deleted. Press OK, then bring it back the same way "
              "(tick Visible).",
              "Öffne die Ebenenverwaltung erneut, wähle deine Ebene, drücke Bearbeiten... und nimm das "
              "Häkchen bei Sichtbar weg: Die Form verschwindet vom Blatt, ist aber nicht gelöscht. "
              "Bestätige mit OK und hole sie auf demselben Weg zurück (Sichtbar anhaken)."),
             [_t_ist(("Hide it, then show it again", "Ausblenden und wieder einblenden"), versteckt_wache())],
             ziel=lambda: t._rect_menue("menu.format"))

    # ---- blocks and attributes
    _schritt_pruefen(w, ("Define an attribute", "Ein Attribut definieren"),
             ("A block can carry text fields that differ per copy. Choose {menu.bloecke} > "
              "{menu.bloecke.attdef}: the dialog asks for a tag (type NAME), a prompt, a default value, the "
              "text height and whether it is shown. Then click inside your shape to place it. In the "
              "drawing you see the tag as a placeholder.",
              "Ein Block kann Textfelder tragen, die je Kopie anders sind. Wähle {menu.bloecke} > "
              "{menu.bloecke.attdef}: Der Dialog fragt nach einem Namen (tippe NAME), einer Eingabeaufforderung, "
              "einem Vorgabewert, der Texthöhe und ob es angezeigt wird. Klicke dann in deine Form, um es zu "
              "setzen. In der Zeichnung siehst du den Namen als Platzhalter."),
             [_t_mehr(("Attribute", "Attribut"), lambda: _exakt(t, AttributDefinition))],
             ziel=lambda: t._rect_menue("menu.bloecke"))
    _schritt_pruefen(w, ("Create a block", "Einen Block erzeugen"),
             ("Select the shape and the attribute together (drag a window around them) and press B, or "
              "choose {menu.bloecke} > {menu.einfuegen.block_erzeugen}. Click the base point, the point that "
              "hangs on the mouse when you insert the block, then name the block. It is saved as a file "
              "(.relayblock) in the block folder; a colleague can load it with {menu.bloecke} > "
              "{menu.bloecke.laden}. RelayCAD then asks for the value of NAME for this first copy.",
              "Wähle die Form und das Attribut zusammen (ziehe ein Fenster darum) und drücke B oder wähle "
              "{menu.bloecke} > {menu.einfuegen.block_erzeugen}. Klicke den Basispunkt, den Punkt, an dem der "
              "Block beim Einfügen an der Maus hängt, und gib dem Block einen Namen. Er wird als Datei "
              "(.relayblock) im Blockordner gespeichert; ein Kollege kann ihn mit {menu.bloecke} > "
              "{menu.bloecke.laden} laden. RelayCAD fragt dann nach dem Wert von NAME für diese erste Kopie."),
             [_t_mehr(("Block", "Block"), lambda: len(_blockkopien(t))),
              _t_ist(("Attribute inside the block", "Attribut im Block"),
                   lambda: any(any(isinstance(k, AttributDefinition) for k in b.elemente) for b in _blockkopien(t)))],
             ziel=lambda: t._rect_menue("menu.bloecke"))

    def verschiedene_werte():
        for b in _blockkopien(t):
            for ad in b.attribut_definitionen():
                werte = {str(c.attribute.get(ad.tag, "")).strip() for c in _blockkopien(t)
                         if c.block_name == b.block_name}
                werte.discard("")
                if len(werte) >= 2:
                    return True
        return False

    _schritt_pruefen(w, ("Insert a second copy", "Eine zweite Kopie einfügen"),
             ("Press I ({menu.einfuegen.block_einfuegen}): the block browser opens on your block folders. "
              "Double-click your block and click where the copy goes. BL ({menu.einfuegen.block_liste}) "
              "opens the same list. RelayCAD asks for NAME again: type another value. Every copy keeps its "
              "own value.",
              "Drücke I ({menu.einfuegen.block_einfuegen}): Der Blockbrowser öffnet sich auf deinen "
              "Blockordnern. Doppelklicke deinen Block und klicke dorthin, wo die Kopie hin soll. BL "
              "({menu.einfuegen.block_liste}) öffnet dieselbe Liste. RelayCAD fragt erneut nach NAME: "
              "Tippe einen anderen Wert. Jede Kopie behält ihren eigenen Wert."),
             [_t_mehr(("Block copy", "Blockkopie"), lambda: len(_blockkopien(t))),
              _t_ist(("Different values", "Verschiedene Werte"), verschiedene_werte)],
             ziel=lambda: t._rect_menue("menu.bloecke"))
    _schritt_pruefen(w, ("Edit attributes", "Attribute bearbeiten"),
             ("Select one copy and choose {menu.bloecke} > {menu.bloecke.attedit} (double-clicking the "
              "block does the same). Change the value and press OK: only that copy changes. A tick per "
              "field decides whether its text is shown, so a value can be hidden without being deleted.",
              "Wähle eine Kopie und wähle {menu.bloecke} > {menu.bloecke.attedit} (ein Doppelklick auf den "
              "Block macht dasselbe). Ändere den Wert und bestätige mit OK: Nur diese Kopie ändert sich. Ein "
              "Häkchen je Feld bestimmt, ob sein Text angezeigt wird, ein Wert lässt sich also ausblenden, "
              "ohne ihn zu löschen."),
             [_t_anders(("Attribute values", "Attributwerte"),
                      lambda: tuple(sorted(repr((sorted(b.attribute.items()), sorted(b.ausgeblendet)))
                                           for b in _blockkopien(t))))],
             ziel=lambda: t._rect_menue("menu.bloecke"))
    _schritt_pruefen(w, ("Explode a block", "Einen Block auflösen"),
             ("Select a copy and press X, or choose {menu.bloecke} > {menu.einfuegen.block_aufloesen}. The "
              "copy falls back into its parts: lines, shapes and the attribute, which stays an attribute. "
              "The block file and the other copies are not touched.",
              "Wähle eine Kopie und drücke X oder wähle {menu.bloecke} > "
              "{menu.einfuegen.block_aufloesen}. Die Kopie zerfällt wieder in ihre Teile: Linien, Formen "
              "und das Attribut, das ein Attribut bleibt. Die Blockdatei und die anderen Kopien bleiben "
              "unberührt."),
             [_t_weniger(("Block copies", "Blockkopien"), lambda: len(_blockkopien(t)))],
             ziel=lambda: t._rect_menue("menu.bloecke"))

    # ---- external references
    def xrefs():
        return [e for e in t._liste() if type(e) is XrefElement]

    def xref_aus_wache():
        s = {"aus": False}

        def pruef():
            if any(not x.sichtbar for x in xrefs()):
                s["aus"] = True
            return s["aus"]

        pruef.zuruecksetzen = lambda: s.update(aus=False)
        return pruef

    _schritt_pruefen(w, ("An external reference", "Eine externe Referenz"),
             ("{menu.bloecke} > {menu.bloecke.xref} opens the list of references, {menu.bloecke.xref_hinzu} "
              "attaches one directly. Pick another drawing file (.cadjson, .dxf or .dwg; not this "
              "drawing itself) and click the insertion point: a floor plan under an installation plan, say. "
              "It is shown and snappable, but not editable, and it updates when the file changes. Only the "
              "path is saved. In the list, the On / Off button hides it again; do that once.",
              "{menu.bloecke} > {menu.bloecke.xref} öffnet die Liste der Referenzen, "
              "{menu.bloecke.xref_hinzu} hängt direkt eine an. Wähle eine andere Zeichnungsdatei (.cadjson, "
              ".dxf oder .dwg; nicht diese Zeichnung selbst) und klicke den Einfügepunkt: zum Beispiel ein "
              "Grundriss unter einem Installationsplan. Sie wird angezeigt und ist fangbar, aber nicht "
              "bearbeitbar, und sie aktualisiert sich, wenn sich die Datei ändert. Gespeichert wird nur der "
              "Pfad. In der Liste blendet der Knopf Ein / Aus sie wieder aus; tu das einmal."),
             [_t_mehr(("External reference", "Externe Referenz"), lambda: len(xrefs())),
              _t_ist(("Switched off once", "Einmal ausgeschaltet"), xref_aus_wache())],
             ziel=lambda: t._rect_menue("menu.bloecke"))
    w.ende(("Layers and blocks done", "Ebenen und Blöcke geschafft"),
           ("You sorted a drawing with a layer of your own, built a block with an attribute, placed copies "
            "with their own values, exploded one and attached a reference. Next: turning a drawing into a "
            "real electrical device with pins and a mask.",
            "Du hast eine Zeichnung mit einer eigenen Ebene sortiert, einen Block mit Attribut gebaut, "
            "Kopien mit eigenen Werten gesetzt, eine aufgelöst und eine Referenz angehängt. Als Nächstes: "
            "aus einer Zeichnung ein echtes elektrisches Gerät mit Anschlüssen und Maske machen."), 24)


# ================================================================== 23
@lektion(24, ("your own symbol", "Dein eigenes Symbol"), ("your own device symbol",
                                                           "Dein eigenes Gerätesymbol"))
def l23(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 24: your own symbol", "Lektion 24: dein eigenes Symbol"),
            ("The library cannot hold every part. You draw a signal light, give it pins and a device mask, "
             "turn the drawing into a device, place copies with their own tags, make one of them an "
             "auxiliary device and see the result in the device list. Each step waits for your result. "
             "About twenty minutes.",
             "Die Bibliothek kann nicht jedes Teil enthalten. Du zeichnest eine Signalleuchte, gibst ihr "
             "Anschlüsse und eine Maske, machst aus der Zeichnung ein Gerät, setzt Kopien mit eigenen "
             "Kennzeichen, machst eine davon zum Hilfsgerät und siehst das Ergebnis in der Geräteliste. "
             "Jeder Schritt wartet auf dein Ergebnis. Etwa zwanzig Minuten."))
    w.projekt()
    w.blatt("Own symbol", "Eigenes Symbol")

    def pins_mit_namen():
        return {p.wert.strip() for p in t._liste() if type(p) is Verbindungspunkt}

    def geraete_mit_pins():
        return any(sum(1 for k in b.elemente if type(k) is Verbindungspunkt) >= 2 for b in _geraeteblocks(t))

    def verschiedene_kennzeichen():
        return len({_gerkenn(b) for b in _geraeteblocks(t)} - {""}) >= 2

    def haupt_und_hilfs():
        rollen = {}
        for b in _geraeteblocks(t):
            k = _gerkenn(b)
            if k:
                rollen.setdefault(k, set()).add(b.geraet_maske().rolle)
        return any({"haupt", "hilfs"} <= r for r in rollen.values())

    _schritt_pruefen(w, ("Draw the body", "Den Körper zeichnen"),
             ("Draw the symbol itself with {menu.einfuegen} > {menu.einfuegen.rechteck}: a rectangle about "
              "10 mm wide and 20 mm high, with a circle or a few lines inside. It only has to look right: "
              "RelayCAD does not care what it is.",
              "Zeichne das Symbol selbst mit {menu.einfuegen} > {menu.einfuegen.rechteck}: ein Rechteck von "
              "etwa 10 mm Breite und 20 mm Höhe, mit einem Kreis oder ein paar Linien darin. Es muss nur "
              "richtig aussehen: RelayCAD ist egal, was es ist."),
             [_t_mehr(("Rectangle", "Rechteck"), lambda: _exakt(t, Rechteck)),
              _t_mehr(("Circle or line", "Kreis oder Linie"), lambda: _exakt(t, Kreis, Linie))])
    _schritt_pruefen(w, ("Add the pins", "Die Anschlüsse setzen"),
             ("Choose {menu.elektro} > {menu.elektro.vpunkt} and click on the top edge of the body, then "
              "on the bottom edge. The dialog asks for the pin label (type 1, then 2) and the directions a "
              "wire may leave in: North for the top pin, South for the bottom pin. Wires end on pins; a wire "
              "appears by itself when two facing pins line up.",
              "Wähle {menu.elektro} > {menu.elektro.vpunkt} und klicke auf die Oberkante des Körpers, dann "
              "auf die Unterkante. Der Dialog fragt nach der Pin-Bezeichnung (tippe 1, dann 2) und den "
              "Richtungen, in die eine Leitung abgehen darf: Norden beim oberen, Süden beim unteren Pin. "
              "Leitungen enden an Pins; eine Leitung entsteht von selbst, wenn sich zwei zugewandte Pins "
              "treffen."),
             [_t_mehr(("Two pins", "Zwei Pins"), lambda: _exakt(t, Verbindungspunkt), 2),
              _t_ist(("Pin labels 1 and 2", "Pin-Bezeichnungen 1 und 2"), lambda: {"1", "2"} <= pins_mit_namen())],
             ziel=lambda: t._rect_menue("menu.elektro"))
    _schritt_pruefen(w, ("Add the device mask", "Die Gerätemaske setzen"),
             ("Choose {menu.elektro} > {menu.elektro.maske} and place the mask next to the symbol. It holds "
              "the fields Device tag, Manufacturer, Type and Rating (leave them empty: each copy gets its "
              "own later); the reference list fills itself. As device type choose Main device for a part "
              "like a lamp or coil and Auxiliary device for a contact that belongs to a main device with "
              "the same tag.",
              "Wähle {menu.elektro} > {menu.elektro.maske} und setze die Maske neben das Symbol. Sie "
              "enthält die Felder Gerätekennzeichen, Hersteller, Typ und Leistung (lass sie leer: Jede "
              "Kopie bekommt später ihre eigenen); die Verweisliste füllt sich selbst. Wähle als Art des "
              "Geräts Hauptgerät für ein Teil wie Lampe oder Spule und Hilfsgerät für einen Kontakt, der zu "
              "einem Hauptgerät mit demselben Kennzeichen gehört."),
             [_t_mehr(("Device mask", "Gerätemaske"), lambda: _exakt(t, ElektroMaske))],
             ziel=lambda: t._rect_menue("menu.elektro"))
    _schritt_pruefen(w, ("Create the device", "Das Gerät erzeugen"),
             ("Select the symbol, both pins and the mask together. The selection window must also cover "
              "the whole mask text, which sits to the left above the mask's anchor. Choose {menu.elektro} > "
              "{menu.elektro.geraet_erzeugen}, click the base point, name the device and keep the block "
              "folder. A dialog asks for the device type (Main device), then RelayCAD asks for the fields of "
              "this first copy: type H5 as Device tag. The device is a block saved in the block folder.",
              "Wähle Symbol, beide Pins und die Maske zusammen. Das Auswahlfenster muss auch den ganzen "
              "Maskentext abdecken, der links über dem Ankerpunkt der Maske liegt. Wähle {menu.elektro} > "
              "{menu.elektro.geraet_erzeugen}, klicke den Basispunkt, benenne das Gerät und behalte den "
              "Blockordner. Ein Dialog fragt nach der Art des Geräts (Hauptgerät), dann fragt RelayCAD nach "
              "den Feldern dieser ersten Kopie: Tippe H5 als Gerätekennzeichen. Das Gerät ist ein Block, im "
              "Blockordner gespeichert."),
             [_t_mehr(("Device", "Gerät"), lambda: len(_geraeteblocks(t))),
              _t_ist(("Pins inside the device", "Pins im Gerät"), geraete_mit_pins)],
             ziel=lambda: t._rect_menue("menu.elektro"))
    _schritt_pruefen(w, ("Place a second copy", "Eine zweite Kopie setzen"),
             ("Press I, open the block folder and double-click your device, then click a free spot. "
              "RelayCAD asks for the fields again and the pin names: give this copy the tag H6. Every copy "
              "carries its own values while the drawing is shared.",
              "Drücke I, öffne den Blockordner, doppelklicke dein Gerät und klicke auf eine freie Stelle. "
              "RelayCAD fragt erneut nach den Feldern und den Pin-Namen: Gib dieser Kopie das Kennzeichen "
              "H6. Jede Kopie trägt ihre eigenen Werte, die Zeichnung ist gemeinsam."),
             [_t_mehr(("Device copy", "Gerätekopie"), lambda: len(_geraeteblocks(t))),
              _t_ist(("Own tag per copy", "Eigenes Kennzeichen je Kopie"), verschiedene_kennzeichen)],
             ziel=lambda: t._rect_menue("menu.bloecke"))
    _schritt_pruefen(w, ("Main and auxiliary device", "Haupt- und Hilfsgerät"),
             ("Devices with the same tag belong together. Select the copy H6, choose {menu.bloecke} > "
              "{menu.bloecke.attedit}, change its Device tag to H5 and set the device type to Auxiliary "
              "device. Now the main device H5 lists the sheets of its auxiliary parts in the reference list, "
              "and the auxiliary part shows the main device. A device with several contacts is built as "
              "several auxiliary devices, one per contact.",
              "Geräte mit gleichem Kennzeichen gehören zusammen. Wähle die Kopie H6, wähle {menu.bloecke} > "
              "{menu.bloecke.attedit}, ändere ihr Gerätekennzeichen auf H5 und stelle die Art des Geräts auf "
              "Hilfsgerät. Nun zeigt das Hauptgerät H5 die Blätter seiner Hilfsteile in der Verweisliste, "
              "und das Hilfsteil zeigt das Hauptgerät. Ein Gerät mit mehreren Kontakten besteht aus "
              "mehreren Hilfsgeräten, eines je Kontakt."),
             [_t_ist(("H5 as main and auxiliary device", "H5 als Haupt- und Hilfsgerät"), haupt_und_hilfs)],
             ziel=lambda: t._rect_menue("menu.bloecke"))
    _schritt_doku(w, ("The device list", "Die Geräteliste"),
          ("Choose {menu.projekt} > {menu.projekt.doku}, tick {rep.geraete} and press {dlg.doku.erzeugen}. "
           "H5 is in the list once, with its main and auxiliary part together, because it is a device like "
           "any library symbol.",
           "Wähle {menu.projekt} > {menu.projekt.doku}, hake {rep.geraete} an und drücke "
           "{dlg.doku.erzeugen}. H5 steht einmal in der Liste, mit Haupt- und Hilfsteil zusammen, denn es "
           "ist ein Gerät wie jedes Bibliothekssymbol."),
          berichte=("geraete",))
    w.ende(("Your own device", "Dein eigenes Gerät"),
           ("Your symbol works in every list, check and net like a library symbol. Next: single-pole "
            "drawings, the short way to draw a distribution.",
            "Dein Symbol wirkt in jeder Liste, Prüfung und jedem Netz wie ein Bibliothekssymbol. Als "
            "Nächstes: einpolige Darstellung, die kurze Art, eine Verteilung zu zeichnen."), 25)


# ================================================================== 24
@lektion(25, ("single-pole drawings", "Einpolige Darstellung"), ("single-pole drawings and poles",
                                                                  "Einpolige Darstellung und Polzahl"))
def l24(w):
    t = w.t
    w.intro(("Lesson 25: single-pole drawings", "Lektion 25: einpolige Darstellung"),
            ("A distribution board overview draws a three-phase feeder as one line. You place symbols from "
             "the single-pole library, set their number of poles, switch the single-pole mark on and off and "
             "see what the project option for single-pole evaluation does to the lists. About fifteen "
             "minutes.",
             "Eine Verteilungsübersicht zeichnet einen Drehstromabgang als eine Linie. Du setzt Symbole "
             "aus der einpoligen Bibliothek, stellst ihre Polzahl ein, schaltest die einpolige Markierung "
             "ein und aus und siehst, was die Projektoption für die einpolige Auswertung mit den Listen "
             "macht. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Single-pole overview", "Einpolige Übersicht")
    w.blockleiste()
    p = [G(ORDNER_EINPOLIG, "Circuit breaker 1p", "Q31", "C16"),
         G(ORDNER_EINPOLIG, "Motor protection switch 1p", "Q32", "6-10 A"),
         G(ORDNER_EINPOLIG, "Motor 3 phase 1p", "M31", "4 kW")]
    w.geraete(p, (60.0,), 170.0)
    w.info(("The single-pole library", "Die einpolige Bibliothek"),
           ("The folder \"12 Single-pole\" of the symbol bar holds circuit breaker, fuse, motor protection "
            "switch, RCD, motors, transformer and power supply as one-line symbols. One line stands for all "
            "three phases, so the symbols have one pin per side.",
            "Der Ordner \"12 Single-pole\" der Symbolleiste enthält Leitungsschutzschalter, Sicherung, "
            "Motorschutzschalter, FI, Motoren, Transformator und Netzteil als einpolige Symbole. Eine "
            "Linie steht für alle drei Phasen, die Symbole haben also einen Pin je Seite."),
           ziel=lambda: t._rect_mm(*p[0].rahmen(), pad=6))

    def masken_einpolig():
        return [b for b in _geraeteblocks(t) if getattr(b.geraet_maske(), "einpolig", False)]

    def polzahlen():
        return tuple(str(getattr(b.geraet_maske(), "pole", "")) for b in masken_einpolig())

    def tick_wache():
        s = {"n0": None, "aus": False}

        def pruef():
            n = len(masken_einpolig())
            if s["n0"] is None:
                s["n0"] = n
            if n < s["n0"]:
                s["aus"] = True
            return s["aus"] and n >= s["n0"]

        pruef.zuruecksetzen = lambda: s.update(n0=None, aus=False)
        return pruef

    _schritt_pruefen(w, ("Number of poles", "Polzahl"),
             ("The three symbols are marked single-pole, and their mask carries the number of poles above "
              "the device tag. Double-click the motor protection switch (or select it and choose "
              "{menu.bloecke} > {menu.bloecke.attedit}), change Number of poles from 3 to 3+N and press OK. "
              "The new text appears at the symbol.",
              "Die drei Symbole sind als einpolig markiert, und ihre Maske trägt die Polzahl über dem "
              "Gerätekennzeichen. Doppelklicke den Motorschutzschalter (oder wähle ihn und wähle "
              "{menu.bloecke} > {menu.bloecke.attedit}), ändere die Polzahl von 3 auf 3+N und bestätige "
              "mit OK. Der neue Text erscheint am Symbol."),
             [_t_anders(("Number of poles", "Polzahl"), polzahlen)],
             ziel=lambda: t._rect_mm(*p[1].rahmen(), pad=6))
    _schritt_pruefen(w, ("The single-pole mark", "Die einpolige Markierung"),
             ("A symbol marked single-pole is not counted anywhere: not in the device list, parts list, "
              "terminal plan or net. That is how an overview and the detailed drawing of the same device "
              "coexist. Open the dialog of the circuit breaker again, untick Single-pole representation and "
              "press OK: it is a normal device now. Then open it again and tick the box once more.",
              "Ein als einpolig markiertes Symbol wird nirgends gezählt: nicht in Geräteliste, Stückliste, "
              "Klemmenplan oder Netz. So lassen sich Übersicht und Detailzeichnung desselben Geräts "
              "nebeneinander zeichnen. Öffne den Dialog des Leitungsschutzschalters noch einmal, nimm das "
              "Häkchen bei Einpolige Darstellung weg und bestätige mit OK: Es ist jetzt ein normales Gerät. "
              "Öffne ihn dann erneut und setze das Häkchen wieder."),
             [_t_ist(("Untick, then tick again", "Häkchen weg und wieder da"), tick_wache())],
             ziel=lambda: t._rect_mm(*p[0].rahmen(), pad=6))
    w.info(("Count it once", "Einmal zählen"),
           ("Give the single-pole symbol the same device tag as its multi-pole twin, so they match. A device "
            "drawn only single-pole appears in no list: either draw it multi-pole somewhere, or switch on "
            "the project option in the next step.",
            "Gib dem einpoligen Symbol dasselbe Gerätekennzeichen wie seinem mehrpoligen Zwilling, damit sie "
            "zusammenpassen. Ein nur einpolig gezeichnetes Gerät erscheint in keiner Liste: Zeichne es "
            "irgendwo mehrpolig oder schalte im nächsten Schritt die Projektoption ein."))
    _schritt_doku(w, ("Evaluate single-pole symbols too", "Einpolige Symbole mitauswerten"),
          ("Choose {menu.projekt} > {menu.projekt.doku}, tick {rep.geraete} and "
           "{menu.projekt.einpolig_mit}, then press {dlg.doku.erzeugen}. Now single-pole symbols are "
           "counted, numbered and checked like normal ones: Q31, Q32 and M31 are in the device list.",
           "Wähle {menu.projekt} > {menu.projekt.doku}, hake {rep.geraete} und "
           "{menu.projekt.einpolig_mit} an und drücke dann {dlg.doku.erzeugen}. Jetzt werden einpolige "
           "Symbole wie normale gezählt, nummeriert und geprüft: Q31, Q32 und M31 stehen in der "
           "Geräteliste."),
          berichte=("geraete",), einpolig=True)
    _schritt_doku(w, ("Switch the option off again", "Die Option wieder ausschalten"),
          ("Open {menu.projekt} > {menu.projekt.doku} once more, untick {menu.projekt.einpolig_mit} and "
           "press {dlg.doku.erzeugen}. The single-pole symbols drop out of the lists again. Use the option "
           "only for a project whose single-pole drawing is the only place a device is drawn.",
           "Öffne {menu.projekt} > {menu.projekt.doku} noch einmal, nimm das Häkchen bei "
           "{menu.projekt.einpolig_mit} weg und drücke {dlg.doku.erzeugen}. Die einpoligen Symbole fallen "
           "wieder aus den Listen. Nutze die Option nur für ein Projekt, dessen einpolige Zeichnung die "
           "einzige Stelle ist, an der ein Gerät gezeichnet wird."),
          berichte=("geraete",), einpolig=False)
    w.ende(("Single-pole done", "Einpolig geschafft"),
           ("You placed single-pole symbols, set their poles, switched the mark and used the project "
            "option. Next: function texts, terminal bridges and protective earth.",
            "Du hast einpolige Symbole gesetzt, ihre Polzahl eingestellt, die Markierung umgeschaltet und "
            "die Projektoption genutzt. Als Nächstes: Funktionstexte, Klemmenbrücken und Schutzleiter."), 26)


# ================================================================== 25
@lektion(26, ("function texts, free wires and PE", "Funktionstexte, freie Leitungen und PE"),
         ("function texts, terminals, free wires and PE",
          "Funktionstexte, Klemmen, freie Leitungen und PE"))
def l25(w):
    t = w.t
    a = t.app
    dy = w.dy
    w.intro(("Lesson 26: function texts, free wires and PE",
             "Lektion 26: Funktionstexte, freie Leitungen und PE"),
            ("Five small tools that make a drawing read well: a function text, terminal bridges, "
             "protective earth drawn dashed, free wires and the little jumps where wires cross. Every "
             "step checks what you drew. About fifteen minutes.",
             "Fünf kleine Werkzeuge, die eine Zeichnung lesbar machen: ein Funktionstext, "
             "Klemmenbrücken, gestrichelt gezeichneter Schutzleiter, freie Leitungen und die kleinen "
             "Sprünge, wo sich Leitungen kreuzen. Jeder Schritt prüft, was du gezeichnet hast. Etwa "
             "fünfzehn Minuten."))
    w.projekt()
    w.blatt("Texts, bridges and PE", "Texte, Brücken und PE")
    w.reiter("elektro",
             ("Click the {tb.ws.elektro} tab. The {menu.elektro} menu with every tool of this lesson "
              "belongs to it.",
              "Klicke den Reiter {tb.ws.elektro}. Das Menü {menu.elektro} mit allen Werkzeugen dieser "
              "Lektion gehört dazu."))

    def ansicht():
        _k_ansicht(a, 20.0, 90.0 + dy, 200.0, 175.0 + dy)

    # ---- 1 terminals
    _k_zaehl(w, ("Place three terminals", "Drei Klemmen setzen"),
             ("Choose {menu.elektro} > {menu.elektro.klemme} and click three times in a row inside the "
              "marked area, 10 mm apart. In the dialog give the first terminal the strip X3 and the number "
              "1; RelayCAD counts the number up for the next click. All three need the same strip, or "
              "they cannot form a bridge later.",
              "Wähle {menu.elektro} > {menu.elektro.klemme} und klicke dreimal nebeneinander in den "
              "markierten Bereich, je 10 mm Abstand. Gib im Dialog der ersten Klemme die Leiste X3 und die "
              "Nummer 1; RelayCAD zählt die Nummer für den nächsten Klick hoch. Alle drei brauchen "
              "dieselbe Leiste, sonst bilden sie später keine Brücke."),
             lambda: _k_n(t, Klemme), mehr=3, extra=ansicht,
             ziel=lambda: t._rect_mm(35, 143 + dy, 65, 157 + dy, pad=6))

    # ---- 2 function text
    def mit_funktion():
        return any(z.get("funktion") for z in _k_klemmenplan(t))

    def hinweis_ftext():
        n = sum(1 for e in t._liste() if isinstance(e, Text) and getattr(e, "layer", None) == FTEXT_LAYER)
        if n and not mit_funktion():
            return _x("The text is there, but no terminal takes it yet. A function text applies to what "
                      "lies to its right (or directly under it), so click at or left of the first "
                      "terminal.",
                      "Der Text ist da, aber noch keine Klemme übernimmt ihn. Ein Funktionstext gilt für "
                      "das, was rechts von ihm (oder direkt darunter) liegt; klicke also auf Höhe der "
                      "ersten Klemme oder links davon.")
        return ""

    _k_pruef(w, ("A function text", "Ein Funktionstext"),
             ("Choose {menu.elektro} > {menu.elektro.ftext}, click above the first terminal and write "
              "what the group does, for example Conveyor. The text goes on its own layer F-Text. Every "
              "device and terminal to its right on the same sheet takes it as its Function in the device "
              "list and the terminal plan; the nearest text wins.",
              "Wähle {menu.elektro} > {menu.elektro.ftext}, klicke über die erste Klemme und schreibe, "
              "was die Gruppe tut, zum Beispiel Förderband. Der Text liegt auf der eigenen Ebene F-Text. "
              "Jedes Gerät und jede Klemme rechts davon auf demselben Blatt übernimmt ihn als Funktion in "
              "Geräteliste und Klemmenplan; der nächste Text gewinnt."),
             mit_funktion, hinweis=hinweis_ftext,
             ziel=lambda: t._rect_mm(28, 156 + dy, 70, 166 + dy, pad=4))

    # ---- 3 bridge
    def bruecke():
        return any(z.get("_bruecke") for z in _k_klemmenplan(t))

    _k_pruef(w, ("Join two terminals with a bridge", "Zwei Klemmen mit einer Brücke verbinden"),
             ("Choose {menu.elektro} > {menu.elektro.leitung} and draw a wire from the top connection of "
              "the first terminal to the top connection of the second. Terminals of one strip that you "
              "wire together on the same side count as a bridge.",
              "Wähle {menu.elektro} > {menu.elektro.leitung} und ziehe eine Leitung vom oberen Anschluss "
              "der ersten Klemme zum oberen Anschluss der zweiten. Klemmen einer Leiste, die du auf "
              "derselben Seite zusammenverdrahtest, zählen als Brücke."),
             bruecke,
             hinweis=lambda: (_x("No bridge found yet. Both ends must sit on terminals of the same strip, "
                                 "on the same side (both top or both bottom).",
                                 "Noch keine Brücke gefunden. Beide Enden müssen an Klemmen derselben "
                                 "Leiste liegen, auf derselben Seite (beide oben oder beide unten).")
                              if t._anzahl_leitungen() else ""),
             ziel=lambda: t._rect_mm(35, 143 + dy, 65, 157 + dy, pad=6))
    w.bericht(["klemmen"], ("See it in the terminal plan", "Im Klemmenplan ansehen"),
              ("the Function column shows your text, the Bridge column a line with dots",
               "die Spalte Funktion zeigt deinen Text, die Spalte Brücke eine Linie mit Punkten"))

    # ---- 4 PE
    def pe_strich():
        return any(isinstance(e, Leitung) and e.auto and e.linientyp == PE_LINIENTYP for e in t._liste())

    _k_pruef(w, ("Protective earth is dashed", "Schutzleiter ist gestrichelt"),
             ("Place two more terminals one above the other, 15 mm apart, inside the marked area: strip X4, "
              "the upper one with the number PE, the lower one with 1. Their connections line up, so the "
              "wire between them appears by itself, and because the net carries the label PE it is "
              "drawn dashed (PEN would be dash-dot). Case does not matter, and no setting is needed.",
              "Setze zwei weitere Klemmen übereinander, 15 mm Abstand, in den markierten Bereich: Leiste "
              "X4, die obere mit der Nummer PE, die untere mit 1. Ihre Anschlüsse fluchten, die Leitung "
              "dazwischen entsteht also von selbst, und weil das Netz die Bezeichnung PE trägt, wird sie "
              "gestrichelt gezeichnet (PEN wäre strichpunktiert). Groß- und Kleinschreibung ist egal, "
              "eine Einstellung gibt es nicht."),
             pe_strich,
             ziel=lambda: t._rect_mm(94, 128 + dy, 106, 156 + dy, pad=4))

    # ---- 5 free wires and wire jumps
    def spruenge_an():
        try:
            return bool(a.spruenge_var.get())
        except Exception:
            return True

    _k_pruef(w, ("Switch wire jumps on", "Leitungssprünge einschalten"),
             ("Open the {menu.elektro} menu and tick {menu.elektro.spruenge}. With it on, a small arc is "
              "drawn where two wires cross without being connected. The setting is remembered by the "
              "program.",
              "Öffne das Menü {menu.elektro} und hake {menu.elektro.spruenge} an. Eingeschaltet wird dort "
              "ein kleiner Bogen gezeichnet, wo sich zwei Leitungen kreuzen, ohne verbunden zu sein. Das "
              "Programm merkt sich die Einstellung."),
             spruenge_an, nur_wenn=lambda: not spruenge_an(),
             ziel=lambda: t._rect_menue("menu.elektro"))

    def waagrecht():
        return sum(1 for e in t._liste() if isinstance(e, Leitung) and not e.auto
                   and abs(e.y1 - e.y2) < 0.01 and abs(e.x1 - e.x2) >= 15.0)

    def senkrecht():
        return sum(1 for e in t._liste() if isinstance(e, Leitung) and not e.auto
                   and abs(e.x1 - e.x2) < 0.01 and abs(e.y1 - e.y2) >= 15.0)

    z = {}
    _k_pruef(w, ("Draw a free wire", "Eine freie Leitung zeichnen"),
             ("Choose {menu.elektro} > {menu.elektro.leitung_frei}. Unlike the normal wire it needs no "
              "connection points: click a start point and an end point on the grid, here a horizontal wire "
              "of about 40 mm in the marked area, then press Esc to end the chain. Every click after the "
              "first draws a straight wire from the previous point.",
              "Wähle {menu.elektro} > {menu.elektro.leitung_frei}. Anders als die normale Leitung braucht "
              "sie keine Anschlusspunkte: Klicke einen Start- und einen Endpunkt am Raster, hier eine "
              "waagrechte Leitung von etwa 40 mm im markierten Bereich, und drücke dann Esc, um den "
              "Linienzug zu beenden. Jeder Klick nach dem ersten zeichnet eine gerade Leitung vom "
              "vorigen Punkt."),
             lambda: waagrecht() > z.get("h", 0), vorher=lambda: z.update(h=waagrecht(), v=senkrecht()),
             ziel=lambda: t._rect_mm(148, 105 + dy, 192, 115 + dy, pad=4))

    def sprung():
        return any(isinstance(e, Leitung) and e.spruenge for e in t._liste())

    _k_pruef(w, ("Cross it: a wire jump appears", "Kreuzen: ein Leitungssprung entsteht"),
             ("Draw a second free wire straight across the first one, from below to above, so that the "
              "two cross in the middle and neither ends on the other. Where they cross without a "
              "junction dot, the horizontal wire gets a small arc: they are not connected. A junction dot "
              "at a crossing would mean connected.",
              "Zeichne eine zweite freie Leitung quer über die erste, von unten nach oben, sodass sich "
              "beide in der Mitte kreuzen und keine auf der anderen endet. Wo sie sich ohne "
              "Verbindungspunkt kreuzen, bekommt die waagrechte Leitung einen kleinen Bogen: Sie sind "
              "nicht verbunden. Ein Punkt an der Kreuzung bedeutete verbunden."),
             sprung,
             hinweis=lambda: (_x("The second wire is there, but no arc yet. It has to cross the first wire "
                                 "inside its length, not touch its end.",
                                 "Die zweite Leitung ist da, aber noch kein Bogen. Sie muss die erste "
                                 "innerhalb ihrer Länge kreuzen, nicht an ihrem Ende berühren.")
                              if senkrecht() > z.get("v", 0) else ""),
             ziel=lambda: t._rect_mm(160, 92 + dy, 180, 128 + dy, pad=4))
    _k_pruef(w, ("Switch the jumps off", "Die Sprünge ausschalten"),
             ("Untick {menu.elektro.spruenge} in the {menu.elektro} menu. The arc disappears and the two "
              "wires simply cross, as in drawings that avoid jumps.",
              "Nimm den Haken bei {menu.elektro.spruenge} im Menü {menu.elektro} weg. Der Bogen "
              "verschwindet, die beiden Leitungen kreuzen sich einfach, wie in Zeichnungen ohne "
              "Sprünge."),
             lambda: not spruenge_an(), ziel=lambda: t._rect_menue("menu.elektro"))
    _k_pruef(w, ("Switch them back on", "Wieder einschalten"),
             ("Tick {menu.elektro.spruenge} again. The jumps are the default and make a crowded sheet "
              "easier to read.",
              "Hake {menu.elektro.spruenge} wieder an. Die Sprünge sind die Voreinstellung und machen "
              "ein volles Blatt leichter lesbar."),
             spruenge_an, ziel=lambda: t._rect_menue("menu.elektro"))
    w.ende(("Small things, big difference", "Kleinigkeiten, große Wirkung"),
           ("Next: moving drawings in and out of RelayCAD.",
            "Als Nächstes: Zeichnungen in RelayCAD hinein- und herausbringen."), 27)


# ================================================================== 26
@lektion(27, ("import and export", "Import und Export"), ("files, import, export and backups",
                                                          "Dateien, Import, Export und Sicherungen"))
def l26(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 27: files, import and export", "Lektion 27: Dateien, Import und Export"),
            ("Every item of the File menu in one go: export the project, open a new drawing, import and "
             "export DXF, save with a backup, set autosave, print, close a tab and open the file again. "
             "Every step checks the result. About fifteen minutes.",
             "Jeder Eintrag des Datei-Menüs in einem Zug: das Projekt exportieren, eine neue Zeichnung "
             "öffnen, DXF importieren und exportieren, mit Sicherung speichern, Autosave einstellen, "
             "drucken, einen Reiter schließen und die Datei wieder öffnen. Jeder Schritt prüft das "
             "Ergebnis. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Import and export", "Import und Export")
    z = {}

    def docs():
        return len(getattr(a, "_dokumente", ()))

    def pfad():
        p = getattr(a, "_datei_pfad", None)
        return os.path.abspath(p) if p else None

    # ---- 1 export the whole project
    def projekt_export():
        p = a.projekt
        if p is None:
            return False
        try:
            return any(f.lower().endswith((".dxf", ".dwg")) and
                       os.path.getmtime(os.path.join(p.ordner, f)) >= z.get("t0", 0.0)
                       for f in os.listdir(p.ordner))
        except OSError:
            return False

    _k_pruef(w, ("Export the whole project", "Das ganze Projekt exportieren"),
             ("While your project is open, choose {menu.projekt} > {menu.datei.export_projekt}. It puts "
              "every sheet side by side in one DXF or DWG file, four per row, as printing would show them. "
              "Keep the suggested folder (the project folder) and name, and pick DXF as the file type. "
              "Checked: a new DXF or DWG file in the project folder.",
              "Wähle bei geöffnetem Projekt {menu.projekt} > {menu.datei.export_projekt}. Es legt jedes "
              "Blatt nebeneinander in eine DXF- oder DWG-Datei, vier je Reihe, wie der Druck sie zeigt. "
              "Behalte den vorgeschlagenen Ordner (den Projektordner) und Namen und wähle DXF als "
              "Dateityp. Geprüft wird: eine neue DXF- oder DWG-Datei im Projektordner."),
             projekt_export, vorher=lambda: z.update(t0=time.time()),
             ziel=lambda: t._rect_menue("menu.projekt"))

    # ---- 2 File > New
    _k_pruef(w, ("New: a second drawing", "Neu: eine zweite Zeichnung"),
             ("Choose {menu.datei} > {menu.datei.neu}. Your project stays open in its own tab and an empty "
              "single drawing opens in a new tab beside it; a tab bar appears above the drawing.",
              "Wähle {menu.datei} > {menu.datei.neu}. Dein Projekt bleibt in seinem Reiter offen und eine "
              "leere Einzelzeichnung öffnet sich in einem neuen Reiter daneben; über der Zeichnung "
              "erscheint eine Reiterleiste."),
             lambda: docs() > z.get("d0", 0) and a.projekt is None,
             vorher=lambda: z.update(d0=docs()), ziel=lambda: t._rect_menue("menu.datei"))
    _k_zaehl(w, ("Draw something to export", "Etwas zum Exportieren zeichnen"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.rechteck} and draw a rectangle.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.rechteck} und zeichne ein Rechteck."),
             lambda: _k_n(t, Rechteck), ziel=lambda: t._rect_menue("menu.einfuegen"))

    # ---- 3 export and import a DXF
    def exportiert():
        p = getattr(a, "_export_ziel", None)
        try:
            return bool(p) and os.path.isfile(p) and os.path.getmtime(p) >= z.get("t1", 0.0)
        except OSError:
            return False

    _k_pruef(w, ("Export the drawing", "Die Zeichnung exportieren"),
             ("Choose {menu.datei} > {menu.datei.export}. It writes the open drawing as DXF, DWG or SVG: from "
              "the model area the model, from a layout the sheet with frame and viewports. Pick the type "
              "DXF, a name and a folder you can find again.",
              "Wähle {menu.datei} > {menu.datei.export}. Es schreibt die offene Zeichnung als DXF, DWG "
              "oder SVG: aus dem Modellbereich das Modell, aus einem Layout das Blatt mit Rahmen und "
              "Ansichtsfenstern. Wähle den Typ DXF, einen Namen und einen Ordner, den du wiederfindest."),
             exportiert, vorher=lambda: z.update(t1=time.time()), ziel=lambda: t._rect_menue("menu.datei"))
    def svg_da():
        p = getattr(a, "_svg_ziel", None)
        try:
            return bool(p) and os.path.getmtime(p) >= z.get("t2", 1e18)
        except OSError:
            return False

    _k_pruef(w, ("A picture for web and documents", "Ein Bild für Web und Dokumente"),
             ("Choose {menu.datei} > {menu.datei.export} again and pick the type SVG. It writes the sheet as "
              "a vector picture that browsers and word processors show sharp at any size. The project export "
              "offers SVG too, one file per sheet.",
              "Wähle erneut {menu.datei} > {menu.datei.export} und den Typ SVG. Es schreibt das Blatt als "
              "Vektorbild, das Browser und Textprogramme in jeder Größe scharf zeigen. Der Projektexport "
              "bietet SVG ebenfalls an, eine Datei je Blatt."),
             svg_da, vorher=lambda: z.update(t2=time.time() - 1.0), ziel=lambda: t._rect_menue("menu.datei"))
    _k_pruef(w, ("Import it again", "Wieder importieren"),
             ("Choose {menu.datei} > {menu.datei.import} and pick the DXF you just wrote. DXF, DWG, PDF and "
              "images are recognised by the extension. The drawing is not empty, so RelayCAD asks how to "
              "open the file: choose {dlg.importziel.einfuegen}. (A PDF is read as vector lines, one page "
              "at a time, with a scale factor where 1 is paper size; an image is stored inside the "
              "drawing.)",
              "Wähle {menu.datei} > {menu.datei.import} und wähle das eben geschriebene DXF. DXF, DWG, "
              "PDF und Bilder erkennt das Programm an der Endung. Die Zeichnung ist nicht leer, daher "
              "fragt RelayCAD, wie die Datei geöffnet werden soll: Wähle {dlg.importziel.einfuegen}. (Ein "
              "PDF wird als Vektorlinien gelesen, eine Seite nach der anderen, mit einem "
              "Maßstabsfaktor, wobei 1 Papiergröße ist; ein Bild wird in der Zeichnung gespeichert.)"),
             lambda: len(t._liste()) > z.get("e0", 0) or docs() > z.get("d1", 0),
             vorher=lambda: z.update(e0=len(t._liste()), d1=docs()), ziel=lambda: t._rect_menue("menu.datei"))

    # ---- 4 save as, keep backup, save
    _k_pruef(w, ("Keep a backup file", "Eine Sicherungsdatei behalten"),
             ("Make sure {menu.datei.bak} in the File menu is ticked. It is on by default; every save then "
              "keeps the previous version next to the file as filename.bak.",
              "Stelle sicher, dass {menu.datei.bak} im Datei-Menü angehakt ist. Es ist standardmäßig an; "
              "jedes Speichern behält dann die vorige Fassung neben der Datei als Dateiname.bak."),
             lambda: bool(a.bak_var.get()), nur_wenn=lambda: not a.bak_var.get(),
             ziel=lambda: t._rect_menue("menu.datei"))

    def gespeichert():
        p = pfad()
        if p and os.path.isfile(p) and a.projekt is None:
            z["datei"] = p
            return True
        return False

    _k_pruef(w, ("Save as", "Speichern unter"),
             ("Choose {menu.datei} > {menu.datei.speichern_unter} and save the drawing as a RelayCAD file "
              "(.cadjson) in a folder you can find again. A project saves its sheets itself, which is why "
              "this works in the new single drawing.",
              "Wähle {menu.datei} > {menu.datei.speichern_unter} und speichere die Zeichnung als "
              "RelayCAD-Datei (.cadjson) in einem Ordner, den du wiederfindest. Ein Projekt speichert "
              "seine Blätter selbst, deshalb geht das in der neuen Einzelzeichnung."),
             gespeichert, ziel=lambda: t._rect_menue("menu.datei"))
    _k_zaehl(w, ("Change the drawing", "Die Zeichnung ändern"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.kreis} and draw a circle. The drawing now has "
              "unsaved changes.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.kreis} und zeichne einen Kreis. Die Zeichnung hat "
              "jetzt ungespeicherte Änderungen."),
             lambda: _k_n(t, Kreis), ziel=lambda: t._rect_menue("menu.einfuegen"))

    def mit_bak():
        p = pfad()
        try:
            return bool(p) and (not a._dirty) and os.path.getmtime(p + ".bak") >= z.get("t2", 0.0)
        except OSError:
            return False

    _k_pruef(w, ("Save: the backup appears", "Speichern: die Sicherung entsteht"),
             ("Choose {menu.datei} > {menu.datei.speichern}. The file is written and the previous "
              "version is kept next to it as filename.bak, one generation. To get it back, copy the .bak "
              "file and remove the .bak from its name. Checked: a fresh .bak next to the file and no "
              "unsaved changes.",
              "Wähle {menu.datei} > {menu.datei.speichern}. Die Datei wird geschrieben und die vorige "
              "Fassung bleibt daneben als Dateiname.bak erhalten, eine Generation. Um sie zurückzuholen, "
              "kopiere die .bak-Datei und entferne das .bak aus dem Namen. Geprüft wird: eine frische "
              ".bak neben der Datei und keine ungespeicherten Änderungen."),
             mit_bak, vorher=lambda: z.update(t2=time.time()), ziel=lambda: t._rect_menue("menu.datei"))

    # ---- 5 autosave
    def autosave_min():
        try:
            from relaycad.common.config import lade_konfiguration
            return lade_konfiguration().get("autosave_min")
        except Exception:
            return None

    _k_pruef(w, ("Set the autosave interval", "Das Autosave-Intervall einstellen"),
             ("Choose {menu.datei} > {menu.datei.autosave} and enter a number of minutes different from the "
              "one shown (0 switches it off). Every 30 seconds RelayCAD checks for unsaved changes and, "
              "once the interval has passed, writes a copy into its own folder, never over your file. After "
              "a crash it offers that copy at the next start.",
              "Wähle {menu.datei} > {menu.datei.autosave} und gib eine Minutenzahl ein, die sich von der "
              "angezeigten unterscheidet (0 schaltet es aus). Alle 30 Sekunden prüft RelayCAD auf "
              "ungespeicherte Änderungen und schreibt nach Ablauf des Intervalls eine Kopie in seinen "
              "eigenen Ordner, nie über deine Datei. Nach einem Absturz bietet es diese Kopie beim "
              "nächsten Start an."),
             lambda: autosave_min() != z.get("a0"), vorher=lambda: z.update(a0=autosave_min()),
             ziel=lambda: t._rect_menue("menu.datei"))

    # ---- 6 print
    def pdf_neu():
        try:
            return any(os.path.getmtime(f) >= z.get("t3", 0.0)
                       for f in glob.glob(os.path.join(tempfile.gettempdir(), "relaycad_*.pdf")))
        except OSError:
            return False

    _k_pruef(w, ("Print or preview", "Drucken oder Vorschau"),
             ("Choose {menu.datei} > {menu.datei.drucken}. The window asks what to print (the model or "
              "a layout), the paper format, black and white or colour, and whether to add a frame. Then "
              "{dlg.druck.pdf} writes a PDF, {dlg.druck.drucken} sends it to the printer, and "
              "{dlg.druck.vorschau} opens it in your PDF viewer. Press {dlg.druck.vorschau}. Checked: a "
              "new preview PDF in the temporary folder.",
              "Wähle {menu.datei} > {menu.datei.drucken}. Das Fenster fragt, was gedruckt wird (das Modell "
              "oder ein Layout), das Papierformat, Schwarzweiß oder Farbe und ob ein Rahmen dazukommt. "
              "Dann schreibt {dlg.druck.pdf} ein PDF, {dlg.druck.drucken} schickt es an den Drucker und "
              "{dlg.druck.vorschau} öffnet es in deinem PDF-Programm. Drücke {dlg.druck.vorschau}. "
              "Geprüft wird: ein neues Vorschau-PDF im temporären Ordner."),
             pdf_neu, vorher=lambda: z.update(t3=time.time()), ziel=lambda: t._rect_menue("menu.datei"))

    # ---- 7 close the tab, open the file again
    _k_pruef(w, ("Close the tab", "Den Reiter schließen"),
             ("Choose {menu.datei} > {menu.datei.tab_schliessen}. The drawing is saved, so nothing is "
              "asked. Your project's tab comes to the front again.",
              "Wähle {menu.datei} > {menu.datei.tab_schliessen}. Die Zeichnung ist gespeichert, es wird "
              "also nichts gefragt. Der Reiter deines Projekts kommt wieder nach vorn."),
             lambda: docs() < z.get("d2", 99), vorher=lambda: z.update(d2=docs()),
             ziel=lambda: t._rect_menue("menu.datei"))
    _k_pruef(w, ("Open the file again", "Die Datei wieder öffnen"),
             ("Choose {menu.datei} > {menu.datei.oeffnen} and pick the file you saved. It opens in a "
              "tab of its own, with your rectangle and circle.",
              "Wähle {menu.datei} > {menu.datei.oeffnen} und wähle die Datei, die du gespeichert hast. "
              "Sie öffnet sich in einem eigenen Reiter, mit Rechteck und Kreis."),
             lambda: bool(z.get("datei")) and pfad() == z["datei"], ziel=lambda: t._rect_menue("menu.datei"))
    _k_pruef(w, ("Back to the project", "Zurück zum Projekt"),
             ("Close this tab too with {menu.datei} > {menu.datei.tab_schliessen}, so you are back in "
              "your project.",
              "Schließe auch diesen Reiter mit {menu.datei} > {menu.datei.tab_schliessen}, damit du wieder "
              "in deinem Projekt bist."),
             lambda: a.projekt is not None, ziel=lambda: t._rect_menue("menu.datei"))
    w.ende(("Files in and out", "Dateien hinein und heraus"),
           ("Next: your own title block, so every sheet carries your company's frame.",
            "Als Nächstes: dein eigener Schriftkopf, damit jedes Blatt den Rahmen deiner Firma trägt."), 28)


# ================================================================== 27
@lektion(28, ("title block templates", "Schriftkopf-Vorlagen"), ("title blocks, templates and backgrounds",
                                                                   "Schriftköpfe, Vorlagen und Hintergründe"))
def l27(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 28: title block templates", "Lektion 28: Schriftkopf-Vorlagen"),
            ("Every company has its own frame and title block. You place the frame alone and with a "
             "template, build your own template from an existing one, see its company field fill itself "
             "from the project data, and change the colours of the drawing area. Every step checks the "
             "result. About twenty minutes.",
             "Jede Firma hat ihren eigenen Rahmen und Schriftkopf. Du setzt den Rahmen allein und mit "
             "einer Vorlage, baust aus einer vorhandenen eine eigene Vorlage, siehst, wie sich ihr "
             "Firmenfeld aus den Projektdaten füllt, und änderst die Farben der Zeichenfläche. Jeder "
             "Schritt prüft das Ergebnis. Etwa zwanzig Minuten."))
    w.projekt()
    w.blatt("Title block", "Schriftkopf")
    z = {}

    def kopf():
        return [e for e in a.layout_elemente if TB.is_title_block(e)]

    def rahmen_da():
        try:
            b, h = ZEICHNUNGSFORMATE[a.layout_format]
            _aussen, innen = TB.frame_rects(b, h)
            return any(isinstance(e, Rechteck) and all(abs(p - q) < 1e-6 for p, q in
                                                       zip((e.x1, e.y1, e.x2, e.y2), innen))
                       for e in a.layout_elemente)
        except Exception:
            return False

    # ---- 1 frame only, 2 frame with a template, 3 the fields
    _k_pruef(w, ("Frame only", "Nur der Rahmen"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.rahmen}. The dialog lists the title block "
              "templates. Pick {dlg.tb.ohne}: you get the sheet margin (5 mm all round, 20 mm at the left "
              "from A3 up, on A4 a 15 mm top margin for punching) without a title block. An existing "
              "title block on the sheet is replaced.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.rahmen}. Der Dialog listet die "
              "Schriftkopf-Vorlagen. Wähle {dlg.tb.ohne}: Du bekommst den Blattrand (5 mm ringsum, ab A3 "
              "20 mm links, bei A4 oben 15 mm zum Lochen) ohne Schriftkopf. Ein vorhandener Schriftkopf "
              "des Blatts wird ersetzt."),
             lambda: rahmen_da() and not kopf(), nur_wenn=lambda: not (rahmen_da() and not kopf()),
             ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_pruef(w, ("Frame with a title block", "Rahmen mit Schriftkopf"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.rahmen} again and pick a template of your "
              "paper format. The title block lands in the lower right corner and replaces the old one; "
              "the paper format follows the layout format. The fields PAGE, PAGES, SHEET, PROJECT, DATE, "
              "SCALE and FORMAT fill themselves in.",
              "Wähle noch einmal {menu.einfuegen} > {menu.einfuegen.rahmen} und wähle eine Vorlage deines "
              "Papierformats. Der Schriftkopf landet unten rechts und ersetzt den alten; das "
              "Papierformat folgt dem Layoutformat. Die Felder PAGE, PAGES, SHEET, PROJECT, DATE, SCALE "
              "und FORMAT füllen sich selbst."),
             lambda: bool(kopf()), ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_pruef(w, ("Which fields fill themselves?", "Welche Felder füllen sich selbst?"),
             ("Choose Help > {menu.hilfe.felder}. A window lists every field of the title block on this "
              "sheet and whether RelayCAD fills it in. The ones marked as not automatic you type by "
              "hand; your own templates should use the automatic names. The window leaves no trace in the "
              "program, so press Done when you have read it.",
              "Wähle Hilfe > {menu.hilfe.felder}. Ein Fenster listet jedes Feld des Schriftkopfs dieses "
              "Blatts und ob RelayCAD es ausfüllt. Die als nicht automatisch markierten tippst du von "
              "Hand; deine eigenen Vorlagen sollten die automatischen Namen verwenden. Das Fenster "
              "hinterlässt keine Spur im Programm, drücke also Fertig, wenn du es gelesen hast."),
             None, knoepfe=_k_fertig(), ziel=lambda: t._rect_menue("menu.hilfe"))

    # ---- 4 open an existing template, 5 add a field, 6 save as template, 7 back
    def ordner_geoeffnet():
        p = getattr(a, "_datei_pfad", None)
        if not p:
            return False
        return os.path.normcase(os.path.dirname(os.path.abspath(p))) == \
            os.path.normcase(os.path.abspath(TB.program_folder()))

    _k_pruef(w, ("Open a template as a drawing", "Eine Vorlage als Zeichnung öffnen"),
             ("A template is an ordinary drawing, so the easiest start is a copy of one that exists. "
              "Choose {menu.datei} > {menu.datei.oeffnen}, go to the title_blocks folder in the RelayCAD "
              "program folder and open one A4 template (the file name ends in _en or _de). It opens in a "
              "new tab. Its origin, the point 0,0, is the lower right corner of the frame.",
              "Eine Vorlage ist eine gewöhnliche Zeichnung, am einfachsten beginnst du also mit der Kopie "
              "einer vorhandenen. Wähle {menu.datei} > {menu.datei.oeffnen}, gehe in den Ordner "
              "title_blocks im RelayCAD-Programmordner und öffne eine A4-Vorlage (der Dateiname endet auf "
              "_en oder _de). Sie öffnet sich in einem neuen Reiter. Ihr Ursprung, der Punkt 0,0, ist die "
              "untere rechte Ecke des Rahmens."),
             ordner_geoeffnet, ziel=lambda: t._rect_menue("menu.datei"))

    def firmenfelder():
        return sum(1 for e in t._liste() if isinstance(e, AttributDefinition)
                   and norm_tag(e.tag) in _K_FIRMA)

    _k_zaehl(w, ("Add a field named like an automatic one", "Ein Feld mit automatischem Namen hinzufügen"),
             ("Choose {menu.bloecke} > {menu.bloecke.attdef}, give the tag COMPANY and place the field in "
              "the title block, in an empty spot. A field whose tag is one of the automatic names is "
              "filled in from the project data; COMPANY comes from the field {dlg.pe.f.firma} of the "
              "project properties.",
              "Wähle {menu.bloecke} > {menu.bloecke.attdef}, gib die Kennung COMPANY ein und setze das "
              "Feld an eine freie Stelle im Schriftkopf. Ein Feld, dessen Kennung einer der automatischen "
              "Namen ist, wird aus den Projektdaten gefüllt; COMPANY kommt aus dem Feld {dlg.pe.f.firma} "
              "der Projekteigenschaften."),
             firmenfelder, ziel=lambda: t._rect_menue("menu.bloecke"))

    def neue_vorlage():
        try:
            ordner = TB.program_folder()
            neu = [f for f in os.listdir(ordner) if f.lower().endswith(".cadjson")
                   and os.path.getmtime(os.path.join(ordner, f)) >= z.get("t0", 0.0)]
        except OSError:
            return False
        if neu:
            z["neu"] = sorted(neu)[0]
        return bool(neu)

    _k_pruef(w, ("Save it as a template", "Als Vorlage speichern"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.schriftkopf_speichern}. The folder offered is the "
              "title_blocks folder; give the file a new name, for example My company, and save. Do not "
              "use Save here: that would overwrite the original template. Checked: a new file in the "
              "title_blocks folder.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.schriftkopf_speichern}. Angeboten wird der Ordner "
              "title_blocks; gib der Datei einen neuen Namen, zum Beispiel Meine Firma, und speichere. "
              "Nimm hier nicht Speichern: Das würde die Originalvorlage überschreiben. Geprüft wird: "
              "eine neue Datei im Ordner title_blocks."),
             neue_vorlage, vorher=lambda: z.update(t0=time.time()), ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_pruef(w, ("Back to your sheet", "Zurück zu deinem Blatt"),
             ("Click the tab of your project sheet in the tab bar above the drawing. The template tab can "
              "stay open; close it later and answer No if it asks to save.",
              "Klicke in der Reiterleiste über der Zeichnung auf den Reiter deines Projektblatts. Der "
              "Vorlagen-Reiter darf offen bleiben; schließe ihn später und antworte Nein, wenn er "
              "nach dem Speichern fragt."),
             lambda: a.projekt is not None)

    # ---- 8 use the template, 9 project data fills it
    def eigener_kopf():
        n = z.get("neu")
        if not n:
            return False
        name = os.path.splitext(n)[0]
        return any(str(e.block_name) == TB.PREFIX + name for e in kopf())

    _k_pruef(w, ("Use your template", "Deine Vorlage verwenden"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.rahmen} and pick the template you just saved. "
              "Your title block replaces the one on the sheet. Templates in a title_blocks folder inside "
              "the project folder show up in the list as well, for one project only.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.rahmen} und wähle die eben gespeicherte Vorlage. "
              "Dein Schriftkopf ersetzt den auf dem Blatt. Vorlagen in einem Ordner title_blocks im "
              "Projektordner erscheinen ebenfalls in der Liste, nur für dieses eine Projekt."),
             eigener_kopf, ziel=lambda: t._rect_menue("menu.einfuegen"))

    def firma_im_kopf():
        for e in kopf():
            for tag, wert in e.attribute.items():
                if norm_tag(tag) in _K_FIRMA and str(wert).strip():
                    return True
        return False

    _k_pruef(w, ("Project data fills your field", "Projektdaten füllen dein Feld"),
             ("Choose {menu.projekt} > {menu.projekt.eigenschaften}, type your company into "
              "{dlg.pe.f.firma} and press OK. The COMPANY field of your title block fills itself, and so "
              "do the fields of every other sheet: you type project data once. The title is customer, "
              "project name and sheet name.",
              "Wähle {menu.projekt} > {menu.projekt.eigenschaften}, trage deine Firma bei "
              "{dlg.pe.f.firma} ein und bestätige mit OK. Das Feld COMPANY deines Schriftkopfs füllt sich "
              "selbst, ebenso die Felder aller anderen Blätter: Projektdaten tippst du nur einmal. Der "
              "Titel besteht aus Kunde, Projektname und Blattname."),
             firma_im_kopf, ziel=lambda: t._rect_menue("menu.projekt"))

    # ---- 10 backgrounds
    def hintergrund(name, titel, text):
        def vorher():
            z[name] = getattr(a, name)
            z[name + "_anders"] = False

        def fertig():
            aktuell = getattr(a, name)
            if aktuell != z.get(name, aktuell):
                z[name + "_anders"] = True
            return bool(z.get(name + "_anders")) and aktuell == z.get(name)

        _k_pruef(w, titel, text, fertig, vorher=vorher, ziel=lambda: t._rect_menue("menu.einstellungen"))

    hintergrund("bg_modell", ("Model background", "Hintergrund Modell"),
                ("Choose {menu.einstellungen} > {menu.ansicht.bg_modell}, pick another colour and confirm. "
                 "This is the colour behind the drawing in the model area. It is a program setting, not "
                 "part of the file. Then open the same entry again and pick your old colour, so it is "
                 "back as it was; the step is done when you have changed it and restored it.",
                 "Wähle {menu.einstellungen} > {menu.ansicht.bg_modell}, wähle eine andere Farbe und "
                 "bestätige. Das ist die Farbe hinter der Zeichnung im Modellbereich. Sie ist eine "
                 "Programmeinstellung und gehört nicht zur Datei. Öffne den Eintrag danach noch einmal "
                 "und wähle deine alte Farbe, damit alles wieder wie vorher ist; der Schritt ist fertig, "
                 "wenn du sie geändert und wiederhergestellt hast."))
    hintergrund("bg_layout", ("Layout background", "Hintergrund Layout"),
                ("Choose {menu.einstellungen} > {menu.ansicht.bg_layout}, pick another colour and "
                 "confirm, then restore your old colour the same way. This is the colour behind a layout "
                 "sheet; model and layout keep separate colours.",
                 "Wähle {menu.einstellungen} > {menu.ansicht.bg_layout}, wähle eine andere Farbe und "
                 "bestätige, und stelle dann deine alte Farbe auf dieselbe Weise wieder her. Das ist die "
                 "Farbe hinter einem Layoutblatt; Modell und Layout behalten getrennte Farben."))
    w.ende(("Your frame on every sheet", "Dein Rahmen auf jedem Blatt"),
           ("Next: installation and floor plan drawings.",
            "Als Nächstes: Installations- und Grundrisszeichnungen."), 29)


# ================================================================== 28
@lektion(29, ("installation and floor plan", "Installation und Grundriss"),
         ("the Building tools: walls, rooms, storeys and installation",
          "Die Bauwerkzeuge: Wände, Räume, Etagen und Installation"))
def l28(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 29: installation and floor plan", "Lektion 29: Installation und Grundriss"),
            ("Building installation is drawn on a floor plan. You use the whole Building toolbar: walls, "
             "doors, windows, a wall opening, a room, a ceiling, a roof and stairs, look at one storey "
             "alone, then place installation symbols and attach a plan as a reference. Every step checks "
             "what you built. About thirty minutes.",
             "Gebäudeinstallation wird auf einem Grundriss gezeichnet. Du nutzt die ganze Werkzeugleiste "
             "Gebäude: Wände, Türen, Fenster, einen Wanddurchbruch, einen Raum, eine Decke, ein Dach und "
             "eine Treppe, siehst dir eine Etage allein an, setzt dann Installationssymbole und hängst "
             "einen Plan als Referenz an. Jeder Schritt prüft, was du gebaut hast. Etwa dreißig "
             "Minuten."))
    w.projekt()
    w.blatt("Installation plan", "Installationsplan")
    w.reiter("bau",
             ("Click the {tb.ws.bau} tab. The Building toolbar and the building entries of the "
              "{menu.einfuegen} menu belong to it. Building parts are measured in millimetres: a room of "
              "4 by 3 m is 4000 by 3000 units, so zoom out with the mouse wheel first.",
              "Klicke den Reiter {tb.ws.bau}. Die Werkzeugleiste Gebäude und die Gebäude-Einträge im Menü "
              "{menu.einfuegen} gehören dazu. Bauteile werden in Millimetern gemessen: Ein Raum von 4 mal "
              "3 m sind 4000 mal 3000 Einheiten, zoome also zuerst mit dem Mausrad heraus."))
    z = {}

    def waende():
        return [e for e in t._liste() if isinstance(e, Wand)]

    def oeffnungen(art):
        return sum(1 for e in t._liste() if isinstance(e, Oeffnung) and e.art == art)

    # ---- walls
    _k_pruef(w, ("Walls round a room", "Wände um einen Raum"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.wand}. The tool first asks for the wall thickness "
              "and the position of the drawn line (centre, left or right face). Then click four corners "
              "of a room about 4 by 3 m and click the start point again to close it. The wall appears with "
              "both faces and mitred corners on its own layer.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.wand}. Das Werkzeug fragt zuerst nach Wandstärke "
              "und Lage der gezeichneten Linie (Mitte, linke oder rechte Fläche). Klicke dann vier Ecken "
              "eines Raums von etwa 4 mal 3 m und klicke noch einmal den Startpunkt an, um ihn zu "
              "schließen. Die Wand erscheint mit beiden Flächen und Gehrungsecken auf einer eigenen "
              "Ebene."),
             lambda: len(waende()) > z.get("w0", 0) and any(
                 e.geschlossen or len(e.punkte) >= 4 for e in waende()[z.get("w0", 0):]),
             vorher=lambda: z.update(w0=len(waende())), ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_pruef(w, ("Hatch the wall", "Die Wand schraffieren"),
             ("Click the wall to select it, then choose {menu.einfuegen} > {menu.wand.schraffur}. The "
              "hatch fills the wall body only and leaves door and window openings free. The same entry "
              "switches it off again.",
              "Klicke die Wand an, um sie zu wählen, und wähle dann {menu.einfuegen} > "
              "{menu.wand.schraffur}. Die Schraffur füllt nur den Wandkörper und lässt Tür- und "
              "Fensteröffnungen frei. Derselbe Eintrag schaltet sie wieder aus."),
             lambda: any(e.schraffur for e in waende()), nur_wenn=lambda: bool(waende()),
             ziel=lambda: t._rect_menue("menu.einfuegen"))

    # ---- door, hinge, window, opening
    _k_zaehl(w, ("A door in the wall", "Eine Tür in der Wand"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.tuer}. A properties window comes first: pick "
              "the model (single leaf, double door, roller shutter ...) and the size, then click on a "
              "wall. The door sits there, follows the wall and cuts the gap into it.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.tuer}. Zuerst kommt ein Eigenschaftenfenster: "
              "Wähle das Modell (einflügelig, zweiflügelig, Rolltor ...) und die Größe und klicke dann "
              "auf eine Wand. Die Tür sitzt dort, folgt der Wand und schneidet die Lücke hinein."),
             lambda: oeffnungen("tuer"), ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_pruef(w, ("Turn the door", "Die Tür wenden"),
             ("Click the door to select it, right-click it and choose {menu.wand.spiegeln} or "
              "{menu.wand.umkehren}. The first moves the hinge to the other end, the second lets the door "
              "swing to the other side of the wall. {menu.wand.tuer_bearbeiten} in the same menu (or a "
              "double click) opens width and height.",
              "Klicke die Tür an, um sie zu wählen, klicke sie mit der rechten Maustaste an und wähle "
              "{menu.wand.spiegeln} oder {menu.wand.umkehren}. Das erste setzt das Band ans andere Ende, "
              "das zweite lässt die Tür zur anderen Wandseite aufschlagen. {menu.wand.tuer_bearbeiten} im "
              "selben Menü (oder ein Doppelklick) öffnet Breite und Höhe."),
             lambda: any(isinstance(e, Oeffnung) and e.art == "tuer" and (e.spiegeln or e.umkehren)
                         for e in t._liste()),
             nur_wenn=lambda: oeffnungen("tuer") > 0)
    _k_zaehl(w, ("A window in the wall", "Ein Fenster in der Wand"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.fenster}, check the size and the height above "
              "the floor in the properties window, and click on another wall.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.fenster}, prüfe im Eigenschaftenfenster Größe und "
              "Höhe über dem Boden und klicke auf eine andere Wand."),
             lambda: oeffnungen("fenster"), ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_zaehl(w, ("A wall opening", "Ein Wanddurchbruch"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.durchbruch} and click on a wall. It is a gap "
              "in the wall with only the reveals, with no door leaf and no glazing, for ducts and "
              "pass-throughs.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.durchbruch} und klicke auf eine Wand. Das ist "
              "eine Lücke in der Wand nur mit den Laibungen, ohne Türblatt und ohne Verglasung, für "
              "Kanäle und Durchführungen."),
             lambda: oeffnungen("durchbruch"), ziel=lambda: t._rect_menue("menu.einfuegen"))

    # ---- room
    def raeume():
        return [e for e in t._liste() if isinstance(e, Raum)]

    _k_zaehl(w, ("A room with number and name", "Ein Raum mit Nummer und Namen"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.raum}, enter a number and a name such as Workshop, "
              "then click the corners of the room. The frame stays invisible; the label shows number, name "
              "and the area in square metres, which is calculated for you.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.raum}, gib eine Nummer und einen Namen wie Werkstatt "
              "ein und klicke dann die Ecken des Raums. Der Rahmen bleibt unsichtbar; das Etikett zeigt "
              "Nummer, Namen und die Fläche in Quadratmetern, die für dich berechnet wird."),
             lambda: len(raeume()), ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_pruef(w, ("Edit the room", "Den Raum bearbeiten"),
             ("Click the room label to select the room, right-click it and choose "
              "{menu.raum.bearbeiten}. Change the name, for example to Workshop 2, and confirm. The area "
              "follows the corners; pull a corner grip and the label updates.",
              "Klicke das Raumetikett an, um den Raum zu wählen, klicke es mit der rechten Maustaste an "
              "und wähle {menu.raum.bearbeiten}. Ändere den Namen, zum Beispiel in Werkstatt 2, und "
              "bestätige. Die Fläche folgt den Ecken; ziehst du an einem Eckgriff, aktualisiert sich das "
              "Etikett."),
             lambda: [(r.nummer, r.bezeichnung) for r in raeume()] != z.get("r0"),
             vorher=lambda: z.update(r0=[(r.nummer, r.bezeichnung) for r in raeume()]),
             nur_wenn=lambda: bool(raeume()))

    # ---- ceiling, roof, stairs
    _k_zaehl(w, ("A ceiling", "Eine Decke"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.decke}. Pick the kind (floor or ceiling), the "
              "thickness and the height, then click the corners of the room and click the first corner "
              "again. A floor's height is its top edge, a ceiling's its underside, for example the wall "
              "height. In 2D it shows as a dashed outline.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.decke}. Wähle die Art (Boden oder Decke), die "
              "Dicke und die Höhe, klicke dann die Ecken des Raums und klicke die erste Ecke noch einmal. "
              "Bei einem Boden ist die Höhe seine Oberkante, bei einer Decke ihre Unterseite, zum "
              "Beispiel die Wandhöhe. In 2D erscheint sie als gestrichelter Umriss."),
             lambda: _k_n(t, Decke), ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_zaehl(w, ("A roof", "Ein Dach"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.dach}. Enter the slope in degrees, pointed roof "
              "or a roof height, and the eaves height, then click the corners of the outline and the first "
              "corner again. A rectangle becomes a hip roof; the plan shows outline, ridges and hips.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.dach}. Gib die Neigung in Grad ein, Spitzdach oder "
              "eine Dachhöhe und die Traufhöhe, klicke dann die Ecken des Umrisses und noch einmal die "
              "erste Ecke. Ein Rechteck wird zum Walmdach; der Plan zeigt Umriss, Firste und Grate."),
             lambda: _k_n(t, Dach), ziel=lambda: t._rect_menue("menu.einfuegen"))
    _k_zaehl(w, ("A staircase", "Eine Treppe"),
             ("Choose {menu.einfuegen} > {menu.einfuegen.treppe}. Pick the kind (straight, L, U or "
              "spiral), the width and the floor-to-floor height, then click the start point and the "
              "running direction. The plan shows the steps with walking line and arrow, and the status "
              "bar shows riser and tread.",
              "Wähle {menu.einfuegen} > {menu.einfuegen.treppe}. Wähle die Art (gerade, L, U oder "
              "Wendel), die Breite und die Geschosshöhe, klicke dann den Startpunkt und die Laufrichtung. "
              "Der Plan zeigt die Stufen mit Lauflinie und Pfeil, die Statusleiste zeigt Steigung und "
              "Auftritt."),
             lambda: _k_n(t, Treppe), ziel=lambda: t._rect_menue("menu.einfuegen"))

    # ---- storeys
    _k_pruef(w, ("Look at one storey", "Eine Etage ansehen"),
             ("Choose {menu.ansicht} > {menu.ansicht.etage}. The window lists the storeys that hold "
              "building parts (0 is the ground floor); pick Storey 0. Everything of other storeys is "
              "hidden, for drawing, snapping and selecting, and new parts are created on this storey. "
              "Walls, doors, windows, openings and ceilings also have a Storey field in their dialogs; "
              "storey 1 sits on the ceiling over storey 0.",
              "Wähle {menu.ansicht} > {menu.ansicht.etage}. Das Fenster listet die Etagen, die Bauteile "
              "enthalten (0 ist das Erdgeschoss); wähle Etage 0. Alles von anderen Etagen ist "
              "ausgeblendet, beim Zeichnen, Fangen und Wählen, und neue Teile entstehen auf dieser "
              "Etage. Wände, Türen, Fenster, Durchbrüche und Decken haben auch ein Feld Etage in ihren "
              "Dialogen; Etage 1 sitzt auf der Decke über Etage 0."),
             lambda: getattr(a, "_etage_filter", None) == 0, ziel=lambda: t._rect_menue("menu.ansicht"))
    _k_pruef(w, ("Show all storeys again", "Wieder alle Etagen zeigen"),
             ("Choose {menu.ansicht} > {menu.ansicht.etage} again and pick {menu.ansicht.etage_gesamt}. "
              "The choice is a view only and is not saved with the drawing.",
              "Wähle noch einmal {menu.ansicht} > {menu.ansicht.etage} und wähle "
              "{menu.ansicht.etage_gesamt}. Die Wahl ist nur eine Ansicht und wird nicht mit der "
              "Zeichnung gespeichert."),
             lambda: getattr(a, "_etage_filter", None) is None, ziel=lambda: t._rect_menue("menu.ansicht"))

    # ---- installation symbols
    w.blockleiste()

    def installation():
        namen = _k_inst_namen(a)
        return sum(1 for e in t._liste() if isinstance(e, BlockReferenz)
                   and (not namen or e.block_name in namen))

    _k_pruef(w, ("Installation symbols in the room", "Installationssymbole im Raum"),
             ("In the block browser open 11 Installation and place a socket and a luminaire in the room. "
              "The folder Floor plan holds the symbols for the electrical installation and fire "
              "protection. Wire them like any device: where pins line up, wires appear.",
              "Öffne im Blockbrowser 11 Installation und setze eine Steckdose und eine Leuchte in den "
              "Raum. Der Ordner Floor plan enthält die Symbole der elektrischen Installation und des "
              "Brandschutzes. Verdrahte sie wie jedes Gerät: Wo Anschlüsse fluchten, entstehen "
              "Leitungen."),
             lambda: installation() >= z.get("i0", 0) + 2, vorher=lambda: z.update(i0=installation()),
             ziel=lambda: t._rect_blockleiste())

    # ---- reference
    _k_zaehl(w, ("The floor plan as a reference", "Der Grundriss als Referenz"),
             ("Architects send the floor plan as a drawing. Choose {menu.bloecke} > "
              "{menu.bloecke.xref_hinzu}, pick a drawing file (the one you saved in lesson 27 will do, or "
              "a DXF) and click where it goes. It is snappable but never edited here, and when its file "
              "changes the reference updates itself. {menu.bloecke.xref} lists and manages all "
              "references.",
              "Architekten schicken den Grundriss als Zeichnung. Wähle {menu.bloecke} > "
              "{menu.bloecke.xref_hinzu}, wähle eine Zeichnungsdatei (die aus Lektion 27 genügt, oder "
              "ein DXF) und klicke dorthin, wo sie hin soll. Sie ist fangbar, wird hier aber nie "
              "bearbeitet, und ändert sich ihre Datei, aktualisiert sich die Referenz selbst. "
              "{menu.bloecke.xref} listet und verwaltet alle Referenzen."),
             lambda: _k_n(t, XrefElement), ziel=lambda: t._rect_menue("menu.bloecke"))
    w.ende(("Installation drawn", "Installation gezeichnet"),
           ("Last in this series: the AI assistant bridge.",
            "Zuletzt in dieser Reihe: die Brücke zu KI-Assistenten."), 30)


# ================================================================== 29
@lektion(30, ("AI assistants (MCP)", "KI-Assistenten (MCP)"), ("AI drawing assistants (MCP bridge)",
                                                                "KI-Zeichenassistenten (MCP-Brücke)"))
def l29(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 30: AI assistants", "Lektion 30: KI-Assistenten"),
            ("RelayCAD can be driven by an AI assistant that draws in the open window. You check that "
             "the bridge is on, let an assistant draw, undo what you do not want and save. About ten "
             "minutes, and you need an MCP client such as Claude Code for the middle steps.",
             "RelayCAD kann von einem KI-Assistenten gesteuert werden, der im offenen Fenster zeichnet. "
             "Du prüfst, dass die Brücke an ist, lässt einen Assistenten zeichnen, nimmst zurück, was "
             "du nicht willst, und speicherst. Etwa zehn Minuten, und für die mittleren Schritte "
             "brauchst du einen MCP-Client wie Claude Code."))
    w.projekt()
    w.info(("What the bridge is", "Was die Brücke ist"),
           ("The MCP bridge is a small local server inside RelayCAD. An MCP client such as Claude Code "
            "connects to it and can open and save projects, add sheets, place symbols, draw wires, "
            "number wires, list nets and elements and export PDF, all in the window you are looking at. "
            "It listens on 127.0.0.1 only, so it works on your machine only, and it never moves your "
            "mouse or keyboard focus.",
            "Die MCP-Brücke ist ein kleiner lokaler Server in RelayCAD. Ein MCP-Client wie Claude Code "
            "verbindet sich mit ihr und kann Projekte öffnen und speichern, Blätter hinzufügen, Symbole "
            "setzen, Leitungen zeichnen, Leitungen nummerieren, Netze und Elemente auflisten und PDF "
            "exportieren, alles in dem Fenster, das du ansiehst. Sie hört nur auf 127.0.0.1 und "
            "arbeitet daher nur auf deinem Rechner; deine Maus und den Tastaturfokus bewegt sie nie."))

    # ---- is the bridge on? RelayCAD starts it under exactly this condition (main(): option or variable)
    def bruecke_an():
        return "--bridge" in sys.argv or os.environ.get("RELAYCAD_BRIDGE") == "1"

    w.add(titel=_x("Is the bridge on?", "Ist die Brücke an?"),
          text=lambda: (_x("This RelayCAD was started with the bridge on. Press Next.",
                           "Dieses RelayCAD wurde mit eingeschalteter Brücke gestartet. Drücke Weiter.")
                        if bruecke_an() else
                        _x("The bridge is off. Tick Allow AI drawing assistants in the installer, or start "
                           "RelayCAD with the --bridge option; start_relaycad.bat does that. The .mcp.json "
                           "file registers the server with your MCP client, and the README section AI "
                           "drawing (MCP) has the exact steps. RelayCAD checks this from here: the step "
                           "turns green once it was started with the bridge on.",
                           "Die Brücke ist aus. Hake im Installer KI-Zeichenassistenten erlauben an oder "
                           "starte RelayCAD mit der Option --bridge; start_relaycad.bat macht das. Die "
                           "Datei .mcp.json meldet den Server bei deinem MCP-Client an, und der "
                           "README-Abschnitt AI drawing (MCP) beschreibt die genauen Schritte. RelayCAD "
                           "prüft das von hier aus: Der Schritt wird grün, sobald es mit eingeschalteter "
                           "Brücke gestartet wurde.")),
          fertig=bruecke_an, warte_auf_knopf=True,
          knoepfe=[(_x("Next", "Weiter"), "weiter"), (_x("Skip this step", "Schritt überspringen"), "weiter")])

    # ---- let an assistant draw
    z = {}

    def stand():
        p = getattr(a, "projekt", None)
        return (len(p.blaetter) if p is not None else 0, len(t._liste()))

    _k_pruef(w, ("Ask your assistant to draw", "Bitte deinen Assistenten zu zeichnen"),
             ("Be specific and check the result. A good request: Add a sheet called Pump and draw a "
              "direct-on-line starter with breaker Q5, contactor K5 and motor M5. Others: number the "
              "wires on this sheet, list the potentials. This step is done when the number of sheets or "
              "of elements on the open sheet changes. Without an assistant, skip it.",
              "Sei konkret und prüfe das Ergebnis. Eine gute Anfrage: Füge ein Blatt Pumpe hinzu und "
              "zeichne einen Direktstarter mit Schalter Q5, Schütz K5 und Motor M5. Weitere: nummeriere "
              "die Leitungen dieses Blatts, liste die Potentiale auf. Der Schritt ist fertig, sobald sich "
              "die Zahl der Blätter oder der Elemente auf dem offenen Blatt ändert. Ohne Assistenten "
              "überspringe ihn."),
             lambda: stand() != z.get("s0"), vorher=lambda: z.update(s0=stand()))

    # ---- you keep control
    _k_pruef(w, ("Take back what you do not want", "Zurücknehmen, was du nicht willst"),
             ("Everything the assistant draws goes through the normal undo history, so you stay in "
              "control. Press Ctrl+Z (or use Edit > Undo) to take back the last change.",
              "Alles, was der Assistent zeichnet, läuft durch den normalen Rückgängig-Verlauf, du "
              "behältst also die Kontrolle. Drücke Strg+Z (oder Bearbeiten > Rückgängig), um die letzte "
              "Änderung zurückzunehmen."),
             lambda: len(getattr(a, "_redo_stack", ())) > z.get("u0", 0),
             vorher=lambda: z.update(u0=len(getattr(a, "_redo_stack", ()))))
    _k_pruef(w, ("Save when you are happy", "Speichern, wenn du zufrieden bist"),
             ("Look at the drawing and save the project with {menu.projekt} > {menu.projekt.speichern}, or "
              "Ctrl+S. Nothing is saved without you.",
              "Sieh dir die Zeichnung an und speichere das Projekt mit {menu.projekt} > "
              "{menu.projekt.speichern} oder Strg+S. Ohne dich wird nichts gespeichert."),
             lambda: not a._dirty, nur_wenn=lambda: bool(a._dirty), ziel=lambda: t._rect_menue("menu.projekt"))
    w.add(titel=_x("The series is done", "Die Reihe ist geschafft"),
          text=_x("You have now seen every tool of RelayCAD. Thank you for building with it.",
                  "Du hast jetzt jedes Werkzeug von RelayCAD gesehen. Danke, dass du damit gebaut hast."),
          knoepfe=w.fertig_knopf())


# ================================================================== helpers of lessons 26 to 30
import glob
import os
import sys
import tempfile
import time

from relaycad.electrical.logic import PE_LINIENTYP
from relaycad.model import titleblock as TB
from relaycad.model.titleblock import norm_tag
from relaycad.model.core import (AttributDefinition, BlockReferenz, Dach, Decke, FTEXT_LAYER, Klemme,
                                 Leitung, Oeffnung, Raum, Treppe, Wand, XrefElement, ZEICHNUNGSFORMATE)

_K_FIRMA = ("FIRMA", "COMPANY", "EMPRESA")          # tags the project data fills (titleblock.DATA_TAGS)


def _k_skip():
    return [(_x("Skip this step", "Schritt überspringen"), "weiter")]


def _k_fertig():
    return [(_x("Done", "Fertig"), "weiter"), (_x("Skip this step", "Schritt überspringen"), "weiter")]


def _k_pruef(w, titel, text, fertig, ziel=None, vorher=None, hinweis=None, nur_wenn=None, knoepfe=None):
    """A step that waits until `fertig()` reads the real state of the program; a Skip button is
    always there. Without `fertig` it is a read step with the given buttons."""
    st = dict(titel=_x(*titel), text=_x(*text), ziel=ziel, knoepfe=knoepfe or _k_skip())
    if fertig is not None:
        st["fertig"] = fertig
    if vorher is not None:
        st["vorher"] = vorher
    if hinweis is not None:
        st["hinweis"] = hinweis
    if nur_wenn is not None:
        st["nur_wenn"] = nur_wenn
    w.add(**st)


def _k_zaehl(w, titel, text, zaehler, mehr=1, extra=None, **kw):
    """A step done when `zaehler()` has grown by `mehr` since the step began."""
    z = {}

    def vorher():
        z["n"] = zaehler()
        if extra is not None:
            extra()

    _k_pruef(w, titel, text, lambda: zaehler() >= z.get("n", 0) + mehr, vorher=vorher, **kw)


def _k_n(t, *klassen):
    return sum(1 for e in t._liste() if isinstance(e, klassen))


def _k_ansicht(a, x1, y1, x2, y2):
    """Shows the mm rectangle x1..x2, y1..y2 in the drawing area."""
    try:
        a.canvas.update_idletasks()
        cw = a.canvas.winfo_width() or 900
        ch = a.canvas.winfo_height() or 600
        zoom = min(ch * 0.8 / max(y2 - y1, 20.0), cw * 0.85 / max(x2 - x1, 20.0), 8.0)
        a.view["zoom"] = zoom
        a.view["ox"] = cw * 0.5 - (x1 + x2) / 2 * zoom
        a.view["oy"] = ch * 0.1 + y2 * zoom
        a.redraw()
    except Exception as ex:
        print(f"[RelayCAD] Lektion: Ansicht: {ex}")


def _k_klemmenplan(t):
    """The terminal rows RelayCAD would list for the open sheet (function text and bridges included)."""
    try:
        from relaycad.reports import netz as N, daten as D
        el = list(t._liste())
        return D.klemmenplan(N.Netz.aufbauen([(0, el)]), [(0, el)], lambda i: i + 1)
    except Exception:
        return []


_K_INST = set()


def _k_inst_namen(a):
    """Internal names of the installation and floor plan symbols (read once from the library)."""
    if not _K_INST:
        try:
            from relaycad.model.blocks import block_laden, symbol_ordner
            wurzel = symbol_ordner()
            for ordner in ("11 Installation", os.path.join("Floor plan", "01 Electrical installation"),
                           os.path.join("Floor plan", "02 Fire protection")):
                pfad = os.path.join(wurzel, ordner)
                for f in sorted(os.listdir(pfad)):
                    if f.endswith(".relayblock"):
                        _K_INST.add(block_laden(os.path.join(pfad, f), a._dict_zu_element).name)
        except Exception as ex:
            print(f"[RelayCAD] Lektion: Symbole: {ex}")
    return _K_INST
