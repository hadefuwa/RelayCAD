"""relaycad_skin/lektionen_cad.py - the CAD tools series, lessons 21 to 29 (BSD-3-Clause).

Lessons for everything the program does besides the PLC-controls circuits of lessons 3 to 20:
the drawing and editing tools, layers and blocks, your own symbols, single-pole drawings,
function texts and bridges, file import and export, title block templates, installation and
floor plans, and the AI assistant bridge. They continue the same project, one sheet each.

The lessons are registered in the same tables as lessons 3 to 20 (lektionen_plc.LEKTIONEN ...);
this module only adds the new numbers and the list of tracks for the Help menu."""
from relaycad.model.core import (Bemassung, BlockReferenz, Kreis, Linie, Polylinie, Rechteck,
                                 Schraffur, Text)
from relaycad_skin.lektionen_plc import _x, lektion

SPUREN = (
    (("Drawing and editing", "Zeichnen und Bearbeiten"), (21, 22)),
    (("Symbols and drawing types", "Symbole und Zeichnungsarten"), (23, 24, 25)),
    (("Files and templates", "Dateien und Vorlagen"), (26, 27)),
    (("Installation and AI", "Installation und KI"), (28, 29)),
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
@lektion(21, ("drawing and editing tools", "Zeichen- und Bearbeitungswerkzeuge"),
         ("drawing and editing tools", "Zeichen- und Bearbeitungswerkzeuge"))
def l21(w):
    t = w.t
    w.intro(("Lesson 21: drawing and editing tools", "Lektion 21: Zeichen- und Bearbeitungswerkzeuge"),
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
            "Attribute."), 22)


# ================================================================== 22
@lektion(22, ("layers and blocks", "Ebenen und Blöcke"), ("layers, blocks and attributes",
                                                          "Ebenen, Blöcke und Attribute"))
def l22(w):
    t = w.t
    w.intro(("Lesson 22: layers, blocks and attributes", "Lektion 22: Ebenen, Blöcke und Attribute"),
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
            "machen."), 23)


# ================================================================== 23
@lektion(23, ("your own symbol", "Dein eigenes Symbol"), ("your own device symbol",
                                                           "Dein eigenes Gerätesymbol"))
def l23(w):
    t = w.t
    w.intro(("Lesson 23: your own symbol", "Lektion 23: dein eigenes Symbol"),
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
            "devices in REF (that is the contact mirror you saw under coils), and each auxiliary device "
            "shows the main one. A device with several contacts is built as several auxiliary devices, "
            "one per contact. A variant is another look of the same device, for example a socket in four "
            "orientations.",
            "Geräte mit gleichem IND gehören zusammen: Das Hauptgerät zeigt in REF die Blätter seiner "
            "Hilfsgeräte (das ist der Kontaktspiegel, den du unter Spulen gesehen hast), und jedes "
            "Hilfsgerät zeigt das Hauptgerät. Ein Gerät mit mehreren Kontakten besteht aus mehreren "
            "Hilfsgeräten, eines je Kontakt. Eine Variante ist ein anderes Aussehen desselben Geräts, "
            "etwa eine Steckdose in vier Ausrichtungen."))
    w.ende(("Your own device", "Dein eigenes Gerät"),
           ("Next: single-pole drawings, the short way to draw a distribution.",
            "Als Nächstes: einpolige Darstellung, die kurze Art, eine Verteilung zu zeichnen."), 24)


# ================================================================== 24
@lektion(24, ("single-pole drawings", "Einpolige Darstellung"), ("single-pole drawings and poles",
                                                                  "Einpolige Darstellung und Polzahl"))
def l24(w):
    t = w.t
    w.intro(("Lesson 24: single-pole drawings", "Lektion 24: einpolige Darstellung"),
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
            "Als Nächstes: Funktionstexte, Klemmenbrücken und Schutzleiter."), 25)


# ================================================================== 25
@lektion(25, ("function texts and PE", "Funktionstexte und PE"), ("function texts, bridges and PE nets",
                                                                  "Funktionstexte, Brücken und PE-Netze"))
def l25(w):
    t = w.t
    w.intro(("Lesson 25: function texts, bridges and PE", "Lektion 25: Funktionstexte, Brücken und PE"),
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
            "Als Nächstes: Zeichnungen in RelayCAD hinein- und herausbringen."), 26)


# ================================================================== 26
@lektion(26, ("import and export", "Import und Export"), ("import, export and backups",
                                                          "Import, Export und Sicherungen"))
def l26(w):
    t = w.t
    w.intro(("Lesson 26: import and export", "Lektion 26: Import und Export"),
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
            "Als Nächstes: dein eigener Schriftkopf, damit jedes Blatt den Rahmen deiner Firma trägt."), 27)


# ================================================================== 27
@lektion(27, ("title block templates", "Schriftkopf-Vorlagen"), ("title block templates",
                                                                   "Schriftkopf-Vorlagen"))
def l27(w):
    t = w.t
    w.intro(("Lesson 27: title block templates", "Lektion 27: Schriftkopf-Vorlagen"),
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
            "Als Nächstes: Installations- und Grundrisszeichnungen."), 28)


# ================================================================== 28
@lektion(28, ("installation and floor plan", "Installation und Grundriss"),
         ("installation and floor plan drawings", "Installations- und Grundrisszeichnungen"))
def l28(w):
    t = w.t
    w.intro(("Lesson 28: installation and floor plan", "Lektion 28: Installation und Grundriss"),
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
            "Zuletzt in dieser Reihe: die Brücke zu KI-Assistenten."), 29)


# ================================================================== 29
@lektion(29, ("AI assistants (MCP)", "KI-Assistenten (MCP)"), ("AI drawing assistants (MCP bridge)",
                                                                "KI-Zeichenassistenten (MCP-Brücke)"))
def l29(w):
    t = w.t
    w.intro(("Lesson 29: AI assistants", "Lektion 29: KI-Assistenten"),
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
