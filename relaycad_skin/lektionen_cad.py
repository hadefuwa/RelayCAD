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
@lektion(26, ("function texts and PE", "Funktionstexte und PE"), ("function texts, bridges and PE nets",
                                                                  "Funktionstexte, Brücken und PE-Netze"))
def l25(w):
    t = w.t
    w.intro(("Lesson 26: function texts, bridges and PE", "Lektion 26: Funktionstexte, Brücken und PE"),
            ("Three small things that make a drawing read well: a text that says what a group of devices "
             "does, terminals joined by bridges, and protective earth drawn dashed. About ten minutes.",
             "Drei Kleinigkeiten, die eine Zeichnung lesbar machen: ein Text, der sagt, was eine "
             "Gerätegruppe tut, durch Brücken verbundene Klemmen und gestrichelt gezeichneter "
             "Schutzleiter. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Texts, bridges and PE", "Texte, Brücken und PE")
    _zeichnen(w, ("A function text", "Ein Funktionstext"),
              ("Type FTEXT in the command line (or use the Function text tool) and click above a group of "
               "devices; write what they do, for example \"Conveyor motor\". It goes on layer F-Text. "
               "Every device and terminal to the right of the insertion point, on the same sheet, takes "
               "it as its Function in the device list and terminal plan. The nearest text wins.",
               "Tippe FTEXT in die Befehlszeile (oder nimm das Werkzeug Funktionstext) und klicke über "
               "eine Gerätegruppe; schreibe, was sie tut, zum Beispiel \"Förderermotor\". Er liegt auf "
               "Ebene F-Text. Jedes Gerät und jede Klemme rechts vom Einfügepunkt auf demselben Blatt "
               "übernimmt ihn als Funktion in Geräteliste und Klemmenplan. Der nächste Text gewinnt."),
              (Text,), ziel=lambda: t._rect(t.app.frame_eingabe))
    _tun(w, ("Terminal bridges", "Klemmenbrücken"),
         ("Place three terminals in a row ({menu.elektro} > {menu.elektro.klemme}), strip X3, numbers 1 "
          "to 3, and wire two of them together on the top side. In the terminal plan, terminals of one "
          "strip that you wired together count as a bridge: the Bridge column shows a line with dots "
          "at the joined terminals.",
          "Setze drei Klemmen in eine Reihe ({menu.elektro} > {menu.elektro.klemme}), Leiste X3, "
          "Nummern 1 bis 3, und verbinde zwei davon oben miteinander. Im Klemmenplan zählen Klemmen "
          "einer Leiste, die du zusammenverdrahtet hast, als Brücke: Die Spalte Brücke zeigt eine Linie "
          "mit Punkten an den verbundenen Klemmen."),
         ziel=lambda: t._rect_menue("menu.elektro"))
    w.info(("Protective earth is dashed", "Schutzleiter ist gestrichelt"),
           ("Label a pin, terminal number or cross-reference of a net PE (or PEN). RelayCAD then draws "
            "every automatic wire of that net dashed for PE and dash-dot for PEN, with no setting to "
            "change. Case does not matter. Terminals sitting on a potential rail show only the "
            "potential's name in the terminal plan.",
            "Beschrifte einen Anschluss, eine Klemmennummer oder einen Querverweis eines Netzes mit PE "
            "(oder PEN). RelayCAD zeichnet dann jede automatische Leitung dieses Netzes gestrichelt für "
            "PE und strichpunktiert für PEN, ohne dass du etwas einstellst. Groß- und Kleinschreibung "
            "ist egal. Klemmen an einer Potentialschiene zeigen im Klemmenplan nur den Namen des "
            "Potentials."))
    w.ende(("Small things, big difference", "Kleinigkeiten, große Wirkung"),
           ("Next: moving drawings in and out of RelayCAD.",
            "Als Nächstes: Zeichnungen in RelayCAD hinein- und herausbringen."), 27)


# ================================================================== 26
@lektion(27, ("import and export", "Import und Export"), ("import, export and backups",
                                                          "Import, Export und Sicherungen"))
def l26(w):
    t = w.t
    w.intro(("Lesson 27: import and export", "Lektion 27: Import und Export"),
            ("Customers send DXF and PDF files and want DWG back. You bring a foreign drawing in, take "
             "the whole project out as one file, and set up autosave and backups so work is not lost. "
             "About ten minutes.",
             "Kunden schicken DXF- und PDF-Dateien und wollen DWG zurück. Du holst eine fremde Zeichnung "
             "herein, gibst das ganze Projekt als eine Datei heraus und richtest automatisches Speichern "
             "und Sicherungen ein, damit nichts verloren geht. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Import and export", "Import und Export")
    _tun(w, ("Import a drawing", "Eine Zeichnung importieren"),
         ("Choose File > Import ({menu.datei.import}) and pick a DXF, DWG, PDF or image. The program "
          "recognises the format by the extension. A PDF is read as vector lines, one page at a time; "
          "enter a scale factor (1 is paper size, 50 for a 1:50 plot). An image (PNG, JPG, BMP, GIF, "
          "TIFF) is stored inside the drawing, so the original file is not needed afterwards.",
          "Wähle Datei > Import ({menu.datei.import}) und wähle eine DXF-, DWG-, PDF- oder "
          "Bilddatei. Das Programm erkennt das Format an der Endung. Ein PDF wird als Vektorlinien "
          "gelesen, eine Seite nach der anderen; gib einen Maßstabsfaktor ein (1 ist Papiergröße, 50 für "
          "einen Plot 1:50). Ein Bild (PNG, JPG, BMP, GIF, TIFF) wird in der Zeichnung gespeichert, die "
          "Originaldatei wird danach nicht mehr gebraucht."),
         ziel=lambda: t._rect_menue("menu.datei"))
    _tun(w, ("Export a drawing or the whole project", "Eine Zeichnung oder das ganze Projekt exportieren"),
         ("File > Export ({menu.datei.export}) writes the open drawing as DXF or DWG: from the model "
          "area the model, from a layout the sheet with frame and viewports. {menu.datei.export_projekt} "
          "puts every sheet side by side in one file, four per row, as printing would show them. "
          "Project > Print project makes one PDF; layers become PDF layers.",
          "Datei > Export ({menu.datei.export}) schreibt die offene Zeichnung als DXF oder DWG: "
          "aus dem Modellbereich das Modell, aus einem Layout das Blatt mit Rahmen und Ansichtsfenstern. "
          "{menu.datei.export_projekt} legt jedes Blatt nebeneinander in eine Datei, vier je Reihe, "
          "wie der Druck sie zeigt. Projekt > Projekt drucken erzeugt ein PDF; Ebenen werden zu "
          "PDF-Ebenen."),
         ziel=lambda: t._rect_menue("menu.datei"))
    _tun(w, ("Autosave and backups", "Automatisches Speichern und Sicherungen"),
         ("Choose {menu.datei.autosave} and set an interval. {menu.datei.bak} (on by default) keeps the "
          "previous version next to the file as filename.bak whenever you save: one generation. To get "
          "it back, copy the .bak file and remove the .bak from its name.",
          "Wähle {menu.datei.autosave} und stelle ein Intervall ein. {menu.datei.bak} (standardmäßig "
          "an) behält beim Speichern die vorige Fassung neben der Datei als Dateiname.bak: eine "
          "Generation. Um sie zurückzuholen, kopiere die .bak-Datei und entferne das .bak aus dem "
          "Namen."),
         ziel=lambda: t._rect_menue("menu.datei"))
    w.ende(("Files in and out", "Dateien hinein und heraus"),
           ("Next: your own title block, so every sheet carries your company's frame.",
            "Als Nächstes: dein eigener Schriftkopf, damit jedes Blatt den Rahmen deiner Firma trägt."), 28)


# ================================================================== 27
@lektion(28, ("title block templates", "Schriftkopf-Vorlagen"), ("title block templates",
                                                                   "Schriftkopf-Vorlagen"))
def l27(w):
    t = w.t
    w.intro(("Lesson 28: title block templates", "Lektion 28: Schriftkopf-Vorlagen"),
            ("Every company has its own frame and title block. You place one on a layout, learn which "
             "fields fill themselves in, save your own as a template and check that no field was "
             "forgotten. About ten minutes.",
             "Jede Firma hat ihren eigenen Rahmen und Schriftkopf. Du setzt einen auf ein Layout, lernst, "
             "welche Felder sich selbst füllen, speicherst deinen als Vorlage und prüfst, dass kein "
             "Feld vergessen wurde. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Title block", "Schriftkopf")
    _tun(w, ("Place a frame and title block", "Rahmen und Schriftkopf setzen"),
         ("Choose {menu.einfuegen} > {menu.einfuegen.rahmen}. Pick a template; the sheet margin and the "
          "title block are placed at once. The fields PAGE, PAGES, SHEET, PROJECT, DATE, SCALE and FORMAT "
          "fill themselves in. The paper format follows the layout format.",
          "Wähle {menu.einfuegen} > {menu.einfuegen.rahmen}. Wähle eine Vorlage; Blattrand und "
          "Schriftkopf werden sofort gesetzt. Die Felder PAGE, PAGES, SHEET, PROJECT, DATE, SCALE und "
          "FORMAT füllen sich selbst. Das Papierformat folgt dem Layoutformat."),
         ziel=lambda: t._rect_menue("menu.einfuegen"))
    _tun(w, ("Project data once", "Projektdaten einmal eintragen"),
         ("Choose {menu.projekt} > {menu.projekt.eigenschaften} and enter customer, drawn by, checked by, "
          "drawing number and the revision table (index, change, name, date). They appear in the title "
          "blocks of all sheets, so you type them once. The title is customer, project name and sheet "
          "name.",
          "Wähle {menu.projekt} > {menu.projekt.eigenschaften} und trage Kunde, gezeichnet, geprüft, "
          "Zeichnungsnummer und die Revisionstabelle (Index, Änderung, Name, Datum) ein. Sie erscheinen "
          "in den Schriftköpfen aller Blätter, du tippst sie also nur einmal. Der Titel besteht aus "
          "Kunde, Projektname und Blattname."),
         ziel=lambda: t._rect_menue(1))
    _tun(w, ("Save your own template", "Eine eigene Vorlage speichern"),
         ("Draw your frame and title block as an ordinary drawing, with text fields named like the "
          "automatic ones (PROJECT, DATE ...). Its origin is the lower right corner of the frame. "
          "Choose {menu.einfuegen} > {menu.einfuegen.schriftkopf_speichern}: it becomes a template in the "
          "title_blocks folder that you pick in the frame dialog and in the documentation dialog.",
          "Zeichne Rahmen und Schriftkopf als gewöhnliche Zeichnung, mit Textfeldern, die wie die "
          "automatischen heißen (PROJECT, DATE ...). Ihr Ursprung ist die untere rechte Ecke des "
          "Rahmens. Wähle {menu.einfuegen} > {menu.einfuegen.schriftkopf_speichern}: Sie wird zu einer "
          "Vorlage im Ordner title_blocks, die du im Rahmendialog und im Dokumentationsdialog "
          "wählst."),
         ziel=lambda: t._rect_menue("menu.einfuegen"))
    _tun(w, ("Check the fields", "Die Felder prüfen"),
         ("Choose Help > {menu.hilfe.felder}. It lists the title block fields that are empty or do "
          "not exist in your template, so you find the forgotten ones before the drawing goes out.",
          "Wähle Hilfe > {menu.hilfe.felder}. Es listet die Schriftkopffelder, die leer sind oder in "
          "deiner Vorlage nicht vorkommen, du findest also die vergessenen, bevor die Zeichnung "
          "hinausgeht."),
         ziel=lambda: t._rect_menue(1))
    w.ende(("Your frame on every sheet", "Dein Rahmen auf jedem Blatt"),
           ("Next: installation and floor plan drawings.",
            "Als Nächstes: Installations- und Grundrisszeichnungen."), 29)


# ================================================================== 28
@lektion(29, ("installation and floor plan", "Installation und Grundriss"),
         ("installation and floor plan drawings", "Installations- und Grundrisszeichnungen"))
def l28(w):
    t = w.t
    w.intro(("Lesson 29: installation and floor plan", "Lektion 29: Installation und Grundriss"),
            ("Building installation is drawn on a floor plan with sockets, switches and luminaires. You "
             "build a small room, place installation symbols in it and put the floor plan underneath as a "
             "reference. About fifteen minutes.",
             "Gebäudeinstallation wird auf einem Grundriss mit Steckdosen, Schaltern und Leuchten "
             "gezeichnet. Du baust einen kleinen Raum, setzt Installationssymbole hinein und legst den "
             "Grundriss als Referenz darunter. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Installation plan", "Installationsplan")
    w.blockleiste()
    _tun(w, ("A room to work in", "Ein Raum zum Arbeiten"),
         ("Choose {menu.einfuegen} > {menu.einfuegen.wand} and draw four walls round a room. Add a door "
          "({menu.einfuegen.tuer}) and a window ({menu.einfuegen.fenster}) in them, then a room "
          "({menu.einfuegen.raum}) with a number and a name; its area is calculated for you. "
          "Building tools sit on the Building tab.",
          "Wähle {menu.einfuegen} > {menu.einfuegen.wand} und zeichne vier Wände um einen Raum. Setze "
          "eine Tür ({menu.einfuegen.tuer}) und ein Fenster ({menu.einfuegen.fenster}) hinein, dann "
          "einen Raum ({menu.einfuegen.raum}) mit Nummer und Namen; seine Fläche wird berechnet. Die "
          "Bauwerkzeuge liegen im Reiter Gebäude."),
         ziel=lambda: t._rect_menue("menu.einfuegen"))
    _tun(w, ("Installation symbols", "Installationssymbole"),
         ("In the block browser open \"11 Installation\" and place sockets (1 and 2 pole, CEE) and a "
          "luminaire in the room. Open \"Floor plan\" for the electrical installation and fire "
          "protection symbols. Wire them like any device: where pins line up, wires appear.",
          "Öffne im Blockbrowser \"11 Installation\" und setze Steckdosen (1- und 2-polig, CEE) und eine "
          "Leuchte in den Raum. Öffne \"Floor plan\" für die Symbole der elektrischen Installation und "
          "des Brandschutzes. Verdrahte sie wie jedes Gerät: Wo Anschlüsse fluchten, entstehen "
          "Leitungen."),
         ziel=lambda: t._rect_blockleiste())
    _tun(w, ("Floor plan as a reference", "Der Grundriss als Referenz"),
         ("Architects send the floor plan as a drawing. Attach it with {menu.bloecke} > "
          "{menu.bloecke.xref}: it lies underneath the installation sheet, snappable but never "
          "edited. When the architect changes the plan, the reference updates itself.",
          "Architekten schicken den Grundriss als Zeichnung. Hänge ihn mit {menu.bloecke} > "
          "{menu.bloecke.xref} an: Er liegt unter dem Installationsblatt, fangbar, aber nie "
          "bearbeitbar. Ändert der Architekt den Plan, aktualisiert sich die Referenz selbst."),
         ziel=lambda: t._rect_menue("menu.bloecke"))
    w.ende(("Installation drawn", "Installation gezeichnet"),
           ("Last in this series: the AI assistant bridge.",
            "Zuletzt in dieser Reihe: die Brücke zu KI-Assistenten."), 30)


# ================================================================== 29
@lektion(30, ("AI assistants (MCP)", "KI-Assistenten (MCP)"), ("AI drawing assistants (MCP bridge)",
                                                                "KI-Zeichenassistenten (MCP-Brücke)"))
def l29(w):
    t = w.t
    w.intro(("Lesson 30: AI assistants", "Lektion 30: KI-Assistenten"),
            ("RelayCAD can be driven by an AI assistant that draws in the open window. You learn what the "
             "bridge does, how to switch it on and what to ask for. About five minutes.",
             "RelayCAD kann von einem KI-Assistenten gesteuert werden, der im offenen Fenster zeichnet. "
             "Du lernst, was die Brücke tut, wie du sie einschaltest und worum du bitten kannst. Etwa "
             "fünf Minuten."))
    w.projekt()
    w.info(("What the bridge is", "Was die Brücke ist"),
           ("The MCP bridge is a small local server inside RelayCAD. An MCP client such as Claude Code "
            "connects to it and can open and save projects, add sheets, place symbols, draw wires, "
            "number wires, list nets and elements and export PDF, all in the window you are looking at. It "
            "works on your machine only.",
            "Die MCP-Brücke ist ein kleiner lokaler Server in RelayCAD. Ein MCP-Client wie Claude Code "
            "verbindet sich mit ihr und kann Projekte öffnen und speichern, Blätter hinzufügen, Symbole "
            "setzen, Leitungen zeichnen, Leitungen nummerieren, Netze und Elemente auflisten und PDF exportieren, "
            "alles in dem Fenster, das du ansiehst. Sie arbeitet nur auf deinem Rechner."))
    w.info(("Switch it on", "Einschalten"),
           ("Tick \"Allow AI drawing assistants\" in the installer, or start RelayCAD with the "
            "--bridge option (start_relaycad.bat does). The .mcp.json file registers the server for "
            "your MCP client; the README section AI drawing (MCP) has the exact steps.",
            "Hake im Installer \"KI-Zeichenassistenten erlauben\" an oder starte RelayCAD mit der Option "
            "--bridge (start_relaycad.bat macht das). Die Datei .mcp.json meldet den Server bei "
            "deinem MCP-Client an; der README-Abschnitt AI drawing (MCP) beschreibt die genauen Schritte."))
    w.info(("What to ask for", "Worum du bitten kannst"),
           ("Be specific and check the result. Good requests: \"Add a sheet called Pump and draw a "
            "direct-on-line starter with breaker Q5, contactor K5 and motor M5\", \"number the wires on "
            "this sheet\", \"list the potentials\". You keep control: look at the drawing, press Undo "
            "for anything you do not want, and save when you are happy.",
            "Sei konkret und prüfe das Ergebnis. Gute Anfragen: \"Füge ein Blatt Pumpe hinzu und zeichne "
            "einen Direktstarter mit Schalter Q5, Schütz K5 und Motor M5\", \"nummeriere die Leitungen "
            "dieses Blatts\", \"liste die Potentiale auf\". Du behältst die Kontrolle: Sieh dir die "
            "Zeichnung an, drücke Rückgängig für alles, was du nicht willst, und speichere, wenn du "
            "zufrieden bist."))
    w.add(titel=_x("The series is done", "Die Reihe ist geschafft"),
          text=_x("You have now seen every tool of RelayCAD. Thank you for building with it.",
                  "Du hast jetzt jedes Werkzeug von RelayCAD gesehen. Danke, dass du damit gebaut hast."),
          knoepfe=w.fertig_knopf())
