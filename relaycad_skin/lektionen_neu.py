"""relaycad_skin/lektionen_neu.py - series 3, the new features series, lessons 31 onward (BSD-3-Clause).

One lesson (sometimes two) per feature of docs/FEATURE_PLAN.md, written in the release that adds the
feature. The lessons register in the same tables as lessons 3 to 30 (lektionen_plc.LEKTIONEN ...);
this module adds the numbers and the tracks of the Help menu."""
import os
import sys

from relaycad.model.core import BlockReferenz
from relaycad_skin.lektionen import Geraet as G
from relaycad_skin.lektionen_cad import _anz, _fertig, _ueberspringen
from relaycad_skin.lektionen_plc import KONT, SCHUTZ, SPULE, _x, lektion


def _beispiel_aufruf():
    """How to run the example script (English, German): the installed program ships the scripting module and
    the examples in its folder "scripting"; from the source code the module is run directly."""
    if getattr(sys, "frozen", False):
        ordner = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(sys.executable)), "scripting")
        befehl = "python script_api.py number_all_sheets.py"
        return ('In a terminal, go to the folder "%s" and run: %s.' % (ordner, befehl),
                'Wechsle in einem Terminal in den Ordner "%s" und führe aus: %s.' % (ordner, befehl))
    befehl = "python -m relaycad.script_api examples/scripts/number_all_sheets.py"
    return "In a terminal run: %s." % befehl, "Führe in einem Terminal aus: %s." % befehl


SPUREN = (
    (("Symbols", "Symbole"), (31, 35)),
    (("Reuse", "Wiederverwenden"), (32, 36, 37, 38, 39)),
    (("Data and checks", "Daten und Prüfungen"), (33, 40, 41)),
    (("Panel and terminals", "Schaltschrank und Klemmen"), (42, 43)),
    (("Exchange", "Austausch"), (44, 45)),
    (("Automation", "Automatisierung"), (46,)),
    (("Fluid power", "Fluidtechnik"), (34,)),
    (("Editing", "Bearbeiten"), (47, 48, 49)),
)


# ================================================================== 30
@lektion(31, ("the new symbols", "Die neuen Symbole"), ("the new symbols", "Die neuen Symbole"))
def l30(w):
    t = w.t
    w.intro(("Lesson 31: the new symbols", "Lektion 31: die neuen Symbole"),
            ("Release 1.8.0 adds switches, protection devices and relays. You build a small timed-start "
             "circuit with them: a thermal-magnetic breaker, a key switch, a relay coil and a contact that "
             "closes after a delay. About ten minutes.",
             "Version 1.8.0 bringt Schalter, Schutzgeräte und Relais. Du baust damit einen kleinen "
             "Zeitstart-Stromkreis: Leitungsschutzschalter, Schlüsselschalter, Relaisspule und einen "
             "Kontakt, der verzögert schließt. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("New symbols", "Neue Symbole")
    w.blockleiste()
    spalte = [G(SCHUTZ, "Thermal-magnetic breaker 1-pole", "F30", "B10"),
              G(KONT, "Key switch NO", "S30"),
              G("04 Coils and actuators", "Relay coil", "K30")]
    w.geraete(spalte, (60.0, 110.0), 160.0)
    lampe = [G(KONT, "NO contact on-delay", "K30", spalte=1, neben=True),
             G(SPULE, "Indicator Lamp", "H30", "24 V", spalte=1)]
    w.geraete(lampe, (110.0,), 160.0)
    w.info(("What the new symbols are", "Was die neuen Symbole sind"),
           ("The thermal-magnetic breaker (F30) protects against overload and short circuit with one "
            "device. The key switch (S30) lets only authorised people start the circuit. The relay coil "
            "(K30) and its on-delay contact share the name K30: the contact closes a set time after the "
            "coil is energised. More new symbols are in the folders Contacts and switches, Protection, "
            "Coils and actuators and Relays and monitoring: foot, pull-cord, level and flow switches, "
            "moulded-case and arc-fault breakers, fuse switch-disconnectors, latching and solid-state "
            "relays, brake coil and a plug-in relay with its socket.",
            "Der Leitungsschutzschalter thermisch-magnetisch (F30) schützt mit einem Gerät vor Überlast "
            "und Kurzschluss. Der Schlüsselschalter (S30) lässt nur befugte Personen den Stromkreis "
            "starten. Relaisspule (K30) und ihr anzugsverzögerter Kontakt tragen denselben Namen K30: Der "
            "Kontakt schließt eine eingestellte Zeit nach dem Einschalten der Spule. Weitere neue Symbole "
            "liegen in den Ordnern Schalter, Schutz, Spulen und Relais: Fuß-, Zug-, Füllstands- und "
            "Strömungsschalter, Kompakt- und Brandschutzschalter, Sicherungslasttrennschalter, "
            "Stromstoß- und Halbleiterrelais, Bremsspule und ein Steckrelais mit Sockel."),
           ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6))
    w.felder(lampe[0], ("TYP",), ("Set the delay", "Die Verzögerung eintragen"),
             ("Double-click the contact K30 and enter 5 s as TYP: the delay lives in the device data, so "
              "it shows in the parts list.",
              "Doppelklicke den Kontakt K30 und trage 5 s als TYP ein: Die Verzögerung steht in den "
              "Gerätedaten und erscheint in der Stückliste."))
    w.bericht(["stueckliste"], ("List the parts", "Teile auflisten"))
    w.ende(("The new symbols work", "Die neuen Symbole funktionieren"),
           ("The new symbols are devices like any other: they appear in the lists and take part in the "
            "net list. The lessons that follow come with the features they teach.",
            "Die neuen Symbole sind Geräte wie alle anderen: Sie erscheinen in den Listen und nehmen am "
            "Netz teil. Die folgenden Lektionen kommen mit den Funktionen, die sie lehren."))


# ================================================================== 31
@lektion(32, ("macros: save and reuse a circuit", "Makros: einen Stromkreis speichern und wiederverwenden"),
         ("macros: save and reuse a circuit", "Makros: einen Stromkreis speichern und wiederverwenden"))
def l31(w):
    t = w.t
    w.intro(("Lesson 32: macros", "Lektion 32: Makros"),
            ("Motor 2 is built like motor 1. Instead of copying by hand you save the circuit once as a macro "
             "and insert it as often as you like: its devices are renumbered by themselves. About ten "
             "minutes.",
             "Motor 2 ist wie Motor 1 gebaut. Statt von Hand zu kopieren, speicherst du den Stromkreis einmal "
             "als Makro und fügst ihn so oft ein, wie du willst: Seine Geräte werden von selbst umnummeriert. "
             "Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Macros", "Makros")
    w.blockleiste()
    spalte = [G(KONT, "NO push-button switch", "S31"),
              G(KONT, "NO contact", "K31"),
              G(SPULE, "Coil", "K31")]
    w.geraete(spalte, (60.0,), 160.0)
    n0 = {}
    w.add(titel=_x("Select the circuit", "Den Stromkreis wählen"),
          text=_x("Drag a selection window around the push button, the contact and the coil, wires "
                   "included.",
                   "Ziehe ein Auswahlfenster um Taster, Kontakt und Spule, Leitungen eingeschlossen."),
          ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6),
          fertig=lambda: len(getattr(t.app, "auswahl", []) or []) >= 3,
          knoepfe=_ueberspringen())
    w.add(titel=_x("Save it as a macro", "Als Makro speichern"),
          text=_x("Choose {menu.bearbeiten} > {menu.bearbeiten.makro_speichern}, name it Motor start/stop and "
                   "answer No to the project folder question (macros for everyone on this PC go to the user "
                   "folder; macros for one project go to the project folder).",
                   "Wähle {menu.bearbeiten} > {menu.bearbeiten.makro_speichern}, nenne es Motor Start/Stopp "
                   "und antworte Nein auf die Frage nach dem Projektordner (Makros für alle an diesem PC "
                   "liegen im Benutzerordner, Makros für ein Projekt im Projektordner)."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          knoepfe=_fertig())
    w.add(titel=_x("Insert it again", "Erneut einfügen"),
          text=_x("Choose {menu.bearbeiten} > {menu.bearbeiten.makro_einfuegen}, pick Motor start/stop and "
                   "click a free spot to the right of the circuit.",
                   "Wähle {menu.bearbeiten} > {menu.bearbeiten.makro_einfuegen}, wähle Motor Start/Stopp "
                   "und klicke rechts neben den Stromkreis auf eine freie Stelle."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          vorher=lambda: n0.update(n=_anz(t, BlockReferenz)),
          fertig=lambda: _anz(t, BlockReferenz) >= n0.get("n", 0) + 3,
          knoepfe=_ueberspringen())
    w.info(("Devices renumber", "Geräte werden umnummeriert"),
           ("Look at the inserted contact and coil: they are called K32, not K31, and the contact still "
            "belongs to its coil. A macro keeps the wires and the layout; only the device numbers change. "
            "Macros can hold several sheets' worth of parts, but this version saves what is selected on one "
            "sheet. Page macros and variants follow in a later release.",
            "Sieh dir den eingefügten Kontakt und die Spule an: Sie heißen K32, nicht K31, und der Kontakt "
            "gehört weiter zu seiner Spule. Ein Makro behält die Leitungen und die Anordnung; nur die "
            "Gerätenummern ändern sich. Diese Version speichert, was auf einem Blatt gewählt ist. "
            "Seitenmakros und Varianten folgen in einer späteren Version."),
           ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6))
    w.ende(("Reuse is one click", "Wiederverwenden mit einem Klick"),
           ("Keep a folder of macros for the circuits you draw again and again; copying the folder shares "
            "it with colleagues.",
            "Halte einen Ordner mit Makros für die Stromkreise, die du immer wieder zeichnest; wer den "
            "Ordner kopiert, teilt ihn mit Kollegen."))


# ================================================================== 32
@lektion(33, ("the rule check", "Die Regelprüfung"), ("the rule check", "Die Regelprüfung"))
def l32(w):
    t = w.t
    w.intro(("Lesson 33: the rule check", "Lektion 33: die Regelprüfung"),
            ("The project check does more than look for open pins. It follows the wires and tells you when a "
             "contact has no coil, when two outputs drive one wire, when a motor has no protective device or "
             "when a part is rated for another voltage than its supply. You draw a circuit with one mistake, "
             "find it and fix it. About ten minutes.",
             "Die Projektprüfung sucht mehr als offene Anschlüsse. Sie folgt den Leitungen und meldet, wenn ein "
             "Kontakt keine Spule hat, zwei Ausgänge eine Leitung treiben, ein Motor kein Schutzgerät hat oder "
             "ein Teil für eine andere Spannung gebaut ist als seine Versorgung. Du zeichnest einen "
             "Stromkreis mit einem Fehler, findest ihn und behebst ihn. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Rule check", "Regelprüfung")
    w.blockleiste()
    spalte = [G(KONT, "NO push-button switch", "S32"),
              G(KONT, "NO contact", "K33"),
              G(SPULE, "Coil", "K32")]
    w.geraete(spalte, (60.0,), 160.0)
    w.info(("A circuit with one mistake", "Ein Stromkreis mit einem Fehler"),
           ("The coil is called K32, but the contact above it is called K33: it belongs to a coil that does "
            "not exist. In a real drawing such a slip often comes from copying a circuit and forgetting one "
            "name.",
            "Die Spule heißt K32, der Kontakt darüber aber K33: Er gehört zu einer Spule, die es nicht gibt. In "
            "einer echten Zeichnung entsteht so ein Fehler oft beim Kopieren eines Stromkreises, wenn ein "
            "Name vergessen wird."),
           ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6))
    w.info(("Run the project check", "Die Projektprüfung starten"),
           ("Choose {menu.projekt} > {menu.projekt.pruefen}. Under the warnings you find: Contact K33 has no "
            "coil or driving device with the same identifier, and Coil K32 has no contact. Double-click an "
            "entry to jump to the part.",
            "Wähle {menu.projekt} > {menu.projekt.pruefen}. Unter den Warnungen steht: Kontakt K33 hat keine "
            "Spule oder kein Antriebsgerät mit gleicher Kennzeichnung, und Spule K32 hat keinen Kontakt. Ein "
            "Doppelklick auf einen Eintrag springt zum Teil."),
           ziel=lambda: t._rect_menue(1))
    w.felder(spalte[1], ("IND",), ("Fix the name", "Den Namen berichtigen"),
             ("Double-click the contact and change its name to K32 so it belongs to the coil. Run the check "
              "again: both warnings are gone.",
              "Doppelklicke den Kontakt und ändere seinen Namen in K32, damit er zur Spule gehört. Starte die "
              "Prüfung erneut: Beide Warnungen sind weg."))
    w.info(("The rules", "Die Regeln"),
           ("The check dialog lists the net rules with a switch each: two supply potentials joined on one "
            "net (L1 with N, +24V with 0V), two outputs on one wire, a motor or load with no protective "
            "device in its feeder, a part whose rated voltage in the parts catalogue differs from the supply "
            "it sits on, and coils and contacts that do not pair. Mark a supply with a cross reference arrow "
            "named like the potential (+24V, 0V, L1, PE). Switch a rule off when a finding does not apply to "
            "your plant.",
            "Der Prüfdialog zeigt die Netzregeln mit je einem Schalter: zwei Versorgungspotentiale auf einem "
            "Netz (L1 mit N, +24V mit 0V), zwei Ausgänge auf einer Leitung, ein Motor oder Verbraucher ohne "
            "Schutzgerät im Abgang, ein Teil, dessen Nennspannung im Bauteilkatalog von der Versorgung "
            "abweicht, und Spulen und Kontakte, die nicht zusammenpassen. Eine Versorgung kennzeichnest du "
            "mit einem Querverweispfeil, der wie das Potential heißt (+24V, 0V, L1, PE). Schalte eine Regel "
            "aus, wenn ein Befund für deine Anlage nicht gilt."),
           ziel=lambda: t._rect_menue(1))
    w.ende(("Catch it before the panel builder does", "Vor dem Schaltschrankbauer finden"),
           ("Run the check before you print or hand a project over; it is much cheaper to find a missing "
            "coil on screen than in the cabinet.",
            "Starte die Prüfung, bevor du ein Projekt ausdruckst oder übergibst; eine fehlende Spule findet "
            "man am Bildschirm viel billiger als im Schaltschrank."))


# ================================================================== 33
FLUID = "16 Fluid power"


@lektion(34, ("a pneumatic circuit", "Ein Druckluft-Stromkreis"), ("a pneumatic circuit", "Ein Druckluft-Stromkreis"))
def l33(w):
    t = w.t
    w.intro(("Lesson 34: a pneumatic circuit", "Lektion 34: ein Druckluft-Stromkreis"),
            ("The library now has hydraulic and pneumatic symbols after ISO 1219. You place the parts of a small "
             "pneumatic circuit: a compressed-air supply, a 5/2 valve with solenoid and spring return, and a "
             "double-acting cylinder. About ten minutes.",
             "Die Bibliothek enthält jetzt hydraulische und pneumatische Symbole nach ISO 1219. Du setzt die Teile "
             "eines kleinen Druckluft-Stromkreises: eine Druckluftquelle, ein 5/2-Wegeventil mit Magnet und "
             "Federrückstellung und einen doppeltwirkenden Zylinder. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Pneumatics", "Pneumatik")
    w.blockleiste()
    reihe = [G(FLUID, "Pneumatic supply", "Q33"),
             G(FLUID, "Valve 5_2 solenoid spring", "Y33", spalte=1, neben=True),
             G(FLUID, "Double-acting cylinder", "M33", "32 x 100", spalte=2, neben=True)]
    w.geraete(reihe, (40.0, 100.0, 160.0), 120.0, draehte=False)
    w.info(("How to read the valve", "Das Ventil lesen"),
           ("A valve is a row of boxes, one per position. The box that touches the port lines is the rest "
            "position: here P goes to B and A vents through R, so the cylinder is retracted. When the solenoid "
            "(the box with the diagonal on the left) is energised the left box takes over: P goes to A and B "
            "vents through S. The zig-zag on the right is the return spring.",
            "Ein Ventil ist eine Reihe von Kästchen, eines je Schaltstellung. Das Kästchen, an dem die "
            "Anschlussleitungen sitzen, ist die Ruhestellung: Hier geht P nach B und A entlüftet über R, der "
            "Zylinder ist also eingefahren. Wird der Magnet (das Kästchen mit der Diagonalen links) erregt, "
            "übernimmt das linke Kästchen: P geht nach A und B entlüftet über S. Die Zickzacklinie rechts ist "
            "die Rückstellfeder."),
           ziel=lambda: t._rect_mm(*reihe[1].rahmen(), pad=6))
    w.info(("Connect the parts", "Die Teile verbinden"),
           ("Draw the lines with the wire tool: supply P to valve P, valve A to the cylinder port A (cap side), "
            "valve B to cylinder port B (rod side). Pneumatic lines connect pin to pin like wires. The project check leaves fluid parts out of its electrical rules, "
            "so a valve without a coil on the sheet is no mistake.",
            "Zeichne die Leitungen mit dem Leitungswerkzeug: Quelle P an Ventil P, Ventil A an Zylinderanschluss A "
            "(Kolbenseite), Ventil B an Zylinderanschluss B (Stangenseite). Druckluftleitungen verbinden Anschluss "
            "mit Anschluss wie Leitungen. Die Projektprüfung lässt "
            "Fluidteile bei ihren elektrischen Regeln aus; ein Ventil ohne Spule auf dem Blatt ist also kein Fehler."),
           ziel=lambda: t._rect_mm(*reihe[0].rahmen(), pad=6))
    w.felder(reihe[2], ("TYP",), ("Enter the size", "Die Größe eintragen"),
             ("Double-click the cylinder and enter its bore and stroke as TYP, for example 32 x 100. The size "
              "shows in the parts list like the type of any other device.",
              "Doppelklicke den Zylinder und trage Bohrung und Hub als TYP ein, zum Beispiel 32 x 100. Die Größe "
              "erscheint wie der Typ jedes anderen Geräts in der Stückliste."))
    w.ende(("Air and electricity on one sheet", "Luft und Strom auf einem Blatt"),
           ("Draw the solenoid Y33 as a coil in the electrical circuit with the same name: the valve and its "
            "coil belong together, just like a relay and its contacts.",
            "Zeichne den Magneten Y33 als Spule im Stromlaufplan mit demselben Namen: Ventil und Spule gehören "
            "zusammen, wie ein Relais und seine Kontakte."))


# ================================================================== 34
@lektion(35, ("your own symbol with the wizard", "Ein eigenes Symbol mit dem Assistenten"),
         ("your own symbol with the wizard", "Ein eigenes Symbol mit dem Assistenten"))
def l34(w):
    t = w.t
    w.intro(("Lesson 35: your own symbol with the wizard", "Lektion 35: ein eigenes Symbol mit dem Assistenten"),
            ("A part you need is not in the library. The symbol wizard builds it for you: you name the pins, it "
             "draws the body, puts the pins on the grid and adds the device mask. You make a small power supply "
             "with two inputs and two outputs. About ten minutes.",
             "Ein Teil, das du brauchst, fehlt in der Bibliothek. Der Symbol-Assistent baut es für dich: Du "
             "nennst die Anschlüsse, er zeichnet den Körper, setzt die Anschlüsse aufs Raster und fügt die "
             "Geräte-Maske hinzu. Du machst ein kleines Netzteil mit zwei Eingängen und zwei Ausgängen. "
             "Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Own symbol", "Eigenes Symbol")
    w.blockleiste()
    w.info(("Start the wizard", "Den Assistenten starten"),
           ("Choose {menu.bloecke} > {menu.bloecke.symass}. With nothing selected the wizard draws a new "
            "rectangle device from your pin lists.",
            "Wähle {menu.bloecke} > {menu.bloecke.symass}. Ist nichts gewählt, zeichnet der Assistent ein neues "
            "Rechteck-Gerät aus deinen Anschlusslisten."),
           ziel=lambda: t._rect_menue("menu.bloecke"))
    w.info(("Name the pins", "Die Anschlüsse nennen"),
           ("Enter L, N at the top and +, - at the bottom, separated by commas. Leave left and right empty. Type "
            "-G as the designation letter, keep the role Main device and give the label 24 V. Press OK.",
            "Trage oben L, N und unten +, - ein, durch Kommas getrennt. Links und rechts bleiben leer. Als "
            "Kennbuchstabe gibst du -G ein, die Rolle bleibt Hauptgerät, die Beschriftung ist 24 V. Bestätige "
            "mit OK."),
           ziel=lambda: t._rect_menue("menu.bloecke"))
    w.info(("Save it as a block", "Als Block speichern"),
           ("The wizard has drawn the body with its four pins and the mask and asks for the base point: click the "
            "middle of the box. Name the symbol Power supply 24 V and pick a folder; it is saved as a block file "
            "like every library symbol and appears in the block list.",
            "Der Assistent hat den Körper mit den vier Anschlüssen und der Maske gezeichnet und fragt nach dem "
            "Basispunkt: Klicke auf die Mitte des Kastens. Nenne das Symbol Netzteil 24 V und wähle einen "
            "Ordner; es wird wie jedes Bibliothekssymbol als Blockdatei gespeichert und erscheint in der "
            "Blockliste."),
           ziel=lambda: t._rect_menue("menu.bloecke"))
    w.info(("Your own drawing as the body", "Die eigene Zeichnung als Körper"),
           ("The wizard also works around a drawing: draw the outline you want with lines and arcs, select it and "
            "start the wizard again. Only the pins and the mask are added, and they land on the 2.5 mm grid so "
            "wires snap to them like to any other symbol.",
            "Der Assistent arbeitet auch um eine Zeichnung herum: Zeichne die gewünschte Form mit Linien und "
            "Bögen, wähle sie und starte den Assistenten erneut. Es kommen nur die Anschlüsse und die Maske "
            "hinzu, und sie liegen auf dem 2,5-mm-Raster, damit Leitungen wie bei jedem Symbol einrasten."),
           ziel=lambda: t._rect_menue("menu.bloecke"))
    w.ende(("A symbol library of your own", "Eine eigene Symbolbibliothek"),
           ("Keep your company's parts in one folder and copy it to your colleagues: the symbols work in every "
            "list, check and net like the ones that come with RelayCAD.",
            "Halte die Teile deiner Firma in einem Ordner und kopiere ihn zu den Kollegen: Die Symbole wirken "
            "in jeder Liste, Prüfung und jedem Netz wie die, die mit RelayCAD kommen."))


# ================================================================== 35 - 44: menu-guided lessons
def _menue_lektion(nr, kurz, titel, intro, blatt, schritte, ende_titel, ende_text):
    """Registers a lesson made of an intro, a sheet and explanatory steps that each point at a menu. `kurz`, `titel`,
    `intro`, `blatt`, `ende_titel` and `ende_text` are (English, German) pairs; `schritte` is [(title pair, text pair, menu key)]."""
    @lektion(nr, kurz, kurz)
    def lesson(w):
        t = w.t
        w.intro(titel, intro)
        w.projekt()
        w.blatt(*blatt)
        w.blockleiste()
        for st_titel, st_text, menue in schritte:
            w.info(st_titel, st_text, ziel=(lambda m=menue: t._rect_menue(m)))
        w.ende(ende_titel, ende_text)
    lesson.__name__ = "l%d" % nr
    return lesson


_menue_lektion(
    36, ("an I/O list becomes a PLC drawing", "Aus einer E/A-Liste wird ein SPS-Plan"),
    ("Lesson 36: an I/O list becomes a PLC drawing", "Lektion 36: aus einer E/A-Liste wird ein SPS-Plan"),
    ("The PLC programmer sent an I/O list as a CSV or Excel file: address, symbol, comment. Instead of typing "
     "every channel you import it. About ten minutes.",
     "Der SPS-Programmierer hat eine E/A-Liste als CSV- oder Excel-Datei geschickt: Adresse, Symbol, Kommentar. "
     "Statt jeden Kanal zu tippen, importierst du sie. Etwa zehn Minuten."),
    ("I/O list", "E/A-Liste"),
    [(("Import the list", "Die Liste importieren"),
      ("Choose {menu.projekt} > {menu.projekt.io} and pick the file. The columns are found by their headings "
       "(address, symbol, comment; the German and Spanish headings work too). Addresses like I0.3, Q1.7 or "
       "IW64 are read as digital or analogue inputs and outputs.",
       "Wähle {menu.projekt} > {menu.projekt.io} und die Datei. Die Spalten werden an ihren Überschriften "
       "erkannt (Adresse, Symbol, Kommentar; auch englische und spanische Überschriften). Adressen wie E0.3, "
       "A1.7 oder EW64 werden als digitale oder analoge Ein- und Ausgänge gelesen."), "menu.projekt"),
     (("Channels and modules", "Kanäle und Module"),
      ("Channels that already sit on a PLC module of the sheet get their symbol and comment. For channels "
       "without a module RelayCAD offers to place new modules: 16- and 8-channel digital modules and 4-channel "
       "analogue ones, as many as the list needs.",
       "Kanäle, die schon auf einem SPS-Modul des Blatts sitzen, bekommen Symbol und Kommentar. Für Kanäle "
       "ohne Modul bietet RelayCAD an, neue Module zu setzen: digitale mit 16 und 8 Kanälen und analoge mit "
       "4 Kanälen, so viele, wie die Liste braucht."), "menu.projekt"),
     (("After a change", "Nach einer Änderung"),
      ("When the list changes, import it again: only the channels whose text changed are touched, nothing is "
       "drawn twice. The PLC address report then agrees with the programme.",
       "Ändert sich die Liste, importiere sie erneut: Nur Kanäle, deren Text sich geändert hat, werden "
       "angefasst, nichts wird doppelt gezeichnet. Die SPS-Adressliste stimmt dann mit dem Programm überein."),
      "menu.projekt")],
    ("One list, one truth", "Eine Liste, eine Wahrheit"),
    ("The I/O list stays the master: import it again instead of editing channel texts by hand.",
     "Die E/A-Liste bleibt das Original: Importiere sie erneut, statt Kanaltexte von Hand zu ändern."))

_menue_lektion(
    37, ("from single-line to multi-line", "Vom einpoligen zum mehrpoligen Plan"),
    ("Lesson 37: from single-line to multi-line", "Lektion 37: vom einpoligen zum mehrpoligen Plan"),
    ("You draw the power distribution once, as a single-line overview, and let RelayCAD build the three-phase "
     "power circuit from it. About ten minutes.",
     "Du zeichnest die Energieverteilung einmal als einpolige Übersicht und lässt RelayCAD daraus den "
     "dreiphasigen Hauptstromkreis bauen. Etwa zehn Minuten."),
    ("Single-line", "Einpolig"),
    [(("Draw the overview", "Die Übersicht zeichnen"),
      ("Place the single-pole symbols from the folder 12 Single-pole (breaker, motor protection switch, motor) "
       "and join them with wires. Give each device its name: Q1, F1, M1.",
       "Setze die einpoligen Symbole aus dem Ordner 12 Single-pole (Leitungsschutzschalter, "
       "Motorschutzschalter, Motor) und verbinde sie mit Leitungen. Gib jedem Gerät seinen Namen: Q1, F1, M1."),
      "menu.projekt"),
     (("Generate the power circuit", "Den Hauptstromkreis erzeugen"),
      ("Choose {menu.projekt} > {menu.projekt.mehr}. A new sheet appears with the multi-pole symbols of every "
       "feeder, in the same order, wired pole by pole. The devices keep their names and values.",
       "Wähle {menu.projekt} > {menu.projekt.mehr}. Es entsteht ein neues Blatt mit den mehrpoligen Symbolen "
       "jedes Abgangs, in derselben Reihenfolge, polweise verdrahtet. Die Geräte behalten Namen und Werte."),
      "menu.projekt"),
     (("One device, two sheets", "Ein Gerät, zwei Blätter"),
      ("The single-pole symbols are marked, so a device shown on both sheets is counted once in the lists "
       "and the checks. Change a type on the overview and generate again.",
       "Die einpoligen Symbole sind gekennzeichnet, ein Gerät auf beiden Blättern wird in Listen und "
       "Prüfungen nur einmal gezählt. Ändere einen Typ in der Übersicht und erzeuge erneut."),
      "menu.projekt")],
    ("Draw once", "Einmal zeichnen"),
    ("The overview is the master of the power circuit: draw it first, generate the rest.",
     "Die Übersicht ist das Original des Hauptstromkreises: Erst zeichnen, dann den Rest erzeugen."))

_menue_lektion(
    38, ("plan first, then draw", "Erst planen, dann zeichnen"),
    ("Lesson 38: plan first, then draw", "Lektion 38: erst planen, dann zeichnen"),
    ("You list the devices of the machine before you draw a line: name, type, function. The list tells you "
     "what is still missing. About ten minutes.",
     "Du listest die Geräte der Maschine auf, bevor du eine Linie zeichnest: Name, Typ, Funktion. Die Liste "
     "zeigt dir, was noch fehlt. Etwa zehn Minuten."),
    ("Pre-planning", "Vorplanung"),
    [(("Fill the table", "Die Tabelle füllen"),
      ("Choose {menu.projekt} > {menu.projekt.vorplan} and add a row per device: name (K1), type "
       "(Contactor), function (main contactor) and optionally the symbol to use. A CSV file can be imported "
       "or exported.",
       "Wähle {menu.projekt} > {menu.projekt.vorplan} und lege je Gerät eine Zeile an: Name (K1), Typ "
       "(Schütz), Funktion (Hauptschütz) und optional das zu verwendende Symbol. Eine CSV-Datei lässt sich "
       "importieren und exportieren."), "menu.projekt"),
     (("Place from the list", "Aus der Liste setzen"),
      ("Select a row and press Place: RelayCAD starts inserting the planned symbol and fills in the name. The "
       "status column turns from open to drawn.",
       "Wähle eine Zeile und drücke Setzen: RelayCAD startet das Einfügen des geplanten Symbols und trägt den "
       "Namen ein. Die Statusspalte wechselt von offen auf gezeichnet."), "menu.projekt"),
     (("Let the check count", "Die Prüfung zählen lassen"),
      ("Run {menu.projekt} > {menu.projekt.pruefen}: devices that are planned but not drawn are warned about, "
       "and drawn main devices that are not in the plan are noted.",
       "Starte {menu.projekt} > {menu.projekt.pruefen}: Geräte, die geplant, aber nicht gezeichnet sind, "
       "werden gewarnt, und gezeichnete Hauptgeräte, die nicht im Plan stehen, werden vermerkt."),
      "menu.projekt")],
    ("Nothing forgotten", "Nichts vergessen"),
    ("Plan the parts first and the check tells you when the drawing is complete.",
     "Plane zuerst die Teile, dann sagt dir die Prüfung, wann die Zeichnung vollständig ist."))

_menue_lektion(
    39, ("systems and configurations", "Systeme und Konfigurationen"),
    ("Lesson 39: systems and configurations", "Lektion 39: Systeme und Konfigurationen"),
    ("A motor feeder looks the same every time. You save it once as a system with parameters, insert it as "
     "often as you need, and switch options of the machine on and off. About ten minutes.",
     "Ein Motorabgang sieht jedes Mal gleich aus. Du speicherst ihn einmal als System mit Parametern, fügst "
     "ihn beliebig oft ein und schaltest Optionen der Maschine ein und aus. Etwa zehn Minuten."),
    ("Systems", "Systeme"),
    [(("Save a system", "Ein System speichern"),
      ("Replace the number in the device names of the sheet with the placeholder N in curly brackets (the "
       "motor -M1 becomes -M plus the bracketed N, the breaker -Q1 likewise), then choose {menu.projekt} > "
       "{menu.projekt.sys} and save the sheet as a system. N is its parameter.",
       "Ersetze die Nummer in den Gerätenamen des Blatts durch den Platzhalter N in geschweiften Klammern (aus "
       "dem Motor -M1 wird -M plus das geklammerte N, ebenso beim Schalter -Q1), wähle dann {menu.projekt} > "
       "{menu.projekt.sys} und speichere das Blatt als System. N ist sein Parameter."),
      "menu.projekt"),
     (("Insert it", "Es einfügen"),
      ("Insert the system and enter N = 2: a new sheet appears with -M2 and -Q2. Insert it again with N = 3 "
       "and nothing is duplicated.",
       "Füge das System ein und gib N = 2 an: Es entsteht ein neues Blatt mit -M2 und -Q2. Füge es erneut mit "
       "N = 3 ein, nichts wird doppelt."), "menu.projekt"),
     (("Options", "Optionen"),
      ("Choose {menu.projekt} > {menu.projekt.konf}: define an option such as Conveyor 2, assign sheets to it "
       "and name a set of options. Printing the project leaves out the sheets of options that are switched off.",
       "Wähle {menu.projekt} > {menu.projekt.konf}: Lege eine Option wie Förderband 2 an, ordne ihr Blätter zu "
       "und benenne einen Satz von Optionen. Der Projektdruck lässt die Blätter ausgeschalteter Optionen weg."),
      "menu.projekt")],
    ("Design by building blocks", "Konstruieren mit Bausteinen"),
    ("Keep your systems in a folder and a new machine is a handful of insertions.",
     "Halte deine Systeme in einem Ordner, dann ist eine neue Maschine eine Handvoll Einfügungen."))

_menue_lektion(
    40, ("ratings, snapshots and revisions", "Kenndaten, Schnappschüsse und Revisionen"),
    ("Lesson 40: ratings, snapshots and revisions", "Lektion 40: Kenndaten, Schnappschüsse und Revisionen"),
    ("The parts catalogue knows more than order numbers: voltage, current, power and loss. And you can freeze "
     "the project before a change and compare it afterwards. About ten minutes.",
     "Der Bauteilkatalog kennt mehr als Bestellnummern: Spannung, Strom, Leistung und Verlust. Und du kannst "
     "das Projekt vor einer Änderung einfrieren und danach vergleichen. Etwa zehn Minuten."),
    ("Ratings and revisions", "Kenndaten und Revisionen"),
    [(("Ratings in the catalogue", "Kenndaten im Katalog"),
      ("Open {menu.projekt} > {menu.projekt.bauteile} and fill the columns voltage, current, power and loss "
       "for a type, written the way they are printed on the part (24 V, 16 A, 0,75 kW). The calculations and "
       "the rule check read them.",
       "Öffne {menu.projekt} > {menu.projekt.bauteile} und fülle die Spalten Spannung, Strom, Leistung und "
       "Verlust für einen Typ, so geschrieben, wie sie auf dem Teil stehen (24 V, 16 A, 0,75 kW). Die "
       "Berechnungen und die Regelprüfung lesen sie."), "menu.projekt"),
     (("Take a snapshot", "Einen Schnappschuss machen"),
      ("Choose {menu.projekt} > {menu.projekt.schnapp}, save a snapshot named Before rebuild, change the "
       "drawing, then compare the snapshot with the project as it is now: added, removed and changed elements "
       "are listed sheet by sheet. A snapshot can be put back.",
       "Wähle {menu.projekt} > {menu.projekt.schnapp}, speichere einen Schnappschuss Vor dem Umbau, ändere die "
       "Zeichnung und vergleiche den Schnappschuss mit dem Projekt von jetzt: Hinzugefügte, entfernte und "
       "geänderte Elemente stehen blattweise in der Liste. Ein Schnappschuss lässt sich zurückspielen."),
      "menu.projekt"),
     (("Revision list and cloud", "Revisionsliste und Wolke"),
      ("Fill the revision table in {menu.projekt} > {menu.projekt.eigenschaften}: it feeds the title block. "
       "Select the changed parts and choose {menu.projekt} > {menu.projekt.revmarke}: a cloud and a triangle "
       "with the last revision index mark the change.",
       "Fülle die Revisionstabelle unter {menu.projekt} > {menu.projekt.eigenschaften}: Sie speist das "
       "Schriftfeld. Wähle die geänderten Teile und {menu.projekt} > {menu.projekt.revmarke}: Eine Wolke und "
       "ein Dreieck mit dem letzten Revisionsindex kennzeichnen die Änderung."), "menu.projekt")],
    ("Every change has a trace", "Jede Änderung hinterlässt eine Spur"),
    ("Snapshot before big changes and mark every revision on the sheet.",
     "Mache vor großen Änderungen einen Schnappschuss und kennzeichne jede Revision auf dem Blatt."))

_menue_lektion(
    41, ("cable sizing and heat load", "Kabelquerschnitt und Wärmelast"),
    ("Lesson 41: cable sizing and heat load", "Lektion 41: Kabelquerschnitt und Wärmelast"),
    ("Two questions every panel builder asks: which cross-section does this motor cable need, and does the "
     "cabinet get too hot? About ten minutes. Both screens are design aids, not certified calculations.",
     "Zwei Fragen jedes Schaltschrankbauers: Welchen Querschnitt braucht dieses Motorkabel, und wird der Schrank "
     "zu heiß? Etwa zehn Minuten. Beide Fenster sind Auslegungshilfen, keine zertifizierten Berechnungen."),
    ("Calculations", "Berechnungen"),
    [(("Size a cable", "Ein Kabel auslegen"),
      ("Choose {menu.projekt} > {menu.projekt.kabel}. Enter the operating current, length, voltage, "
       "installation method, temperature and grouping. You get the smallest standard cross-section that carries "
       "the current with the derating and the voltage drop for the length.",
       "Wähle {menu.projekt} > {menu.projekt.kabel}. Gib Betriebsstrom, Länge, Spannung, Verlegeart, "
       "Temperatur und Häufung an. Du erhältst den kleinsten Normquerschnitt, der den Strom mit Belastbarkeits"
       "faktoren trägt, und den Spannungsfall für die Länge."), "menu.projekt"),
     (("Heat load of the cabinet", "Wärmelast des Schranks"),
      ("Choose {menu.projekt} > {menu.projekt.waerme}. The power losses of the parts list (from the catalogue "
       "ratings) are added and compared with what the walls of the chosen cabinet give off at your "
       "temperatures. If it is not enough, the cooling power still needed is shown.",
       "Wähle {menu.projekt} > {menu.projekt.waerme}. Die Verlustleistungen der Stückliste (aus den "
       "Katalog-Kenndaten) werden addiert und mit der Wärme verglichen, die die Wände des gewählten Schranks "
       "bei deinen Temperaturen abgeben. Reicht das nicht, wird die noch nötige Kühlleistung gezeigt."),
      "menu.projekt"),
     (("Check the result", "Das Ergebnis prüfen"),
      ("Types without a loss value are listed: fill them in the catalogue and calculate again. The tables "
       "live in a data file, so a different standard can replace them.",
       "Typen ohne Verlustwert werden aufgelistet: Trage sie im Katalog ein und rechne erneut. Die Tabellen "
       "liegen in einer Datendatei, eine andere Norm kann sie ersetzen."), "menu.projekt")],
    ("Numbers, not guesses", "Zahlen statt Schätzungen"),
    ("Keep the ratings in the catalogue and every calculation uses the same numbers.",
     "Halte die Kenndaten im Katalog, dann benutzt jede Berechnung dieselben Zahlen."))

_menue_lektion(
    42, ("terminal strips", "Klemmenleisten"),
    ("Lesson 42: terminal strips", "Lektion 42: Klemmenleisten"),
    ("A terminal strip X1 with PE, L1, L2, L3 and N, a few spare terminals, and one stacked terminal. About ten "
     "minutes.",
     "Eine Klemmenleiste X1 mit PE, L1, L2, L3 und N, ein paar Reserveklemmen und eine Mehrstockklemme. Etwa "
     "zehn Minuten."),
    ("Terminals", "Klemmen"),
    [(("A strip from a template", "Eine Leiste aus der Vorlage"),
      ("Choose {menu.projekt} > {menu.projekt.kvorl}, pick the template power (PE, L1, L2, L3, N), name the strip "
       "-X1 and ask for two reserve terminals. The strip is placed on the sheet, numbered, with the reserves "
       "marked.",
       "Wähle {menu.projekt} > {menu.projekt.kvorl}, nimm die Vorlage power (PE, L1, L2, L3, N), nenne die "
       "Leiste -X1 und verlange zwei Reserveklemmen. Die Leiste wird auf das Blatt gesetzt, nummeriert, die "
       "Reserven sind gekennzeichnet."), "menu.projekt"),
     (("Your own template", "Eine eigene Vorlage"),
      ("Select the terminals of a strip you like and save them as a template in the same dialog, so the next "
       "project starts with them.",
       "Wähle die Klemmen einer Leiste, die dir gefällt, und speichere sie im selben Dialog als Vorlage, damit "
       "das nächste Projekt damit beginnt."), "menu.projekt"),
     (("Stacked terminals", "Mehrstockklemmen"),
      ("Select two or three terminals and choose {menu.projekt} > {menu.projekt.stapel}: they become the levels "
       "of one terminal with the same strip and number, marked E2, E3 in the box. The terminal list shows "
       "them as 3, 3 (E2).",
       "Wähle zwei oder drei Klemmen und {menu.projekt} > {menu.projekt.stapel}: Sie werden zu den Ebenen "
       "einer Klemme mit derselben Leiste und Nummer, im Kasten mit E2, E3 gekennzeichnet. Die Klemmenliste "
       "zeigt sie als 3, 3 (E2)."), "menu.projekt"),
     (("Find anything", "Alles finden"),
      ("Choose {menu.projekt} > {menu.projekt.nav}: devices, terminals, cables and connectors of the whole "
       "project in one searchable list. A double click jumps to the symbol.",
       "Wähle {menu.projekt} > {menu.projekt.nav}: Geräte, Klemmen, Kabel und Stecker des ganzen Projekts in "
       "einer durchsuchbaren Liste. Ein Doppelklick springt zum Symbol."), "menu.projekt")],
    ("Strips in minutes", "Leisten in Minuten"),
    ("Templates and the navigator save the most time on projects with hundreds of terminals.",
     "Vorlagen und der Navigator sparen bei Projekten mit hunderten Klemmen die meiste Zeit."))

_menue_lektion(
    43, ("the panel builds itself", "Der Schaltschrank baut sich selbst"),
    ("Lesson 43: the panel builds itself", "Lektion 43: der Schaltschrank baut sich selbst"),
    ("From the circuit diagram you generate the panel layout, let the devices find their place on the mounting "
     "plate and get the wire list with lengths. About ten minutes.",
     "Aus dem Stromlaufplan erzeugst du den Aufbauplan, lässt die Geräte ihren Platz auf der Montageplatte "
     "finden und bekommst die Drahtliste mit Längen. Etwa zehn Minuten."),
    ("Panel", "Schaltschrank"),
    [(("Generate the panel layout", "Den Aufbauplan erzeugen"),
      ("Choose {menu.projekt} > {menu.projekt.panel}: every device of the diagram gets a footprint on a new panel "
       "sheet, named like the device. Footprints come from the parts catalogue (column footprint); devices "
       "without one get a box of a typical size.",
       "Wähle {menu.projekt} > {menu.projekt.panel}: Jedes Gerät des Plans bekommt einen Fußabdruck auf einem "
       "neuen Aufbaublatt, benannt wie das Gerät. Die Fußabdrücke kommen aus dem Bauteilkatalog (Spalte "
       "Fußabdruck); Geräte ohne einen bekommen einen Kasten üblicher Größe."), "menu.projekt"),
     (("Place on the plate", "Auf der Platte anordnen"),
      ("Choose {menu.projekt} > {menu.projekt.platte}: the footprints are arranged on the plate in rows with "
       "40 mm wiring ducts between them and 20 % spare room, devices of one group together.",
       "Wähle {menu.projekt} > {menu.projekt.platte}: Die Fußabdrücke werden in Reihen mit 40 mm "
       "Verdrahtungskanälen dazwischen und 20 % Reserve angeordnet, Geräte einer Gruppe zusammen."),
      "menu.projekt"),
     (("The wire list", "Die Drahtliste"),
      ("Choose {menu.projekt} > {menu.projekt.draht}: every wire with colour by potential, cross-section and an "
       "estimated length from the footprint positions, and the harness bundles. Export it as CSV for the "
       "machine that cuts the wires.",
       "Wähle {menu.projekt} > {menu.projekt.draht}: Jeder Draht mit Farbe nach Potential, Querschnitt und einer "
       "geschätzten Länge aus den Fußabdruckpositionen, dazu die Kabelbäume. Exportiere sie als CSV für die "
       "Maschine, die die Drähte ablängt."), "menu.projekt")],
    ("From diagram to cabinet", "Vom Plan zum Schrank"),
    ("Lengths are estimates (path along the plate plus loops): add your own margin for the final cut.",
     "Die Längen sind Schätzungen (Weg über die Platte plus Schlaufen): Rechne für den Zuschnitt deine eigene "
     "Zugabe dazu."))

_menue_lektion(
    44, ("one project in two languages", "Ein Projekt in zwei Sprachen"),
    ("Lesson 44: one project in two languages", "Lektion 44: ein Projekt in zwei Sprachen"),
    ("The customer wants the documents in Spanish. You keep one drawing and translate its texts. About ten "
     "minutes.",
     "Der Kunde will die Unterlagen auf Spanisch. Du behältst eine Zeichnung und übersetzt ihre Texte. Etwa "
     "zehn Minuten."),
    ("Languages", "Sprachen"),
    [(("Translate the texts", "Die Texte übersetzen"),
      ("Choose {menu.projekt} > {menu.projekt.uebers}: every free text of the project is listed with one "
       "column per language. Fill the new language, or export a CSV, have it translated and import it back.",
       "Wähle {menu.projekt} > {menu.projekt.uebers}: Jeder freie Text des Projekts steht mit einer Spalte je "
       "Sprache in der Tabelle. Fülle die neue Sprache, oder exportiere eine CSV, lass sie übersetzen und "
       "importiere sie zurück."), "menu.projekt"),
     (("Print in the language", "In der Sprache drucken"),
      ("Pick the language in the same dialog and print the project PDF ({menu.projekt} > "
       "{menu.projekt.drucken}): texts without a translation stay as they are. Only free texts are translated, "
       "not layouts or device fields.",
       "Wähle die Sprache im selben Dialog und drucke das Projekt-PDF ({menu.projekt} > "
       "{menu.projekt.drucken}): Texte ohne Übersetzung bleiben, wie sie sind. Übersetzt werden nur freie "
       "Texte, nicht Layouts oder Gerätefelder."), "menu.projekt"),
     (("A PDF you can click", "Ein PDF zum Klicken"),
      ("The project PDF has a bookmark per sheet in the PDF reader, and every cross-reference arrow is a link "
       "that jumps to the sheet it points to.",
       "Das Projekt-PDF hat im PDF-Leser ein Lesezeichen je Blatt, und jeder Querverweispfeil ist ein Link, "
       "der zum Blatt springt, auf das er zeigt."), "menu.projekt")],
    ("Same drawing, other reader", "Dieselbe Zeichnung, anderer Leser"),
    ("Keep the translation table in the project: the next change only needs the new texts translated.",
     "Behalte die Übersetzungstabelle im Projekt: Bei der nächsten Änderung müssen nur die neuen Texte "
     "übersetzt werden."))

_menue_lektion(
    45, ("catalogues, exchange and teamwork", "Kataloge, Austausch und Teamarbeit"),
    ("Lesson 45: catalogues, exchange and teamwork", "Lektion 45: Kataloge, Austausch und Teamarbeit"),
    ("Manufacturer data in, a neutral netlist out, and two people on one project without stepping on each "
     "other. About ten minutes.",
     "Herstellerdaten hinein, eine neutrale Netzliste hinaus, und zwei Personen an einem Projekt, ohne sich "
     "gegenseitig in die Quere zu kommen. Etwa zehn Minuten."),
    ("Exchange", "Austausch"),
    [(("Import a manufacturer catalogue", "Einen Herstellerkatalog importieren"),
      ("In {menu.projekt} > {menu.projekt.bauteile} use the import button with the CSV or JSON file of the "
       "manufacturer. Then select a device and choose {menu.projekt} > {menu.projekt.katteil}: pick the part "
       "and its type and manufacturer fill in.",
       "Nutze unter {menu.projekt} > {menu.projekt.bauteile} die Import-Schaltfläche mit der CSV- oder "
       "JSON-Datei des Herstellers. Wähle dann ein Gerät und {menu.projekt} > {menu.projekt.katteil}: Wähle das "
       "Teil, und Typ und Hersteller werden eingetragen."), "menu.projekt"),
     (("A neutral netlist", "Eine neutrale Netzliste"),
      ("Choose {menu.projekt} > {menu.projekt.netz_export} to write devices, pins and nets as XML that other "
       "tools can read. {menu.projekt} > {menu.projekt.netz_vergleich} compares the project with such a file and "
       "lists what differs.",
       "Wähle {menu.projekt} > {menu.projekt.netz_export}, um Geräte, Anschlüsse und Netze als XML zu "
       "schreiben, das andere Werkzeuge lesen können. {menu.projekt} > {menu.projekt.netz_vergleich} vergleicht "
       "das Projekt mit einer solchen Datei und listet die Unterschiede."), "menu.projekt"),
     (("Sheet locks", "Blattsperren"),
      ("Choose {menu.projekt} > {menu.projekt.sperren}: lock the sheet you are editing so a colleague sees who "
       "has it. The lock is advice, not a barrier, and runs out after twelve hours. To merge work, compare a "
       "sheet with a colleague's copy: {menu.projekt} > {menu.projekt.kopie_vergleich}.",
       "Wähle {menu.projekt} > {menu.projekt.sperren}: Sperre das Blatt, das du bearbeitest, damit ein "
       "Kollege sieht, wer es hat. Die Sperre ist ein Hinweis, keine Schranke, und läuft nach zwölf Stunden "
       "ab. Zum Zusammenführen vergleichst du ein Blatt mit der Kopie eines Kollegen: {menu.projekt} > "
       "{menu.projekt.kopie_vergleich}."), "menu.projekt")],
    ("Agree before you overwrite", "Absprechen vor dem Überschreiben"),
    ("Lock the sheet, work, unlock. Real-time editing by several people is not part of RelayCAD.",
     "Blatt sperren, arbeiten, freigeben. Gleichzeitiges Bearbeiten durch mehrere Personen in Echtzeit gibt es "
     "in RelayCAD nicht."))


_menue_lektion(
    46, ("scripting: a batch job", "Skripte: ein Stapelauftrag"),
    ("Lesson 46: scripting", "Lektion 46: Skripte"),
    ("A Python script drives the open RelayCAD window: it numbers the wires of every sheet and exports one PDF per "
     "sheet. About ten minutes; you need Python on your computer.",
     "Ein Python-Skript steuert das geöffnete RelayCAD-Fenster: Es nummeriert die Leitungen jedes Blatts und "
     "exportiert je Blatt ein PDF. Etwa zehn Minuten; du brauchst Python auf deinem Rechner."),
    ("Scripting", "Skripte"),
    [(("Switch the bridge on", "Die Schnittstelle einschalten"),
      ("Start RelayCAD with the option --bridge (or tick Allow AI drawing assistants in the installer). It "
       "listens on this computer only, on port 8765.",
       "Starte RelayCAD mit der Option --bridge (oder hake im Installer die KI-Zeichenassistenten an). Sie "
       "lauscht nur auf diesem Rechner, am Port 8765."), "menu.projekt"),
     (("Run an example", "Ein Beispiel ausführen"),
      ("%s The script finds a connection called rc and calls rc.fuer_jedes_blatt for every sheet; you watch "
       "the window work and can undo it." % _beispiel_aufruf()[0],
       "%s Das Skript findet eine Verbindung namens rc und ruft für jedes Blatt rc.fuer_jedes_blatt auf; du "
       "siehst dem Fenster zu und kannst alles rückgängig machen." % _beispiel_aufruf()[1]), "menu.projekt"),
     (("Write your own", "Ein eigenes schreiben"),
      ("Every bridge command is a method of rc, for example rc.place_symbol or rc.export_pdf. rc.befehle() "
       "lists them. A script runs with your rights: run only scripts you trust. docs/SCRIPTING.md has the "
       "full list.",
       "Jeder Schnittstellenbefehl ist eine Methode von rc, zum Beispiel rc.place_symbol oder rc.export_pdf. "
       "rc.befehle() listet sie auf. Ein Skript läuft mit deinen Rechten: Führe nur Skripte aus, denen du "
       "vertraust. docs/SCRIPTING.md hat die ganze Liste."), "menu.projekt")],
    ("Batch jobs", "Stapelaufträge"),
    ("Anything you do the same way on every sheet is a candidate for a script.",
     "Alles, was du auf jedem Blatt gleich machst, ist ein Kandidat für ein Skript."))


# ================================================================== 47 - 49: editing lessons
_menue_lektion(
    47, ("tidy a drawing quickly", "Eine Zeichnung schnell aufräumen"),
    ("Lesson 47: tidy a drawing quickly", "Lektion 47: eine Zeichnung schnell aufräumen"),
    ("Selecting, lining up and stacking many objects at once, instead of one by one. About ten minutes.",
     "Viele Objekte auf einmal auswählen, ausrichten und stapeln, statt eines nach dem anderen. Etwa zehn "
     "Minuten."),
    ("Tidy up", "Aufräumen"),
    [(("Select by kind", "Nach Art auswählen"),
      ("Choose {menu.bearbeiten} > {menu.bearbeiten.schnellauswahl}. It selects every object of one type, "
       "layer, colour or line type. Several criteria apply together, and you can select everything except the "
       "matches or add to the current selection. Try it on the layer of your devices.",
       "Wähle {menu.bearbeiten} > {menu.bearbeiten.schnellauswahl}. Sie wählt jedes Objekt einer Art, Ebene, "
       "Farbe oder Linienart. Mehrere Kriterien gelten zusammen, und du kannst alles außer den Treffern "
       "auswählen oder zur aktuellen Auswahl hinzufügen. Probiere es mit der Ebene deiner Geräte."),
      "menu.bearbeiten"),
     (("Line things up", "Objekte ausrichten"),
      ("Select at least two objects and open {menu.bearbeiten} > {menu.bearbeiten.ausrichten}. Align left, "
       "right, top or bottom moves them to that edge of the whole selection; the centre entries line them up "
       "on the middle of the selection.",
       "Wähle mindestens zwei Objekte und öffne {menu.bearbeiten} > {menu.bearbeiten.ausrichten}. Links, "
       "rechts, oben oder unten bündig verschiebt sie an diesen Rand der ganzen Auswahl; die Mitte-Einträge "
       "richten sie an der Mitte der Auswahl aus."),
      "menu.bearbeiten"),
     (("Align at two points", "An zwei Punkten ausrichten"),
      ("{menu.ausrichten.zwei_punkte} works like AutoCAD: select objects, then give a first source point and "
       "its destination, and a second pair. With one pair the objects simply move; with two they also rotate "
       "so the source line points along the destination line.",
       "{menu.ausrichten.zwei_punkte} arbeitet wie in AutoCAD: Wähle Objekte, dann einen ersten Quellpunkt und "
       "sein Ziel, und ein zweites Paar. Mit einem Paar werden die Objekte nur verschoben; mit zwei werden sie "
       "auch gedreht, sodass die Quelllinie entlang der Ziellinie zeigt."),
      "menu.bearbeiten"),
     (("Draw order", "Zeichenreihenfolge"),
      ("What lies on top follows the order of drawing: the last object drawn is on top. Select objects and "
       "choose {menu.bearbeiten} > {menu.bearbeiten.reihenfolge}: bring to front, bring forward, send backward "
       "or send to back. The order among the selected objects is kept.",
       "Was oben liegt, folgt der Zeichenreihenfolge: Das zuletzt gezeichnete Objekt liegt oben. Wähle Objekte "
       "und {menu.bearbeiten} > {menu.bearbeiten.reihenfolge}: ganz nach vorn, nach vorn, nach hinten oder "
       "ganz nach hinten. Die Reihenfolge unter den gewählten Objekten bleibt erhalten."),
      "menu.bearbeiten"),
     (("The manipulator", "Der Manipulator"),
      ("{menu.bearbeiten.manip} puts an axis cross on the selection. Click the red X arrow or the green Y "
       "arrow and the object moves only along that axis, even if the snap hits a point beside it; or type the "
       "distance. The yellow square moves it freely. Esc cancels.",
       "{menu.bearbeiten.manip} setzt ein Achsenkreuz auf die Auswahl. Klicke den roten X-Pfeil oder den "
       "grünen Y-Pfeil, und das Objekt bewegt sich nur entlang dieser Achse, auch wenn der Fang einen Punkt "
       "daneben trifft; oder tippe den Abstand. Das gelbe Quadrat verschiebt frei. Esc bricht ab."),
      "menu.bearbeiten")],
    ("Tidy in bulk", "Aufräumen im Ganzen"),
    ("Select by kind, line up, stack and nudge along one axis: the four moves that save most clicks.",
     "Nach Art wählen, ausrichten, stapeln und entlang einer Achse schieben: die vier Griffe, die am meisten "
     "Klicks sparen."))

_menue_lektion(
    48, ("take control of labels and numbers", "Beschriftungen und Nummern in die Hand nehmen"),
    ("Lesson 48: take control of labels and numbers",
     "Lektion 48: Beschriftungen und Nummern in die Hand nehmen"),
    ("RelayCAD places device texts and wire numbers automatically; here you move them where you want and keep "
     "them there. About ten minutes.",
     "RelayCAD setzt Gerätetexte und Drahtnummern automatisch; hier verschiebst du sie, wohin du willst, und "
     "lässt sie dort. Etwa zehn Minuten."),
    ("Labels and numbers", "Beschriftungen und Nummern"),
    [(("Move a text", "Einen Text verschieben"),
      ("The labels of terminals, masks, cables, pins and device blocks can be moved on their own. Select the "
       "object and drag the yellow grip at the text. For an inserted device the move applies to that one "
       "instance only.",
       "Die Beschriftungen von Klemmen, Masken, Kabeln, Anschlüssen und Geräteblöcken lassen sich einzeln "
       "verschieben. Wähle das Objekt und ziehe den gelben Griff am Text. Bei einem eingefügten Gerät gilt die "
       "Verschiebung nur für diese eine Instanz."), "menu.bearbeiten"),
     (("Put texts back", "Texte zurücksetzen"),
      ("Right-click the object and choose {menu.bearbeiten.texte_zuruecksetzen}: its texts return to their "
       "default position. Use it when you moved a label too far and want to start over.",
       "Klicke das Objekt mit der rechten Maustaste an und wähle {menu.bearbeiten.texte_zuruecksetzen}: Seine "
       "Texte kehren an die Standardposition zurück. Nutze es, wenn du eine Beschriftung zu weit "
       "verschoben hast und von vorn beginnen willst."), "menu.bearbeiten"),
     (("Number the wires", "Die Leitungen nummerieren"),
      ("Choose {menu.elektro} > Number wires. One number is given "
       "per potential, and running it again keeps the numbers.",
       "Wähle {menu.elektro} > Drahtnummern vergeben. Je Potential wird "
       "eine Nummer vergeben, und ein erneuter Lauf behält die Nummern."), "menu.elektro"),
     (("Lock a wire number", "Eine Drahtnummer sperren"),
      ("Edit a wire number text, then right-click it and choose {menu.elektro.nummer_sperren}: the edited "
       "number is applied to the whole wire and stays when you number the wires again. Right-click a locked "
       "number and choose {menu.elektro.nummer_entsperren} to give it back to the automatic numbering.",
       "Ändere den Text einer Drahtnummer, klicke ihn mit der rechten Maustaste an und wähle "
       "{menu.elektro.nummer_sperren}: Die geänderte Nummer gilt für die ganze Leitung und bleibt beim "
       "erneuten Nummerieren erhalten. Klicke eine gesperrte Nummer mit der rechten Maustaste an und wähle "
       "{menu.elektro.nummer_entsperren}, um sie wieder der automatischen Nummerierung zu überlassen."),
      "menu.elektro")],
    ("Labels stay where you put them", "Beschriftungen bleiben, wo du sie hinsetzt"),
    ("Move what is in the way, reset what you overdid, and lock the numbers a customer has already approved.",
     "Verschiebe, was im Weg ist, setze zurück, was du übertrieben hast, und sperre die Nummern, die ein Kunde "
     "schon freigegeben hat."))

_menue_lektion(
    49, ("edit like a draftsperson", "Bearbeiten wie ein Zeichner"),
    ("Lesson 49: edit like a draftsperson", "Lektion 49: bearbeiten wie ein Zeichner"),
    ("The 2D edit tools that reshape lines: change a length, round or cut a corner, and read a distance. About "
     "ten minutes.",
     "Die 2D-Werkzeuge, die Linien umformen: eine Länge ändern, eine Ecke abrunden oder abschrägen und einen "
     "Abstand ablesen. Etwa zehn Minuten."),
    ("Edit tools", "Bearbeitungswerkzeuge"),
    [(("Change a length", "Eine Länge ändern"),
      ("Choose {menu.bearbeiten} > {menu.bearbeiten.laenge}, click the line near the end that should change, "
       "then click the new end or type +5 to lengthen by 5, -5 to shorten by 5 or =50 to set the length to 50.",
       "Wähle {menu.bearbeiten} > {menu.bearbeiten.laenge}, klicke die Linie nahe dem Ende, das sich ändern "
       "soll, und klicke dann das neue Ende oder tippe +5 zum Verlängern um 5, -5 zum Verkürzen um 5 oder =50, "
       "um die Länge auf 50 zu setzen."), "menu.bearbeiten"),
     (("Round or cut a corner", "Eine Ecke abrunden oder abschrägen"),
      ("{menu.bearbeiten.abrunden} rounds the corner between two lines with an arc; "
       "{menu.bearbeiten.fase} cuts it with a straight bevel instead. Both are 2D tools and are greyed out "
       "in the 3D view.",
       "{menu.bearbeiten.abrunden} rundet die Ecke zwischen zwei Linien mit einem Bogen; "
       "{menu.bearbeiten.fase} schneidet sie stattdessen mit einer geraden Fase. Beide sind 2D-Werkzeuge und "
       "in der 3D-Ansicht grau."), "menu.bearbeiten"),
     (("Read a distance", "Einen Abstand ablesen"),
      ("{menu.bearbeiten.messen} gives the distance between two points without creating a dimension. In "
       "the 3D view it also shows dX, dY and dZ in the status bar.",
       "{menu.bearbeiten.messen} gibt den Abstand zweier Punkte an, ohne eine Bemaßung zu erzeugen. In der "
       "3D-Ansicht zeigt es zusätzlich dX, dY und dZ in der Statusleiste."), "menu.bearbeiten")],
    ("Reshape lines", "Linien umformen"),
    ("Length, corner and distance: the three small tools you reach for every day.",
     "Länge, Ecke und Abstand: die drei kleinen Werkzeuge, nach denen du jeden Tag greifst."))
