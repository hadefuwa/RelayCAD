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


# ================================================================== 21
@lektion(22, ("drawing and editing tools", "Zeichen- und Bearbeitungswerkzeuge"),
         ("drawing and editing tools", "Zeichen- und Bearbeitungswerkzeuge"))
def l21(w):
    t = w.t
    w.intro(("Lesson 22: drawing and editing tools", "Lektion 22: Zeichen- und Bearbeitungswerkzeuge"),
            ("A schematic needs more than symbols: frames, notes, outlines of a panel, dimensions. This "
             "lesson uses the 2D drawing tools on a practice sheet, then the editing tools that change what "
             "you drew. About twenty minutes.",
             "Ein Schaltplan braucht mehr als Symbole: Rahmen, Hinweise, Umrisse eines Schranks, Maße. "
             "Diese Lektion nutzt die 2D-Zeichenwerkzeuge auf einem Übungsblatt und dann die "
             "Bearbeitungswerkzeuge, die das Gezeichnete verändern. Etwa zwanzig Minuten."))
    w.projekt()
    w.blatt("Drawing tools", "Zeichenwerkzeuge")
    _zeichnen(w, ("Draw a rectangle", "Ein Rechteck zeichnen"),
              ("Choose {menu.einfuegen} > {menu.einfuegen.rechteck} and click two opposite corners. "
               "Or type REC in the command line, then 100,50 and 40,20 (a corner, then width and height).",
               "Wähle {menu.einfuegen} > {menu.einfuegen.rechteck} und klicke zwei gegenüberliegende "
               "Ecken. Oder tippe REC in die Befehlszeile, dann 100,50 und 40,20 (eine Ecke, dann Breite "
               "und Höhe)."), (Rechteck, Polylinie))
    _zeichnen(w, ("Draw a circle", "Einen Kreis zeichnen"),
              ("Choose {menu.einfuegen} > {menu.einfuegen.kreis}, click the centre, then a point on the "
               "circle. With the snap on (F3) the centre of the rectangle's edge is a good place to click.",
               "Wähle {menu.einfuegen} > {menu.einfuegen.kreis}, klicke den Mittelpunkt, dann einen Punkt "
               "auf dem Kreis. Bei eingeschaltetem Fang (F3) ist die Kantenmitte des Rechtecks ein guter "
               "Klickpunkt."), (Kreis,))
    _zeichnen(w, ("Hatch the rectangle", "Das Rechteck schraffieren"),
              ("Select the rectangle, then choose {menu.einfuegen} > {menu.einfuegen.schraffur}. Hatching "
               "marks a cut face or a mounting plate. Set the angle and spacing in the dialog.",
               "Wähle das Rechteck und dann {menu.einfuegen} > {menu.einfuegen.schraffur}. Eine Schraffur "
               "kennzeichnet eine Schnittfläche oder eine Montageplatte. Winkel und Abstand stellst du im "
               "Dialog ein."), (Schraffur,))
    _zeichnen(w, ("Dimension it", "Bemaßen"),
              ("Choose {menu.einfuegen} > {menu.einfuegen.bemassung}, click both ends of the rectangle's "
               "long side and then where the dimension line goes. Radius (DR) and diameter (DD) work on "
               "your circle the same way.",
               "Wähle {menu.einfuegen} > {menu.einfuegen.bemassung}, klicke beide Enden der langen "
               "Rechteckseite und dann dorthin, wo die Maßlinie liegen soll. Radius (DR) und Durchmesser "
               "(DD) funktionieren am Kreis genauso."), (Bemassung,))
    _zeichnen(w, ("Add a note", "Einen Hinweis schreiben"),
              ("Choose {menu.einfuegen} > {menu.einfuegen.text}, click where it goes and type a note such as "
               "\"Mounting plate\". Fonts ISO and ISO italic are the standard single-stroke lettering.",
               "Wähle {menu.einfuegen} > {menu.einfuegen.text}, klicke an die Stelle und tippe einen "
               "Hinweis wie \"Montageplatte\". Die Schriften ISO und ISO kursiv sind die genormte "
               "Strichschrift."), (Text,))
    _tun(w, ("Offset and trim", "Versetzen und Stutzen"),
         ("Offset makes a parallel copy: type OFFSET, enter 10, click the rectangle and click the side. "
          "Trim cuts lines at the next line: type TR, pick the cutting edge, then the part to remove.",
          "Versetzen macht eine parallele Kopie: Tippe OFFSET, gib 10 ein, klicke das Rechteck und die "
          "Seite. Stutzen kürzt Linien an der nächsten Linie: Tippe TR, wähle die Schnittkante und dann "
          "das Stück, das weg soll."))
    _tun(w, ("Array, stretch, scale, rotate, mirror", "Reihe, Strecken, Skalieren, Drehen, Spiegeln"),
         ("Select the circle and try them from the Edit menu: Array ({menu.bearbeiten.reihe}) makes rows "
          "and columns of copies, Stretch ({menu.bearbeiten.strecken}) moves one side of a selection, "
          "Scale ({menu.bearbeiten.skalieren}) takes a factor, Rotate ({menu.bearbeiten.drehen}) an angle "
          "and Mirror ({menu.bearbeiten.spiegeln}) two points of the mirror line. Ctrl+Z undoes.",
          "Wähle den Kreis und probiere sie im Menü Bearbeiten aus: Reihe ({menu.bearbeiten.reihe}) "
          "macht Zeilen und Spalten von Kopien, Strecken ({menu.bearbeiten.strecken}) verschiebt eine "
          "Seite einer Auswahl, Skalieren ({menu.bearbeiten.skalieren}) nimmt einen Faktor, Drehen "
          "({menu.bearbeiten.drehen}) einen Winkel und Spiegeln ({menu.bearbeiten.spiegeln}) zwei Punkte "
          "der Spiegellinie. Strg+Z macht es rückgängig."))
    _tun(w, ("Grips and match properties", "Griffe und Eigenschaften übertragen"),
         ("Select a line: yellow grips appear. Drag one to change the line. Command MA (match properties) "
          "copies layer, colour and line type from one object to others: click the source, then the "
          "targets. Left-to-right selection windows pick only what lies fully inside, right-to-left "
          "everything they touch.",
          "Wähle eine Linie: Gelbe Griffe erscheinen. Ziehe einen, um die Linie zu ändern. Der Befehl MA "
          "(Eigenschaften übertragen) kopiert Ebene, Farbe und Linientyp von einem Objekt auf andere: "
          "Klicke die Quelle, dann die Ziele. Auswahlfenster von links nach rechts wählen nur, was ganz "
          "darin liegt, von rechts nach links alles, was sie berühren."))
    w.ende(("Drawing tools done", "Zeichenwerkzeuge geschafft"),
           ("You have drawn, hatched, dimensioned and edited. Next: layers, blocks and attributes.",
            "Du hast gezeichnet, schraffiert, bemaßt und bearbeitet. Als Nächstes: Ebenen, Blöcke und "
            "Attribute."), 23)


# ================================================================== 22
@lektion(23, ("layers and blocks", "Ebenen und Blöcke"), ("layers, blocks and attributes",
                                                          "Ebenen, Blöcke und Attribute"))
def l22(w):
    t = w.t
    w.intro(("Lesson 23: layers, blocks and attributes", "Lektion 23: Ebenen, Blöcke und Attribute"),
            ("Layers sort a drawing so you can hide, colour and print parts of it separately. Blocks turn "
             "a group of objects into one reusable object, and attributes are text fields in it that "
             "differ per copy. You also reference a second drawing without copying it. About fifteen "
             "minutes.",
             "Ebenen sortieren eine Zeichnung, damit du Teile getrennt ausblenden, einfärben und "
             "drucken kannst. Blöcke machen aus einer Gruppe von Objekten ein wiederverwendbares Objekt, "
             "und Attribute sind Textfelder darin, die je Kopie anders sind. Außerdem verweist du auf eine "
             "zweite Zeichnung, ohne sie zu kopieren. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Layers and blocks", "Ebenen und Blöcke")
    _tun(w, ("Make a layer", "Eine Ebene anlegen"),
         ("Open the layer list with the Layers button in the toolbar. Add a layer called NOTES, give it a "
          "colour and a line weight, and make it the active layer ({menu.format.ebene}). Everything you "
          "draw next goes on it. Electrical objects go on layers RelayCAD makes itself (E_DEVICES, "
          "E_LINES ...).",
          "Öffne die Ebenenliste mit dem Knopf Ebenen in der Werkzeugleiste. Lege eine Ebene HINWEISE "
          "an, gib ihr eine Farbe und eine Linienstärke und mache sie zur aktiven Ebene "
          "({menu.format.ebene}). Alles, was du als Nächstes zeichnest, liegt darauf. Elektrische Objekte "
          "liegen auf Ebenen, die RelayCAD selbst anlegt (E_DEVICES, E_LINES ...)."),
         ziel=lambda: t._rect_menue("menu.format"))
    _zeichnen(w, ("Draw something to group", "Etwas zum Gruppieren zeichnen"),
              ("Draw a small shape of your own: a rectangle with a line through it, about 20 mm wide.",
               "Zeichne eine kleine eigene Form: ein Rechteck mit einer Linie darin, etwa 20 mm breit."),
              (Rechteck, Linie, Polylinie))
    z = {}
    w.add(titel=_x("Create a block", "Einen Block erzeugen"),
          text=_x("Select the shape and press B ({menu.einfuegen.block_erzeugen}). Click the base point, "
                  "the point that hangs on the mouse when you insert it, then give the block a name.",
                  "Wähle die Form und drücke B ({menu.einfuegen.block_erzeugen}). Klicke den Basispunkt, "
                  "den Punkt, an dem der Block beim Einfügen an der Maus hängt, und gib dem Block einen "
                  "Namen."),
          ziel=lambda: t._rect_menue("menu.einfuegen"),
          vorher=lambda: z.update(n=_anz(t, BlockReferenz)),
          fertig=lambda: _anz(t, BlockReferenz) > z.get("n", 0),
          knoepfe=_ueberspringen())
    _tun(w, ("Attributes", "Attribute"),
         ("A block can carry text fields that differ per copy. Choose {menu.bloecke} > "
          "{menu.bloecke.attdef} and place a field called NAME inside the shape before you create the "
          "block. When you insert the block, RelayCAD asks for the value; {menu.bloecke.attedit} changes "
          "it later. This is how every device carries its own name.",
          "Ein Block kann Textfelder tragen, die je Kopie anders sind. Wähle {menu.bloecke} > "
          "{menu.bloecke.attdef} und setze ein Feld NAME in die Form, bevor du den Block erzeugst. Beim "
          "Einfügen fragt RelayCAD nach dem Wert; {menu.bloecke.attedit} ändert ihn später. So trägt jedes "
          "Gerät seinen eigenen Namen."),
         ziel=lambda: t._rect_menue("menu.bloecke"))
    _tun(w, ("Insert and explode", "Einfügen und auflösen"),
         ("Press I ({menu.einfuegen.block_einfuegen}) and double-click your block to place copies. Press X "
          "({menu.einfuegen.block_aufloesen}) on a copy to break it back into its parts; attributes stay "
          "attributes. Blocks are files (.relayblock), so a colleague can load yours.",
          "Drücke I ({menu.einfuegen.block_einfuegen}) und doppelklicke deinen Block, um Kopien zu "
          "setzen. Drücke X ({menu.einfuegen.block_aufloesen}) auf einer Kopie, um sie wieder in ihre "
          "Teile zu zerlegen; Attribute bleiben Attribute. Blöcke sind Dateien (.relayblock), ein "
          "Kollege kann deinen also laden."),
         ziel=lambda: t._rect_menue("menu.einfuegen"))
    _tun(w, ("An external reference", "Eine externe Referenz"),
         ("{menu.bloecke} > {menu.bloecke.xref} puts another drawing under this one without copying it: "
          "a floor plan under an installation plan, say. Add a .cadjson, .dxf or .dwg file and click the "
          "insertion point. It is display only, snappable, and updates when the file changes. Only the "
          "path is saved.",
          "{menu.bloecke} > {menu.bloecke.xref} legt eine andere Zeichnung unter diese, ohne sie zu "
          "kopieren: zum Beispiel einen Grundriss unter einen Installationsplan. Füge eine .cadjson-, "
          ".dxf- oder .dwg-Datei hinzu und klicke den Einfügepunkt. Sie wird nur angezeigt, ist "
          "fangbar und aktualisiert sich, wenn die Datei sich ändert. Gespeichert wird nur der Pfad."),
         ziel=lambda: t._rect_menue("menu.bloecke"))
    w.ende(("Layers and blocks done", "Ebenen und Blöcke geschafft"),
           ("Next: turning a drawing into a real electrical device with pins and a mask.",
            "Als Nächstes: aus einer Zeichnung ein echtes elektrisches Gerät mit Anschlüssen und Maske "
            "machen."), 24)


# ================================================================== 23
@lektion(24, ("your own symbol", "Dein eigenes Symbol"), ("your own device symbol",
                                                           "Dein eigenes Gerätesymbol"))
def l23(w):
    t = w.t
    w.intro(("Lesson 24: your own symbol", "Lektion 24: dein eigenes Symbol"),
            ("The library cannot hold every part. You draw a signal tower, give it pins and a mask, turn it "
             "into a device and place it in the project with a name, so it appears in the lists. About "
             "fifteen minutes.",
             "Die Bibliothek kann nicht jedes Teil enthalten. Du zeichnest eine Signalsäule, gibst ihr "
             "Anschlüsse und eine Maske, machst daraus ein Gerät und setzt es mit einem Namen ins Projekt, "
             "damit es in den Listen erscheint. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Own symbol", "Eigenes Symbol")
    _zeichnen(w, ("Draw the body", "Den Körper zeichnen"),
              ("Draw the symbol itself with a rectangle about 10 mm wide and 20 mm high, with a circle or "
               "a few lines inside. It only has to look right: RelayCAD does not care what it is.",
               "Zeichne das Symbol selbst mit einem Rechteck von etwa 10 mm Breite und 20 mm Höhe und "
               "einem Kreis oder ein paar Linien darin. Es muss nur richtig aussehen: RelayCAD ist egal, "
               "was es ist."), (Rechteck, Polylinie, Kreis, Linie))
    _tun(w, ("Add the pins", "Die Anschlüsse setzen"),
         ("Choose {menu.elektro} > {menu.elektro.vpunkt} and place a pin on the top edge and one on the "
          "bottom edge. Give them the names 1 and 2. Wires end on pins; a wire appears by itself when "
          "two facing pins line up.",
          "Wähle {menu.elektro} > {menu.elektro.vpunkt} und setze einen Anschluss an die Oberkante und "
          "einen an die Unterkante. Gib ihnen die Namen 1 und 2. Leitungen enden an Anschlüssen; eine "
          "Leitung entsteht von selbst, wenn sich zwei zugewandte Anschlüsse treffen."),
         ziel=lambda: t._rect_menue("menu.elektro"))
    _tun(w, ("Add the device mask", "Die Gerätemaske setzen"),
         ("Choose {menu.elektro} > {menu.elektro.maske} and place the mask next to the symbol. It holds "
          "the fields IND (the device name), MAN (manufacturer), TYP (type) and PER (description), and REF "
          "fills itself in. Choose main device for a part like a lamp or coil, auxiliary device for a "
          "contact that belongs to a main device with the same name.",
          "Wähle {menu.elektro} > {menu.elektro.maske} und setze die Maske neben das Symbol. Sie enthält "
          "die Felder IND (Gerätename), MAN (Hersteller), TYP (Typ) und PER (Beschreibung), REF füllt "
          "sich selbst. Wähle Hauptgerät für ein Teil wie Lampe oder Spule, Hilfsgerät für einen Kontakt, "
          "der zu einem Hauptgerät mit demselben Namen gehört."),
         ziel=lambda: t._rect_menue("menu.elektro"))
    z = {}
    w.add(titel=_x("Create the device", "Das Gerät erzeugen"),
          text=_x("Select the symbol, both pins and the mask together. The selection window must also "
                  "cover the whole mask text, which sits to the left above the mask's anchor. Choose "
                  "{menu.elektro} > {menu.elektro.geraet_erzeugen}, click the base point and name it. "
                  "It becomes a block saved in the block folder.",
                  "Wähle Symbol, beide Anschlüsse und die Maske zusammen. Das Auswahlfenster muss auch "
                  "den ganzen Maskentext abdecken, der links über dem Ankerpunkt der Maske liegt. Wähle "
                  "{menu.elektro} > {menu.elektro.geraet_erzeugen}, klicke den Basispunkt und benenne es. "
                  "Es wird ein Block, der im Blockordner gespeichert ist."),
          ziel=lambda: t._rect_menue("menu.elektro"),
          vorher=lambda: z.update(n=_anz(t, BlockReferenz)),
          fertig=lambda: _anz(t, BlockReferenz) > z.get("n", 0),
          knoepfe=_ueberspringen())
    _tun(w, ("Place it as a device", "Als Gerät setzen"),
         ("Press I, open the block folder and double-click your device. RelayCAD asks for IND, MAN, TYP, "
          "PER and the pin names: enter H5 as IND. Run Project > Create / update documentation: H5 is in "
          "the device list, because it is a device like any library symbol.",
          "Drücke I, öffne den Blockordner und doppelklicke dein Gerät. RelayCAD fragt nach IND, MAN, TYP, "
          "PER und den Anschlussnamen: Trage H5 als IND ein. Starte Projekt > Dokumentation erzeugen / "
          "aktualisieren: H5 steht in der Geräteliste, denn es ist ein Gerät wie jedes Bibliothekssymbol."),
         ziel=lambda: t._rect_menue("menu.einfuegen"))
    w.info(("Main and auxiliary devices", "Haupt- und Hilfsgeräte"),
           ("Devices with the same IND belong together: the main device shows the sheets of its auxiliary "
            "devices in REF (those are the numbers you saw under coils), and each auxiliary device "
            "shows the main one. A device with several contacts is built as several auxiliary devices, "
            "one per contact. A variant is another look of the same device, for example a socket in four "
            "orientations.",
            "Geräte mit gleichem IND gehören zusammen: Das Hauptgerät zeigt in REF die Blätter seiner "
            "Hilfsgeräte (das sind die Zahlen, die du unter Spulen gesehen hast), und jedes "
            "Hilfsgerät zeigt das Hauptgerät. Ein Gerät mit mehreren Kontakten besteht aus mehreren "
            "Hilfsgeräten, eines je Kontakt. Eine Variante ist ein anderes Aussehen desselben Geräts, "
            "etwa eine Steckdose in vier Ausrichtungen."))
    w.ende(("Your own device", "Dein eigenes Gerät"),
           ("Next: single-pole drawings, the short way to draw a distribution.",
            "Als Nächstes: einpolige Darstellung, die kurze Art, eine Verteilung zu zeichnen."), 25)


# ================================================================== 24
@lektion(25, ("single-pole drawings", "Einpolige Darstellung"), ("single-pole drawings and poles",
                                                                  "Einpolige Darstellung und Polzahl"))
def l24(w):
    t = w.t
    w.intro(("Lesson 25: single-pole drawings", "Lektion 25: einpolige Darstellung"),
            ("A distribution board overview draws a three-phase feeder as one line. You use the single-pole "
             "library, learn what the single-pole tick does to the lists, and set the number of poles. "
             "About ten minutes.",
             "Eine Verteilungsübersicht zeichnet einen Drehstromabgang als eine Linie. Du nutzt die "
             "einpolige Bibliothek, lernst, was das Häkchen für einpolig mit den Listen macht, und stellst "
             "die Polzahl ein. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Single-pole overview", "Einpolige Übersicht")
    w.blockleiste()
    _tun(w, ("The single-pole library", "Die einpolige Bibliothek"),
         ("In the block browser open the folder \"12 Single-pole\". It holds circuit breaker, fuse, "
          "motor protection switch, RCD, motors, transformer and power supply as one-line symbols. "
          "Place a breaker, a motor protection switch and a motor on the sheet and join them with wires.",
          "Öffne im Blockbrowser den Ordner \"12 Single-pole\". Er enthält Leitungsschutzschalter, "
          "Sicherung, Motorschutzschalter, FI, Motoren, Transformator und Netzteil als einpolige "
          "Symbole. Setze einen Schalter, einen Motorschutzschalter und einen Motor aufs Blatt und "
          "verbinde sie mit Leitungen."),
         ziel=lambda: t._rect_blockleiste())
    _tun(w, ("Poles and the single-pole tick", "Pole und das Häkchen einpolig"),
         ("For your own device, double-click its mask and tick Single-pole representation. A symbol "
          "marked this way is not counted anywhere: not in the device list, parts list, terminal plan "
          "or net. The field Number of poles (for example 3 or 3+N) shows above the name. Give the "
          "single-pole symbol the same IND as its multi-pole twin so they match.",
          "Doppelklicke bei einem eigenen Gerät die Maske und hake Einpolige Darstellung an. Ein so "
          "markiertes Symbol wird nirgends gezählt: nicht in Geräteliste, Stückliste, Klemmenplan oder "
          "Netz. Das Feld \"Polzahl\" (zum Beispiel 3 oder 3+N) erscheint über dem Namen. Gib dem "
          "einpoligen Symbol dasselbe IND wie seinem mehrpoligen Zwilling, damit sie zusammenpassen."),
         ziel=lambda: t._rect_menue("menu.elektro"))
    w.info(("Count it once", "Einmal zählen"),
           ("A device drawn only single-pole appears in no list. Either draw it multi-pole somewhere, or "
            "tick \"Evaluate single-pole representation too\" in the documentation dialog; then "
            "single-pole symbols are counted, numbered and checked like normal ones. The symbols from "
            "the library use the attribute POLE (a stroke with the number) instead.",
            "Ein nur einpolig gezeichnetes Gerät erscheint in keiner Liste. Zeichne es irgendwo "
            "mehrpolig oder hake in der Dokumentation \"Einpolige Darstellung mitauswerten\" an; dann "
            "werden einpolige Symbole wie normale gezählt, nummeriert und geprüft. Die Bibliothekssymbole "
            "nutzen stattdessen das Attribut POLE (ein Strich mit der Zahl)."))
    w.ende(("Single-pole done", "Einpolig geschafft"),
           ("Next: function texts, terminal bridges and protective earth.",
            "Als Nächstes: Funktionstexte, Klemmenbrücken und Schutzleiter."), 26)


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
             ("Choose {menu.datei} > {menu.datei.export}. It writes the open drawing as DXF or DWG: from "
              "the model area the model, from a layout the sheet with frame and viewports. Pick the type "
              "DXF, a name and a folder you can find again.",
              "Wähle {menu.datei} > {menu.datei.export}. Es schreibt die offene Zeichnung als DXF oder "
              "DWG: aus dem Modellbereich das Modell, aus einem Layout das Blatt mit Rahmen und "
              "Ansichtsfenstern. Wähle den Typ DXF, einen Namen und einen Ordner, den du wiederfindest."),
             exportiert, vorher=lambda: z.update(t1=time.time()), ziel=lambda: t._rect_menue("menu.datei"))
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
