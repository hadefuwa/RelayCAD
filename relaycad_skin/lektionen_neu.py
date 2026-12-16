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

# ================================================================== 43 - 49: hands-on feature lessons
# Every feature step reads real program state (`fertig`) and has a "Skip this step" button.
import math
import shutil
import socket as _hz_socket
import time as _hz_zeit

from relaycad.common.i18n import tr as _hz_tr
from relaycad.model import sperren as _hz_SP
from relaycad.model import uebersetzung as _hz_UE
from relaycad.model.core import Bogen, Kreis, Linie, Rechteck, Text
from relaycad_skin import drahtnummern as _hz_DN
from relaycad_skin.lektionen import wert as _hz_wert
from relaycad_skin.lektionen_plc import ANTR, MOTOR


def _hz_schritt(w, titel, text, fertig, ziel=None, vorher=None, hinweis=None, dialog=None, knoepfe=None):
    """One verified step: titel, text and dialog are (English, German) pairs or functions that return the text."""
    st = dict(titel=_x(*titel), text=text if callable(text) else _x(*text), fertig=fertig,
              knoepfe=knoepfe if knoepfe is not None else _ueberspringen())
    if dialog is not None:
        st["dialog_text"] = dialog if callable(dialog) else _x(*dialog)
    if ziel is not None:
        st["ziel"] = ziel
    if vorher is not None:
        st["vorher"] = vorher
    if hinweis is not None:
        st["hinweis"] = hinweis
    w.add(**st)


def _hz_projekt(t):
    return getattr(t.app, "projekt", None)


def _hz_projektpfad(t, name):
    """A file in the project folder (just the name while there is no project)."""
    p = _hz_projekt(t)
    return os.path.join(p.ordner, name) if p is not None else name


def _hz_projekt_ordner(t):
    p = _hz_projekt(t)
    return p.ordner if p is not None else "."


def _hz_pdf_pfad(t):
    """The name the print dialog suggests for the project PDF."""
    p = _hz_projekt(t)
    return os.path.join(p.ordner, p.name + ".pdf") if p is not None else "project.pdf"


def _hz_pfad(t, name):
    """A file in the folder tutorial_files of the project folder, where the lessons put their sample files."""
    return _hz_projektpfad(t, os.path.join("tutorial_files", name))


def _hz_schreiben(t, name, inhalt, bom=True):
    """Writes a sample file (UTF-8; a table with a BOM so Excel opens it right, a script without)."""
    pfad = _hz_pfad(t, name)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        f.write(inhalt)
    return pfad


def _hz_neu(pfad, t0):
    """True when the file exists and was written after t0."""
    try:
        return os.path.isfile(pfad) and os.path.getmtime(pfad) >= t0 - 1.0
    except OSError:
        return False


def _hz_titel_offen(t):
    try:
        return [str(f.title()) for f in t._fremde_fenster()]
    except Exception:
        return []


def _hz_gesehen(t, z, schluessel, titel):
    """True once a window with this title has been open (titel is a function, so it follows the language)."""
    if not z.get(schluessel):
        try:
            z[schluessel] = titel() in _hz_titel_offen(t)
        except Exception:
            pass
    return bool(z.get(schluessel))


def _hz_texte(t):
    """The free texts (Text objects) of the sheet."""
    return [e for e in t._liste() if type(e) is Text]


def _hz_zoom(a, x1, y1, x2, y2):
    """Fits the box (drawing mm) into the drawing area."""
    try:
        a.canvas.update_idletasks()
        cw = a.canvas.winfo_width() or 900
        ch = a.canvas.winfo_height() or 600
        zoom = min(ch * 0.7 / max(y2 - y1, 20.0), cw * 0.6 / max(x2 - x1, 20.0), 8.0)
        a.view["zoom"] = zoom
        a.view["ox"] = cw * 0.4 - (x1 + x2) / 2 * zoom
        a.view["oy"] = ch * 0.45 + (y1 + y2) / 2 * zoom
        a.redraw()
    except Exception as ex:
        print(f"[RelayCAD] Lektion: Ansicht: {ex}")


# practice objects get their own colours, so a step can tell them apart whatever the user does to them
_HZ_ROT, _HZ_GRUEN, _HZ_BLAU = "#e03030", "#20a040", "#2060e0"
_HZ_GRAU, _HZ_ORANGE, _HZ_TUERKIS, _HZ_LILA = "#808080", "#ff8800", "#00a0a0", "#a040c0"


def _hz_farbig(a, farbe):
    kw = a._layer_daten()
    kw["farbe"], kw["eig_farbe"] = farbe, True
    return kw


def _hz_mit_farbe(t, klasse, farbe):
    return [e for e in t._liste() if isinstance(e, klasse) and getattr(e, "eig_farbe", False)
            and str(getattr(e, "farbe", "")).lower() == farbe]


def _hz_laenge(l):
    return math.hypot(l.x2 - l.x1, l.y2 - l.y1)


def _hz_uebung(w, titel, text, erzeuge, vorhanden, bereich):
    """A step with one button that sets out practice objects (a list made by erzeuge(app)); it is done when
    vorhanden() finds them."""
    t = w.t
    a = t.app

    def los():
        a._snapshot()
        a._ziel_liste().extend(erzeuge(a))
        _hz_zoom(a, *bereich)

    _hz_schritt(w, titel, text, vorhanden, ziel=lambda: t._rect_mm(*bereich, pad=4),
                knoepfe=[(_x("Set them out for me", "Für mich auslegen"), los)])


# ================================================================== 43
@lektion(43, ("the panel builds itself", "Der Schaltschrank baut sich selbst"),
         ("the panel builds itself", "Der Schaltschrank baut sich selbst"))
def l43(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 43: the panel builds itself", "Lektion 43: der Schaltschrank baut sich selbst"),
            ("The circuit diagram says how the parts connect; the panel builder needs to know where they sit. "
             "RelayCAD reads the diagram and prepares the panel for you: a footprint for every device, the "
             "footprints arranged on the mounting plate, and the list of wires to cut with their lengths. You "
             "place a small feeder (a breaker, a drive and a motor) and let the program do the rest. About ten "
             "minutes.",
             "Der Stromlaufplan sagt, wie die Teile verbunden sind; der Schaltschrankbauer muss wissen, wo sie "
             "sitzen. RelayCAD liest den Plan und bereitet den Aufbau vor: einen Fußabdruck für jedes Gerät, die "
             "auf der Montageplatte angeordneten Fußabdrücke und die Liste der abzulängenden Drähte mit ihren "
             "Längen. Du setzt einen kleinen Abgang (Schutzschalter, Umrichter und Motor) und lässt das Programm "
             "den Rest erledigen. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Panel", "Schaltschrank")
    w.blockleiste()
    p = [G(SCHUTZ, "Circuit breaker 3-pole", "Q43", "C16"), G(ANTR, "VFD power", "U43", "2.2 kW"),
         G(MOTOR, "Motor 3 phase with ground", "M43", "1.5 kW")]
    w.geraete(p, (60.0,), 170.0)

    def fussabdruecke():
        return [e for e in t._liste() if isinstance(e, BlockReferenz) and str(e.attribute.get("DEV", "")).strip()]

    def lage():
        return {str(e.attribute.get("DEV", "")): (e.x, e.y) for e in fussabdruecke()}

    z = {}
    _hz_schritt(w, ("Generate the panel layout", "Den Aufbauplan erzeugen"),
                ("Choose {menu.projekt} > {menu.projekt.panel}. RelayCAD reads every circuit sheet of the "
                 "project (the devices of earlier lessons too), adds a sheet of the type panel layout and puts "
                 "one footprint on it for each main device, named like the device. The footprint comes from the "
                 "footprint column of the parts catalogue, or else from a default for the kind of device: the "
                 "breaker gets a 3-pole breaker, the drive a drive. A device without a footprint, such as the "
                 "motor, is listed in a message instead. The sheet you see afterwards is the new panel sheet.",
                 "Wähle {menu.projekt} > {menu.projekt.panel}. RelayCAD liest jedes Stromlaufblatt des Projekts "
                 "(auch die Geräte früherer Lektionen), legt ein Blatt der Art Aufbauplan an und setzt für jedes "
                 "Hauptgerät einen Fußabdruck darauf, benannt wie das Gerät. Der Fußabdruck kommt aus der Spalte "
                 "Fußabdruck des Bauteilkatalogs, sonst aus einem Standard für die Geräteart: Der Schutzschalter "
                 "bekommt einen 3-poligen Schutzschalter, der Umrichter einen Umrichter. Ein Gerät ohne "
                 "Fußabdruck, etwa der Motor, wird stattdessen in einer Meldung aufgelistet. Das Blatt, das du "
                 "danach siehst, ist das neue Aufbaublatt."),
                lambda: len(fussabdruecke()) >= 2, ziel=lambda: t._rect_menue("menu.projekt"))
    _hz_schritt(w, ("Arrange it on the plate", "Auf der Platte anordnen"),
                ("Choose {menu.projekt} > {menu.projekt.platte}, pick a cabinet size and press "
                 "{dlg.platte.anordnen}. The footprints move onto the mounting plate rail by rail, with 40 mm "
                 "of wiring duct between the rails and 20 percent of every rail kept free. Footprints of one "
                 "circuit sheet stay together on a rail when they fit. What does not fit is reported, not "
                 "squeezed in.",
                 "Wähle {menu.projekt} > {menu.projekt.platte}, wähle eine Schrankgröße und drücke "
                 "{dlg.platte.anordnen}. Die Fußabdrücke wandern Schiene für Schiene auf die Montageplatte, mit "
                 "40 mm Verdrahtungskanal zwischen den Schienen und 20 Prozent freier Reserve je Schiene. "
                 "Fußabdrücke eines Stromlaufblatts bleiben auf einer Schiene zusammen, wenn sie passen. Was "
                 "nicht passt, wird gemeldet und nicht hineingequetscht."),
                lambda: _hz_gesehen(t, z, "platte", lambda: _hz_tr("dlg.platte.titel"))
                and any(abs(x - z.get("lage", {}).get(dev, (x, y))[0]) > 0.01
                        or abs(y - z.get("lage", {}).get(dev, (x, y))[1]) > 0.01 for dev, (x, y) in lage().items()),
                ziel=lambda: t._rect_menue("menu.projekt"),
                vorher=lambda: z.update(lage=lage(), platte=False),
                dialog=("Pick a cabinet size in the list and press {dlg.platte.anordnen}.",
                        "Wähle eine Schrankgröße in der Liste und drücke {dlg.platte.anordnen}."))
    z2 = {}
    _hz_schritt(w, ("Read the wire list", "Die Drahtliste lesen"),
                ("Choose {menu.projekt} > {menu.projekt.draht}: every wire of the diagram is listed with from, "
                 "to, cross-section, a colour by potential and an estimated length: the distance between the "
                 "two footprints along the ducts (across plus up) plus 100 mm of service loop at each end. A "
                 "wire to a device without a footprint, like the motor, gets no length. The second tab adds the "
                 "wires up per pair of devices: the bundles of a harness.",
                 "Wähle {menu.projekt} > {menu.projekt.draht}: Jeder Draht des Plans steht mit Von, Nach, "
                 "Querschnitt, einer Farbe nach Potential und einer geschätzten Länge in der Liste: der Abstand "
                 "der beiden Fußabdrücke entlang der Kanäle (quer plus hoch) plus 100 mm Schlaufe an jedem Ende. "
                 "Ein Draht zu einem Gerät ohne Fußabdruck, wie dem Motor, bekommt keine Länge. Die zweite "
                 "Registerkarte addiert die Drähte je Gerätepaar: die Bündel eines Kabelbaums."),
                lambda: _hz_gesehen(t, z2, "liste", lambda: _hz_tr("dlg.draht.titel")),
                ziel=lambda: t._rect_menue("menu.projekt"), vorher=lambda: z2.update(liste=False))
    z3 = {}
    _hz_schritt(w, ("Export it for the cutting machine", "Für die Ablängmaschine exportieren"),
                lambda: _x("In the wire list window press {dlg.draht.export} and save the file as wires.csv in "
                           "the project folder (%s). The file has one wire per row, separated by semicolons: "
                           "ready for a wire cutting machine or a spreadsheet. The lengths stay estimates."
                           % os.path.dirname(_hz_projektpfad(t, "wires.csv")),
                           "Drücke im Fenster der Drahtliste {dlg.draht.export} und speichere die Datei als "
                           "wires.csv im Projektordner (%s). Die Datei hat einen Draht je Zeile, durch "
                           "Semikolons getrennt: bereit für eine Ablängmaschine oder eine Tabelle. Die Längen "
                           "bleiben Schätzungen." % os.path.dirname(_hz_projektpfad(t, "wires.csv"))),
                lambda: _hz_neu(_hz_projektpfad(t, "wires.csv"), z3.get("t0", 0.0)),
                vorher=lambda: z3.update(t0=_hz_zeit.time()),
                dialog=("Name the file wires.csv and save it in the project folder.",
                        "Nenne die Datei wires.csv und speichere sie im Projektordner."))
    w.ende(("From diagram to cabinet", "Vom Plan zum Schrank"),
           ("Lengths are estimates (path along the plate plus loops): add your own margin for the final cut. "
            "Run the layout again after you add devices: footprints you already moved stay where they are.",
            "Die Längen sind Schätzungen (Weg über die Platte plus Schlaufen): Rechne für den Zuschnitt deine "
            "eigene Zugabe dazu. Starte den Aufbauplan nach neuen Geräten erneut: Fußabdrücke, die du schon "
            "verschoben hast, bleiben, wo sie sind."))


# ================================================================== 44
@lektion(44, ("one project in two languages", "Ein Projekt in zwei Sprachen"),
         ("one project in two languages", "Ein Projekt in zwei Sprachen"))
def l44(w):
    t = w.t
    w.intro(("Lesson 44: one project in two languages", "Lektion 44: ein Projekt in zwei Sprachen"),
            ("A customer abroad wants the documents in their own language, but you keep one drawing. RelayCAD "
             "collects the free texts of the project in a table with one column per language and prints the "
             "project PDF in the language you choose. You put two texts on a sheet, translate them by hand and "
             "from a file, and print. About ten minutes.",
             "Ein Kunde im Ausland will die Unterlagen in seiner Sprache, du behältst aber eine Zeichnung. "
             "RelayCAD sammelt die freien Texte des Projekts in einer Tabelle mit einer Spalte je Sprache und "
             "druckt das Projekt-PDF in der Sprache, die du wählst. Du setzt zwei Texte auf ein Blatt, "
             "übersetzt sie von Hand und aus einer Datei und druckst. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Languages", "Sprachen")
    t1 = _x("Emergency stop", "Not-Halt")
    t2 = _x("Motor feeder", "Motorabgang")
    fr1 = "Arrêt d'urgence"
    es = {t1: "Parada de emergencia", t2: "Salida de motor"}

    def tabelle():
        p = _hz_projekt(t)
        return _hz_UE.lesen(p.daten) if p is not None else {"sprachen": [], "tabelle": {}, "druck": ""}

    def texte_da():
        return {t1, t2} <= {e.inhalt for e in _hz_texte(t)}

    def setzen(a):
        daten = a._layer_daten()
        return [Text(40.0, 150.0, t1, 5.0, **daten), Text(40.0, 130.0, t2, 5.0, **daten)]

    _hz_uebung(w, ("Put two texts on the sheet", "Zwei Texte auf das Blatt setzen"),
               ("Press the button: it writes the texts \"%s\" and \"%s\" on the sheet, the kind of free text "
                "{menu.einfuegen} > {menu.einfuegen.text} makes. Only such texts are translated, not the "
                "fields inside device symbols." % (t1, t2),
                "Drücke den Knopf: Er schreibt die Texte \"%s\" und \"%s\" auf das Blatt, so einen freien Text "
                "macht {menu.einfuegen} > {menu.einfuegen.text}. Nur solche Texte werden übersetzt, nicht die "
                "Felder in Gerätesymbolen." % (t1, t2)),
               setzen, texte_da, (30.0, 120.0, 150.0, 165.0))

    def fr_da():
        u = tabelle()
        return "fr" in u["sprachen"] and bool(u["tabelle"].get(t1, {}).get("fr", "").strip())

    _hz_schritt(w, ("Add a language and translate", "Eine Sprache anlegen und übersetzen"),
                ("Choose {menu.projekt} > {menu.projekt.uebers}: the table lists every free text of the "
                 "project. Press {dlg.uebers.sprache_b}, type fr as the language code, then double-click the fr "
                 "cell in the row \"%s\" and type the French text, for example %s. Press {dlg.vorplan.ok}: the "
                 "table is kept in the project." % (t1, fr1),
                 "Wähle {menu.projekt} > {menu.projekt.uebers}: Die Tabelle listet jeden freien Text des "
                 "Projekts. Drücke {dlg.uebers.sprache_b}, tippe fr als Sprachkürzel, doppelklicke dann die "
                 "Zelle fr in der Zeile \"%s\" und tippe den französischen Text, zum Beispiel %s. Drücke "
                 "{dlg.vorplan.ok}: Die Tabelle bleibt im Projekt gespeichert." % (t1, fr1)),
                fr_da, ziel=lambda: t._rect_menue("menu.projekt"),
                dialog=("Press {dlg.uebers.sprache_b}, type fr, double-click the fr cell of \"%s\", type the text "
                        "and press {dlg.vorplan.ok}." % t1,
                        "Drücke {dlg.uebers.sprache_b}, tippe fr, doppelklicke die Zelle fr von \"%s\", tippe "
                        "den Text und drücke {dlg.vorplan.ok}." % t1))
    z = {}
    _hz_schritt(w, ("Send the table to a translator", "Die Tabelle an einen Übersetzer schicken"),
                lambda: _x("Open the table again and press {dlg.uebers.export_b}: the CSV file holds the source "
                           "texts and one column per language, separated by semicolons, so a translator can fill "
                           "it in a spreadsheet. Save it as for_translator.csv in %s, then press "
                           "{dlg.vorplan.ok}." % os.path.dirname(_hz_pfad(t, "for_translator.csv")),
                           "Öffne die Tabelle erneut und drücke {dlg.uebers.export_b}: Die CSV-Datei enthält die "
                           "Ausgangstexte und eine Spalte je Sprache, durch Semikolons getrennt, damit ein "
                           "Übersetzer sie in einer Tabellenkalkulation füllen kann. Speichere sie als "
                           "for_translator.csv in %s und drücke dann {dlg.vorplan.ok}."
                           % os.path.dirname(_hz_pfad(t, "for_translator.csv"))),
                lambda: _hz_neu(_hz_pfad(t, "for_translator.csv"), z.get("t0", 0.0)),
                ziel=lambda: t._rect_menue("menu.projekt"), vorher=lambda: z.update(t0=_hz_zeit.time()))

    def beispieldatei():
        _hz_schreiben(t, "translations_es.csv", "text;es\n%s;%s\n%s;%s\n" % (t1, es[t1], t2, es[t2]))

    def es_da():
        u = tabelle()
        return "es" in u["sprachen"] and all(u["tabelle"].get(q, {}).get("es", "").strip() for q in (t1, t2))

    _hz_schritt(w, ("Import a translation", "Eine Übersetzung importieren"),
                lambda: _x("A translator sends the table back. Press the button to write a sample file with a "
                           "Spanish column: %s. In the table press {dlg.uebers.import_b}, pick that file and "
                           "press {dlg.vorplan.ok}. A new column es appears; every filled cell of the file "
                           "replaces what the table had."
                           % _hz_pfad(t, "translations_es.csv"),
                           "Ein Übersetzer schickt die Tabelle zurück. Drücke den Knopf, um eine Beispieldatei "
                           "mit einer spanischen Spalte zu schreiben: %s. Drücke in der Tabelle "
                           "{dlg.uebers.import_b}, wähle die Datei und drücke {dlg.vorplan.ok}. Eine neue "
                           "Spalte es erscheint; jede gefüllte Zelle der Datei ersetzt, was die Tabelle hatte."
                           % _hz_pfad(t, "translations_es.csv")),
                es_da, ziel=lambda: t._rect_menue("menu.projekt"),
                knoepfe=[(_x("Write the sample file for me", "Beispieldatei für mich schreiben"), beispieldatei),
                         _ueberspringen()[0]])
    _hz_schritt(w, ("Choose the print language", "Die Druck-Sprache wählen"),
                ("Open the table once more, pick es in the field {dlg.uebers.druck} and press "
                 "{dlg.vorplan.ok}. This only decides what the project PDF prints: the drawing keeps its "
                 "original texts.",
                 "Öffne die Tabelle noch einmal, wähle es im Feld {dlg.uebers.druck} und drücke "
                 "{dlg.vorplan.ok}. Das bestimmt nur, was das Projekt-PDF druckt: Die Zeichnung behält ihre "
                 "ursprünglichen Texte."),
                lambda: tabelle()["druck"] != "", ziel=lambda: t._rect_menue("menu.projekt"))
    z2 = {}
    _hz_schritt(w, ("Print the project PDF", "Das Projekt-PDF drucken"),
                lambda: _x("Choose {menu.projekt} > {menu.projekt.drucken}, tick the sheets and press "
                           "{dlg.druck.pdf}, and save the file with the suggested name in the project folder (%s). "
                           "Texts that have a translation print in the chosen language, the others stay as "
                           "drawn. The PDF has a bookmark for every sheet, and a cross-reference arrow whose "
                           "partner sits on another sheet is a link that jumps there."
                           % _hz_projekt_ordner(t),
                           "Wähle {menu.projekt} > {menu.projekt.drucken}, hake die Blätter an und drücke "
                           "{dlg.druck.pdf} und speichere die Datei mit dem vorgeschlagenen Namen im "
                           "Projektordner (%s). Texte mit Übersetzung werden in der gewählten Sprache "
                           "gedruckt, die anderen bleiben wie gezeichnet. Das PDF hat ein Lesezeichen je Blatt, "
                           "und ein Querverweispfeil, dessen Gegenstück auf einem anderen Blatt liegt, ist ein "
                           "Link, der dorthin springt." % _hz_projekt_ordner(t)),
                lambda: _hz_neu(_hz_pdf_pfad(t), z2.get("t0", 0.0)) and texte_da(),
                ziel=lambda: t._rect_menue("menu.projekt"), vorher=lambda: z2.update(t0=_hz_zeit.time()))
    w.ende(("Same drawing, other reader", "Dieselbe Zeichnung, anderer Leser"),
           ("Keep the translation table in the project: the next change only needs the new texts translated.",
            "Behalte die Übersetzungstabelle im Projekt: Bei der nächsten Änderung müssen nur die neuen Texte "
            "übersetzt werden."))


# ================================================================== 45
def _hz_benutzer():
    return os.environ.get("USERNAME") or os.environ.get("USER") or "user"


@lektion(45, ("catalogues, exchange and teamwork", "Kataloge, Austausch und Teamarbeit"),
         ("catalogues, exchange and teamwork", "Kataloge, Austausch und Teamarbeit"))
def l45(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 45: catalogues, exchange and teamwork", "Lektion 45: Kataloge, Austausch und Teamarbeit"),
            ("Manufacturer data comes in as a catalogue file, other tools want a neutral netlist, and two people "
             "on one project folder must not overwrite each other. You import a catalogue, put a part on a "
             "device, export and compare a netlist, lock a sheet and compare it with a copy. About fifteen "
             "minutes.",
             "Herstellerdaten kommen als Katalogdatei, andere Werkzeuge wollen eine neutrale Netzliste, und zwei "
             "Personen im selben Projektordner dürfen sich nicht überschreiben. Du importierst einen Katalog, "
             "setzt ein Teil auf ein Gerät, exportierst und vergleichst eine Netzliste, sperrst ein Blatt und "
             "vergleichst es mit einer Kopie. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Exchange", "Austausch")
    w.blockleiste()
    q = G(SCHUTZ, "Circuit breaker 3-pole", "Q45")
    w.geraete([q, G(MOTOR, "Motor 3 phase", "M45")], (60.0,), 170.0)

    # ---- the catalogue
    def katalog_inhalt():
        return ("type;manufacturer;order number;description;symbol\n"
                "C16-3P;ACME Electric;AC-1603;Breaker 3-pole C16;Circuit breaker 3-pole\n"
                "C10-3P;ACME Electric;AC-1003;Breaker 3-pole C10;Circuit breaker 3-pole\n"
                "M-075;ACME Drives;AD-075;Motor 0.75 kW;Motor 3 phase\n")

    def katalog_schreiben():
        _hz_schreiben(t, "catalogue_sample.csv", katalog_inhalt())

    def katalog_da():
        p = _hz_projekt(t)
        typen = {str(e.get("typ", "")).strip().upper() for e in (p.daten.get("bauteile", []) if p else [])}
        return {"C16-3P", "C10-3P"} <= typen

    _hz_schritt(w, ("Import a manufacturer catalogue", "Einen Herstellerkatalog importieren"),
                lambda: _x("A manufacturer sends its parts as a CSV or JSON file with columns such as type, "
                           "manufacturer, order number, description and symbol (English or German names both "
                           "work). Press the button to write a small sample file: %s. Then choose "
                           "{menu.projekt} > {menu.projekt.bauteile}, press {dlg.bauteil.import}, pick the file "
                           "and press {dlg.ok}. Parts that are already in your catalogue stay as they are."
                           % _hz_pfad(t, "catalogue_sample.csv"),
                           "Ein Hersteller schickt seine Teile als CSV- oder JSON-Datei mit Spalten wie Typ, "
                           "Hersteller, Bestellnummer, Beschreibung und Symbol (englische und deutsche Namen "
                           "gehen beide). Drücke den Knopf, um eine kleine Beispieldatei zu schreiben: %s. Wähle "
                           "dann {menu.projekt} > {menu.projekt.bauteile}, drücke {dlg.bauteil.import}, wähle die "
                           "Datei und drücke {dlg.ok}. Teile, die schon in deinem Katalog stehen, bleiben, wie "
                           "sie sind." % _hz_pfad(t, "catalogue_sample.csv")),
                katalog_da, ziel=lambda: t._rect_menue("menu.projekt"),
                knoepfe=[(_x("Write the sample file for me", "Beispieldatei für mich schreiben"), katalog_schreiben),
                         _ueberspringen()[0]])

    def teil_gesetzt():
        b = q.finden(t)
        return b is not None and _hz_wert(b, "TYP") in ("C16-3P", "C10-3P") and _hz_wert(b, "MAN") == "ACME Electric"

    _hz_schritt(w, ("Put a catalogue part on a device", "Ein Katalogteil auf ein Gerät setzen"),
                ("Click the breaker Q45 to select it and choose {menu.projekt} > {menu.projekt.katteil}: the "
                 "list shows the parts whose symbol column fits the selected symbol (or is empty). Pick C16-3P "
                 "and press {dlg.kat.waehlen}: its type and manufacturer are written into the device fields.",
                 "Klicke den Schutzschalter Q45 an und wähle {menu.projekt} > {menu.projekt.katteil}: Die Liste "
                 "zeigt die Teile, deren Spalte Symbol zum gewählten Symbol passt (oder leer ist). Wähle C16-3P "
                 "und drücke {dlg.kat.waehlen}: Typ und Hersteller werden in die Gerätefelder geschrieben."),
                teil_gesetzt, ziel=lambda: t._rect_mm(*q.rahmen(), pad=6))

    # ---- the neutral netlist
    z = {}

    def netzliste_da():
        p = _hz_projekt(t)
        if p is None:
            return False
        try:
            return any(f.lower().endswith((".xml", ".net")) and _hz_neu(os.path.join(p.ordner, f), z.get("t0", 0.0))
                       for f in os.listdir(p.ordner))
        except OSError:
            return False

    _hz_schritt(w, ("Export a neutral netlist", "Eine neutrale Netzliste exportieren"),
                lambda: _x("Choose {menu.projekt} > {menu.projekt.netz_export} and save the file in the project "
                           "folder (%s) with the suggested name. It lists the devices with their pins and the "
                           "nets between them as XML, which other tools can read; a file name ending in .net "
                           "writes a KiCad netlist instead." % _hz_projekt_ordner(t),
                           "Wähle {menu.projekt} > {menu.projekt.netz_export} und speichere die Datei mit dem "
                           "vorgeschlagenen Namen im Projektordner (%s). Sie listet die Geräte mit ihren "
                           "Anschlüssen und die Netze dazwischen als XML, das andere Werkzeuge lesen können; ein "
                           "Dateiname mit der Endung .net schreibt stattdessen eine KiCad-Netzliste."
                           % _hz_projekt_ordner(t)),
                netzliste_da, ziel=lambda: t._rect_menue("menu.projekt"),
                vorher=lambda: z.update(t0=_hz_zeit.time()))
    z2 = {}
    _hz_schritt(w, ("Compare with a netlist", "Mit einer Netzliste vergleichen"),
                ("Choose {menu.projekt} > {menu.projekt.netz_vergleich} and pick the file you just exported. A "
                 "window lists what differs between the project and the file: devices only in one of them, and "
                 "pins or nets that differ. Right now it reports no differences. Delete the motor on the sheet "
                 "and compare again to see it listed as a device only in the file.",
                 "Wähle {menu.projekt} > {menu.projekt.netz_vergleich} und wähle die Datei, die du eben "
                 "exportiert hast. Ein Fenster listet, was sich zwischen Projekt und Datei unterscheidet: Geräte "
                 "nur in einem von beiden, und Anschlüsse oder Netze, die abweichen. Im Moment meldet es keine "
                 "Unterschiede. Lösche den Motor auf dem Blatt und vergleiche erneut: Er steht dann als Gerät "
                 "nur in der Datei."),
                lambda: _hz_gesehen(t, z2, "vergleich", lambda: _hz_tr("menu.projekt.netz_vergleich").rstrip(". ")),
                ziel=lambda: t._rect_menue("menu.projekt"), vorher=lambda: z2.update(vergleich=False))

    # ---- teamwork
    sperre = {}

    def eigene_sperren():
        p = _hz_projekt(t)
        if p is None:
            return []
        try:
            sp = _hz_SP.uebersicht(p.ordner, [b.datei for b in p.blaetter])
        except Exception:
            return []
        return [d for d, s in sp.items() if _hz_SP.eigene(s, _hz_benutzer())]

    def gesperrt():
        ok = bool(eigene_sperren())
        if ok:
            sperre["war"] = True
        return ok

    _hz_schritt(w, ("Lock the sheet you work on", "Das Blatt sperren, an dem du arbeitest"),
                ("Choose {menu.projekt} > {menu.projekt.sperren}, click the sheet in the list and press "
                 "{dlg.sperr.sperren}. A star after your name marks a lock that is yours. A colleague who "
                 "opens the sheet gets a note with your name; the lock is advice, not a barrier, and runs out "
                 "after twelve hours.",
                 "Wähle {menu.projekt} > {menu.projekt.sperren}, klicke das Blatt in der Liste an und drücke "
                 "{dlg.sperr.sperren}. Ein Stern hinter deinem Namen zeigt eine Sperre, die dir gehört. Ein "
                 "Kollege, der das Blatt öffnet, bekommt einen Hinweis mit deinem Namen; die Sperre ist ein "
                 "Hinweis, keine Schranke, und läuft nach zwölf Stunden ab."),
                gesperrt, ziel=lambda: t._rect_menue("menu.projekt"))
    _hz_schritt(w, ("Release the lock", "Die Sperre freigeben"),
                ("In the same window click the sheet and press {dlg.sperr.freigeben}. Always release a sheet "
                 "when you are done, so nobody has to wait for the twelve hours to pass.",
                 "Klicke im selben Fenster das Blatt an und drücke {dlg.sperr.freigeben}. Gib ein Blatt immer "
                 "frei, wenn du fertig bist, damit niemand die zwölf Stunden abwarten muss."),
                lambda: bool(sperre.get("war")) and not eigene_sperren(), ziel=lambda: t._rect_menue("menu.projekt"))

    def kopie_schreiben():
        p = _hz_projekt(t)
        if p is None:
            return
        a._blatt_sichern()
        quelle = p.blatt_pfad(p.aktiv)
        if not os.path.isfile(quelle):
            a._zeichnung_in_datei(quelle)
        os.makedirs(os.path.dirname(_hz_pfad(t, "sheet_copy.cadjson")), exist_ok=True)
        shutil.copyfile(quelle, _hz_pfad(t, "sheet_copy.cadjson"))

    z3 = {}
    _hz_schritt(w, ("Compare the sheet with a copy", "Das Blatt mit einer Kopie vergleichen"),
                lambda: _x("Press the button: it saves this sheet and writes a copy of it (%s). Now change the "
                           "sheet, for example move the breaker, then choose {menu.projekt} > "
                           "{menu.projekt.kopie_vergleich} and pick the copy. A message lists what differs "
                           "between your sheet and the copy: objects added, removed or changed. That is how you "
                           "merge a colleague's changes by hand."
                           % _hz_pfad(t, "sheet_copy.cadjson"),
                           "Drücke den Knopf: Er speichert dieses Blatt und schreibt eine Kopie davon (%s). "
                           "Ändere nun das Blatt, verschiebe zum Beispiel den Schutzschalter, wähle dann "
                           "{menu.projekt} > {menu.projekt.kopie_vergleich} und wähle die Kopie. Eine Meldung "
                           "listet, was sich zwischen deinem Blatt und der Kopie unterscheidet: hinzugefügte, "
                           "entfernte oder geänderte Objekte. So führst du die Änderungen eines Kollegen von "
                           "Hand zusammen." % _hz_pfad(t, "sheet_copy.cadjson")),
                lambda: _hz_gesehen(t, z3, "kopie", lambda: _hz_tr("menu.projekt.kopie_vergleich")),
                ziel=lambda: t._rect_menue("menu.projekt"), vorher=lambda: z3.update(kopie=False),
                knoepfe=[(_x("Write the copy for me", "Kopie für mich schreiben"), kopie_schreiben),
                         _ueberspringen()[0]])
    w.ende(("Agree before you overwrite", "Absprechen vor dem Überschreiben"),
           ("Lock the sheet, work, unlock. Real-time editing by several people is not part of RelayCAD.",
            "Blatt sperren, arbeiten, freigeben. Gleichzeitiges Bearbeiten durch mehrere Personen in Echtzeit gibt "
            "es in RelayCAD nicht."))


# ================================================================== 46
def _hz_bruecke_da():
    """True when something answers on the port of the automation bridge on this computer."""
    try:
        port = int(os.environ.get("RELAYCAD_BRIDGE_PORT", "8765") or 8765)
        _hz_socket.create_connection(("127.0.0.1", port), timeout=0.3).close()
        return True
    except (OSError, ValueError):
        return False


def _hz_skript_aufruf(pfad):
    """How to run a script (English, German): the installed program ships the scripting module in its folder
    "scripting"; from the source code the module is run from the RelayCAD folder."""
    if getattr(sys, "frozen", False):
        ordner = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(sys.executable)), "scripting")
        befehl = 'python script_api.py "%s"' % pfad
        return ('In a terminal, go to the folder "%s" and run: %s' % (ordner, befehl),
                'Wechsle in einem Terminal in den Ordner "%s" und führe aus: %s' % (ordner, befehl))
    befehl = 'python -m relaycad.script_api "%s"' % pfad
    return ("In a terminal in the RelayCAD folder run: %s" % befehl,
            "Führe in einem Terminal im RelayCAD-Ordner aus: %s" % befehl)


_HZ_STAPEL = '''"""Written by the RelayCAD tutorial: numbers the wires of every sheet and writes one PDF per sheet."""
import os
import sys

ziel = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "batch_pdfs")
os.makedirs(ziel, exist_ok=True)


def job(index, sheet):
    try:
        nets = len(rc.number_wires(start=1)["nets"])
    except RelayCADError as e:              # a sheet without wires has nothing to number
        if "no wires" not in str(e):
            raise
        nets = 0
    name = "%s %s.pdf" % (sheet["number"], sheet["name"].replace("/", "-"))
    try:
        rc.export_pdf(path=os.path.join(ziel, name), source="model")
    except RelayCADError as e:              # an empty sheet has nothing to print
        print("skipped", sheet["name"], e)
        return
    print("sheet", sheet["number"], sheet["name"], "-", nets, "wire numbers, PDF written")


rc.fuer_jedes_blatt(job)
rc.save_project()
print("done:", len(rc.blaetter()), "sheets")
'''

_HZ_NOTIZ = '''"""Written by the RelayCAD tutorial: draws a frame and a note on the sheet that is open."""
rc.draw_rectangle(x1=150, y1=20, x2=250, y2=40)
rc.draw_text(x=155, y=28, text="Drawn by a script", height=3.5)
print("drawn")
'''


@lektion(46, ("scripting: a batch job", "Skripte: ein Stapelauftrag"),
         ("scripting: a batch job", "Skripte: ein Stapelauftrag"))
def l46(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 46: scripting", "Lektion 46: Skripte"),
            ("A Python script drives the open RelayCAD window: it numbers the wires of every sheet and exports "
             "one PDF per sheet, then draws something of its own. You run two scripts that the lesson writes "
             "for you, and see their traces in the project. About ten minutes; you need Python on your "
             "computer.",
             "Ein Python-Skript steuert das geöffnete RelayCAD-Fenster: Es nummeriert die Leitungen jedes Blatts "
             "und exportiert je Blatt ein PDF, und zeichnet dann etwas Eigenes. Du führst zwei Skripte aus, die "
             "die Lektion für dich schreibt, und siehst ihre Spuren im Projekt. Etwa zehn Minuten; du brauchst "
             "Python auf deinem Rechner."))
    w.projekt()
    w.blatt("Scripting", "Skripte")
    w.blockleiste()
    ds = [G(SCHUTZ, "Circuit breaker 3-pole", "Q46"), G(MOTOR, "Motor 3 phase", "M46")]
    w.geraete(ds, (60.0,), 170.0)

    _hz_schritt(w, ("Switch the bridge on", "Die Schnittstelle einschalten"),
                ("A script talks to the open window through the automation bridge. It listens on this computer "
                 "only, on port 8765 (or the number in the environment variable RELAYCAD_BRIDGE_PORT). Start "
                 "RelayCAD with the option --bridge: start_relaycad.bat does that, or tick Allow AI drawing "
                 "assistants in the installer. If this step stays open, close RelayCAD, start it that way, "
                 "open the project again and begin the lesson once more.",
                 "Ein Skript spricht über die Automatisierungsschnittstelle mit dem geöffneten Fenster. Sie "
                 "lauscht nur auf diesem Rechner, am Port 8765 (oder der Nummer in der Umgebungsvariablen "
                 "RELAYCAD_BRIDGE_PORT). Starte RelayCAD mit der Option --bridge: start_relaycad.bat tut das, "
                 "oder hake im Installer die KI-Zeichenassistenten an. Bleibt dieser Schritt offen, schließe "
                 "RelayCAD, starte es so, öffne das Projekt erneut und beginne die Lektion noch einmal."),
                _hz_bruecke_da)

    z = {}

    def stapel_schreiben():
        _hz_schreiben(t, "batch_job.py", _HZ_STAPEL, bom=False)

    def pdfs_da():
        ordner = os.path.join(os.path.dirname(_hz_pfad(t, "batch_job.py")), "batch_pdfs")
        try:
            return any(f.lower().endswith(".pdf") and _hz_neu(os.path.join(ordner, f), z.get("t0", 0.0))
                       for f in os.listdir(ordner))
        except OSError:
            return False

    _hz_schritt(w, ("Run a batch job", "Einen Stapelauftrag ausführen"),
                lambda: _x("Press the button: it writes the script %s. %s. The script finds a connection called "
                           "rc and calls rc.fuer_jedes_blatt: for every sheet it numbers the wires "
                           "(rc.number_wires) and exports a PDF (rc.export_pdf) into the folder batch_pdfs next to "
                           "the script. Watch the window switch from sheet to sheet. A script runs with your "
                           "rights: run only scripts you trust."
                           % (_hz_pfad(t, "batch_job.py"), _hz_skript_aufruf(_hz_pfad(t, "batch_job.py"))[0]),
                           "Drücke den Knopf: Er schreibt das Skript %s. %s. Das Skript findet eine Verbindung "
                           "namens rc und ruft rc.fuer_jedes_blatt auf: Für jedes Blatt nummeriert es die "
                           "Leitungen (rc.number_wires) und exportiert ein PDF (rc.export_pdf) in den Ordner "
                           "batch_pdfs neben dem Skript. Sieh zu, wie das Fenster von Blatt zu Blatt wechselt. "
                           "Ein Skript läuft mit deinen Rechten: Führe nur Skripte aus, denen du vertraust."
                           % (_hz_pfad(t, "batch_job.py"), _hz_skript_aufruf(_hz_pfad(t, "batch_job.py"))[1])),
                pdfs_da, vorher=lambda: z.update(t0=_hz_zeit.time()),
                knoepfe=[(_x("Write the script for me", "Skript für mich schreiben"), stapel_schreiben),
                         _ueberspringen()[0]])

    def nummern_da():
        return any(isinstance(e, Text) and e.layer == _hz_DN.LAYER for e in t._liste())

    _hz_schritt(w, ("See what the script did", "Sehen, was das Skript getan hat"),
                ("Back in the window, look at the sheet of this lesson: the wires between the breaker and the "
                 "motor carry numbers now, written by rc.number_wires. The script also saved the project at "
                 "the end (rc.save_project).",
                 "Sieh im Fenster auf das Blatt dieser Lektion: Die Leitungen zwischen Schutzschalter und Motor "
                 "tragen jetzt Nummern, geschrieben von rc.number_wires. Das Skript hat am Ende auch das Projekt "
                 "gespeichert (rc.save_project)."),
                nummern_da, ziel=lambda: t._rect_mm(min(g.rahmen()[0] for g in ds), min(g.rahmen()[1] for g in ds),
                                        max(g.rahmen()[2] for g in ds), max(g.rahmen()[3] for g in ds), pad=4))

    def notiz_schreiben():
        _hz_schreiben(t, "draw_note.py", _HZ_NOTIZ, bom=False)

    def notiz_da():
        return any(e.inhalt == "Drawn by a script" for e in _hz_texte(t))

    _hz_schritt(w, ("Write your own", "Ein eigenes schreiben"),
                lambda: _x("Every bridge command is a method of rc, for example rc.draw_rectangle, "
                           "rc.draw_text or rc.place_symbol; rc.befehle() lists them all and docs/SCRIPTING.md "
                           "explains them. Press the button to write a second script, %s, then run it the same "
                           "way: %s. It draws a frame and a note on the sheet that is open. Press Ctrl+Z "
                           "afterwards if you want it gone."
                           % (_hz_pfad(t, "draw_note.py"), _hz_skript_aufruf(_hz_pfad(t, "draw_note.py"))[0]),
                           "Jeder Schnittstellenbefehl ist eine Methode von rc, zum Beispiel rc.draw_rectangle, "
                           "rc.draw_text oder rc.place_symbol; rc.befehle() listet sie alle auf, und "
                           "docs/SCRIPTING.md erklärt sie. Drücke den Knopf, um ein zweites Skript zu schreiben, "
                           "%s, und führe es genauso aus: %s. Es zeichnet einen Rahmen und eine Notiz auf das "
                           "geöffnete Blatt. Drücke danach Strg+Z, wenn du es wieder weghaben willst."
                           % (_hz_pfad(t, "draw_note.py"), _hz_skript_aufruf(_hz_pfad(t, "draw_note.py"))[1])),
                notiz_da, knoepfe=[(_x("Write the script for me", "Skript für mich schreiben"), notiz_schreiben),
                                   _ueberspringen()[0]])
    w.ende(("Batch jobs", "Stapelaufträge"),
           ("Anything you do the same way on every sheet is a candidate for a script.",
            "Alles, was du auf jedem Blatt gleich machst, ist ein Kandidat für ein Skript."))


# ================================================================== 47
@lektion(47, ("tidy a drawing quickly", "Eine Zeichnung schnell aufräumen"),
         ("tidy a drawing quickly", "Eine Zeichnung schnell aufräumen"))
def l47(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 47: tidy a drawing quickly", "Lektion 47: eine Zeichnung schnell aufräumen"),
            ("Selecting, lining up and stacking many objects at once, instead of one by one. The lesson sets out "
             "a few practice objects: three coloured rectangles, a few lines and a circle. You select by kind, "
             "line things up, stack them and move one along an axis. About fifteen minutes.",
             "Viele Objekte auf einmal auswählen, ausrichten und stapeln, statt eines nach dem anderen. Die "
             "Lektion legt ein paar Übungsobjekte aus: drei farbige Rechtecke, einige Linien und einen Kreis. Du "
             "wählst nach Art, richtest aus, stapelst und verschiebst eines entlang einer Achse. Etwa fünfzehn "
             "Minuten."))
    w.projekt()
    w.blatt("Tidy up", "Aufräumen")
    bereich = (30.0, 55.0, 250.0, 170.0)

    def objekte(app):
        f = lambda farbe: _hz_farbig(app, farbe)
        return [Rechteck(40.0, 110.0, 80.0, 150.0, **f(_HZ_ROT)),
                Rechteck(65.0, 90.0, 105.0, 130.0, **f(_HZ_GRUEN)),
                Rechteck(90.0, 70.0, 130.0, 110.0, **f(_HZ_BLAU)),
                Linie(45.0, 160.0, 125.0, 160.0, **f(_HZ_GRAU)),
                Linie(35.0, 60.0, 75.0, 60.0, **f(_HZ_GRAU)),
                Linie(135.0, 120.0, 165.0, 150.0, **f(_HZ_GRAU)),
                Linie(170.0, 65.0, 200.0, 65.0, **f(_HZ_ORANGE)),
                Linie(170.0, 90.0, 200.0, 120.0, **f(_HZ_TUERKIS)),
                Kreis(235.0, 130.0, 8.0, **f(_HZ_LILA))]

    def rechtecke():
        r = [_hz_mit_farbe(t, Rechteck, f) for f in (_HZ_ROT, _HZ_GRUEN, _HZ_BLAU)]
        return [x[0] for x in r] if all(r) else None

    def alles_da():
        return (rechtecke() is not None and len(_hz_mit_farbe(t, Linie, _HZ_GRAU)) >= 3
                and bool(_hz_mit_farbe(t, Linie, _HZ_ORANGE)) and bool(_hz_mit_farbe(t, Linie, _HZ_TUERKIS))
                and bool(_hz_mit_farbe(t, Kreis, _HZ_LILA)))

    _hz_uebung(w, ("Set out the practice objects", "Die Übungsobjekte auslegen"),
               ("Press the button. The sheet gets a red, a green and a blue rectangle, five lines (three grey, "
                "one orange, one teal) and a purple circle. They lie in a mess on purpose.",
                "Drücke den Knopf. Das Blatt bekommt ein rotes, ein grünes und ein blaues Rechteck, fünf Linien "
                "(drei graue, eine orange, eine türkisfarbene) und einen lila Kreis. Sie liegen mit Absicht "
                "durcheinander."),
               objekte, alles_da, bereich)

    # ---- quick select
    def nur_linien():
        linien = [e for e in t._liste() if getattr(e, "typ", "") == "linie"]
        sel = list(getattr(a, "auswahl", []) or [])
        return (len(linien) >= 5 and len(sel) == len(linien)
                and all(any(s is e for e in linien) for s in sel))

    _hz_schritt(w, ("Select by kind", "Nach Art auswählen"),
                ("Choose {menu.bearbeiten} > {menu.bearbeiten.schnellauswahl}. In the list of object types pick "
                 "linie (that is the internal name of a line; rectangles are rechteck, circles kreis) and press "
                 "{dlg.ok}. All five lines are selected, wherever they lie. You can also filter by layer, colour "
                 "or line type; the criteria apply together. A tick box selects everything except the matches, "
                 "another adds the matches to the current selection.",
                 "Wähle {menu.bearbeiten} > {menu.bearbeiten.schnellauswahl}. Wähle in der Liste der "
                 "Objektarten linie (so heißt eine Linie intern; Rechtecke heißen rechteck, Kreise kreis) und "
                 "drücke {dlg.ok}. Alle fünf Linien sind gewählt, wo sie auch liegen. Du kannst auch nach "
                 "Ebene, Farbe oder Linienart filtern; die Kriterien gelten zusammen. Ein Häkchen wählt alles "
                 "außer den Treffern, ein anderes fügt die Treffer der aktuellen Auswahl hinzu."),
                nur_linien, ziel=lambda: t._rect_menue("menu.bearbeiten"),
                dialog=("Pick linie in the list of object types and press {dlg.ok}.",
                        "Wähle linie in der Liste der Objektarten und drücke {dlg.ok}."))

    # ---- align
    def links_buendig():
        r = rechtecke()
        return r is not None and max(e.bbox()[0] for e in r) - min(e.bbox()[0] for e in r) < 0.01

    def oben_buendig():
        r = rechtecke()
        return r is not None and max(e.bbox()[3] for e in r) - min(e.bbox()[3] for e in r) < 0.01

    _hz_schritt(w, ("Line up the left edges", "Die linken Kanten ausrichten"),
                ("Drag a selection window from left to right around the three rectangles (only objects that "
                 "lie fully inside are picked), then choose {menu.bearbeiten} > {menu.bearbeiten.ausrichten} > "
                 "{menu.ausrichten.links}. Every object moves sideways until its left edge sits on the left "
                 "edge of the whole selection.",
                 "Ziehe ein Auswahlfenster von links nach rechts um die drei Rechtecke (nur Objekte, die ganz "
                 "darin liegen, werden gewählt) und wähle {menu.bearbeiten} > {menu.bearbeiten.ausrichten} > "
                 "{menu.ausrichten.links}. Jedes Objekt wandert zur Seite, bis seine linke Kante auf der "
                 "linken Kante der ganzen Auswahl liegt."),
                links_buendig, ziel=lambda: t._rect_mm(30, 65, 135, 155, pad=2))
    _hz_schritt(w, ("Line up the tops", "Die Oberkanten ausrichten"),
                ("With the three rectangles still selected (select them again if not) choose "
                 "{menu.bearbeiten} > {menu.bearbeiten.ausrichten} > {menu.ausrichten.oben}. Right, bottom and "
                 "the two centre entries work the same way.",
                 "Wähle bei weiter gewählten Rechtecken (sonst wähle sie erneut) {menu.bearbeiten} > "
                 "{menu.bearbeiten.ausrichten} > {menu.ausrichten.oben}. Rechts, unten und die beiden "
                 "Mitte-Einträge arbeiten genauso."),
                oben_buendig, ziel=lambda: t._rect_menue("menu.bearbeiten"))

    # ---- align at two points
    def auf_linie():
        o, g = _hz_mit_farbe(t, Linie, _HZ_ORANGE), _hz_mit_farbe(t, Linie, _HZ_TUERKIS)
        if not o or not g:
            return False
        l, z = o[0], g[0]
        dl, dz = (l.x2 - l.x1, l.y2 - l.y1), (z.x2 - z.x1, z.y2 - z.y1)
        nl, nz = math.hypot(*dl), math.hypot(*dz)
        if nl < 1e-6 or nz < 1e-6:
            return False
        parallel = abs(dl[0] * dz[1] - dl[1] * dz[0]) / (nl * nz) < 0.02
        am_start = min(math.hypot(l.x1 - z.x1, l.y1 - z.y1), math.hypot(l.x2 - z.x1, l.y2 - z.y1)) < 0.6
        return parallel and am_start

    _hz_schritt(w, ("Align at two points", "An zwei Punkten ausrichten"),
                ("Lay the orange line onto the teal one. Select only the orange line and choose "
                 "{menu.bearbeiten} > {menu.bearbeiten.ausrichten} > {menu.ausrichten.zwei_punkte}. With the "
                 "object snap on (F3) click: the left end of the orange line, the left end of the teal line (its "
                 "destination), the right end of the orange line, the right end of the teal line. Answer the "
                 "question about scaling with No. One pair of points only moves the objects; the second pair "
                 "also turns them so the source line points along the destination line.",
                 "Lege die orange Linie auf die türkisfarbene. Wähle nur die orange Linie und wähle "
                 "{menu.bearbeiten} > {menu.bearbeiten.ausrichten} > {menu.ausrichten.zwei_punkte}. Klicke bei "
                 "eingeschaltetem Objektfang (F3): das linke Ende der orangen Linie, das linke Ende der "
                 "türkisfarbenen Linie (das Ziel), das rechte Ende der orangen Linie, das rechte Ende der "
                 "türkisfarbenen Linie. Beantworte die Frage nach dem Skalieren mit Nein. Ein Punktpaar "
                 "verschiebt die Objekte nur; das zweite Paar dreht sie auch, sodass die Quelllinie entlang "
                 "der Ziellinie zeigt."),
                auf_linie, ziel=lambda: t._rect_mm(165, 60, 205, 125, pad=4))

    # ---- draw order
    def umgekehrt():
        r = rechtecke()
        liste = t._liste()
        if r is None:
            return False
        pos = [next((i for i, e in enumerate(liste) if e is x), -1) for x in r]
        return -1 not in pos and pos[2] < pos[1] < pos[0]

    _hz_schritt(w, ("Reverse the stack", "Den Stapel umkehren"),
                ("What lies on top follows the order of drawing: the last object drawn is on top. Now the red "
                 "rectangle is at the bottom and the blue one on top. Turn it around: select the red rectangle "
                 "and choose {menu.bearbeiten} > {menu.bearbeiten.reihenfolge} > "
                 "{menu.bearbeiten.reihenfolge.vorn}, then select the blue one and choose "
                 "{menu.bearbeiten.reihenfolge} > {menu.bearbeiten.reihenfolge.hinten}. Bring forward and send "
                 "backward move one step. The right-click menu has the same entries.",
                 "Was oben liegt, folgt der Zeichenreihenfolge: Das zuletzt gezeichnete Objekt liegt oben. Jetzt "
                 "liegt das rote Rechteck unten und das blaue oben. Drehe es um: Wähle das rote Rechteck und "
                 "wähle {menu.bearbeiten} > {menu.bearbeiten.reihenfolge} > "
                 "{menu.bearbeiten.reihenfolge.vorn}, wähle dann das blaue und wähle "
                 "{menu.bearbeiten.reihenfolge} > {menu.bearbeiten.reihenfolge.hinten}. Nach vorn und nach "
                 "hinten bewegen um einen Schritt. Das Kontextmenü hat dieselben Einträge."),
                umgekehrt, ziel=lambda: t._rect_menue("menu.bearbeiten"))

    # ---- manipulator
    z = {}

    def kreis():
        k = _hz_mit_farbe(t, Kreis, _HZ_LILA)
        return k[0] if k else None

    def entlang_x():
        k = kreis()
        c0 = z.get("c0")
        if k is None or c0 is None:
            return False
        return (bool(getattr(a, "_manip_an", False)) and abs(k.cx - c0[0]) > 2.0 and abs(k.cy - c0[1]) < 0.01)

    def merken():
        k = kreis()
        z["c0"] = (k.cx, k.cy) if k is not None else None

    _hz_schritt(w, ("Move along one axis", "Entlang einer Achse verschieben"),
                ("Click the purple circle, then choose {menu.bearbeiten} > {menu.bearbeiten.manipulator} > "
                 "{menu.bearbeiten.manip} (skip that if the axis cross already shows). Click the red X arrow, "
                 "then click a point to the right: the circle moves along X only, even if the point you click "
                 "lies higher or lower; or type a distance such as 20 and press Enter. The yellow square in the "
                 "middle moves it freely. Esc cancels.",
                 "Klicke den lila Kreis an und wähle {menu.bearbeiten} > {menu.bearbeiten.manipulator} > "
                 "{menu.bearbeiten.manip} (lass das aus, wenn das Achsenkreuz schon zu sehen ist). Klicke den "
                 "roten X-Pfeil und klicke dann einen Punkt rechts davon: Der Kreis bewegt sich nur in X, auch "
                 "wenn der Punkt höher oder tiefer liegt; oder tippe einen Abstand wie 20 und drücke Enter. "
                 "Das gelbe Quadrat in der Mitte verschiebt frei. Esc bricht ab."),
                entlang_x, ziel=lambda: t._rect_mm(225, 120, 245, 140, pad=10), vorher=merken)

    def pivot_versetzt():
        off = getattr(a, "_manip_off", (0.0, 0.0))
        return (bool(getattr(a, "_manip_an", False)) and bool(getattr(a, "auswahl", None))
                and (abs(off[0]) > 0.01 or abs(off[1]) > 0.01))

    _hz_schritt(w, ("Move the manipulator itself", "Den Manipulator selbst versetzen"),
                ("With the circle still selected choose {menu.bearbeiten} > {menu.bearbeiten.manipulator} > "
                 "{menu.bearbeiten.manip_pivot} (or click the small orange circle below the yellow square), then "
                 "click a new origin; object snap works. The axis cross now sits there and is the base for what "
                 "you do next. {menu.bearbeiten.manip_zentrum} puts it back in the middle.",
                 "Wähle bei weiter gewähltem Kreis {menu.bearbeiten} > {menu.bearbeiten.manipulator} > "
                 "{menu.bearbeiten.manip_pivot} (oder klicke den kleinen orangen Kreis unter dem gelben "
                 "Quadrat) und klicke dann einen neuen Ursprung; der Objektfang funktioniert. Das Achsenkreuz "
                 "sitzt nun dort und ist die Basis für das, was du als Nächstes tust. "
                 "{menu.bearbeiten.manip_zentrum} setzt es zurück in die Mitte."),
                pivot_versetzt, ziel=lambda: t._rect_menue("menu.bearbeiten"))
    w.ende(("Tidy in bulk", "Aufräumen im Ganzen"),
           ("Select by kind, line up, stack and nudge along one axis: the moves that save most clicks.",
            "Nach Art wählen, ausrichten, stapeln und entlang einer Achse schieben: die Griffe, die am meisten "
            "Klicks sparen."))


# ================================================================== 48
@lektion(48, ("take control of labels and numbers", "Beschriftungen und Nummern in die Hand nehmen"),
         ("take control of labels and numbers", "Beschriftungen und Nummern in die Hand nehmen"))
def l48(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 48: take control of labels and numbers",
             "Lektion 48: Beschriftungen und Nummern in die Hand nehmen"),
            ("RelayCAD places device texts and wire numbers automatically; here you move them where you want "
             "and keep them there. A small feeder gives you wires to number and devices with texts to move. "
             "About ten minutes.",
             "RelayCAD setzt Gerätetexte und Drahtnummern automatisch; hier verschiebst du sie, wohin du willst, "
             "und lässt sie dort. Ein kleiner Abgang liefert dir Leitungen zum Nummerieren und Geräte mit "
             "Texten zum Verschieben. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Labels", "Beschriftungen")
    w.blockleiste()
    ds = [G(SCHUTZ, "Circuit breaker 3-pole", "Q48", "C16"), G(KONT, "NO contact 3-pole", "K48"),
          G(MOTOR, "Motor 3 phase", "M48", "0.75 kW")]
    w.geraete(ds, (60.0,), 170.0)
    z = {}

    def nummern():
        return [e for e in t._liste() if isinstance(e, Text) and e.layer == _hz_DN.LAYER]

    def geraete_mit_texten():
        return [e for e in t._liste() if isinstance(e, BlockReferenz)]

    def vorhanden():
        return len(nummern()) >= 3

    _hz_schritt(w, ("Number the wires", "Die Leitungen nummerieren"),
                ("Choose {menu.elektro} > Number wires (the red button with 12 in the electrical toolbar does the "
                 "same). One number is given per potential and written along its wires; running it again keeps "
                 "the numbers.",
                 "Wähle {menu.elektro} > Drahtnummern vergeben (der rote Knopf mit der 12 in der "
                 "Elektro-Werkzeugleiste tut dasselbe). Je Potential wird eine Nummer vergeben und entlang der "
                 "Leitungen geschrieben; ein erneuter Lauf behält die Nummern."),
                vorhanden, ziel=lambda: t._rect_menue("menu.elektro"))

    def verschoben():
        for e in geraete_mit_texten():
            if any(abs(v[0]) > 0.01 or abs(v[1]) > 0.01 for v in e.text_versatz.values()):
                z["ind"] = str(e.attribute.get("IND", ""))
                return True
        return False

    _hz_schritt(w, ("Move a device text", "Einen Gerätetext verschieben"),
                ("Click the breaker to select it: yellow grips appear at its texts, the device name and the "
                 "pin labels. Drag one grip to a new place. The labels of terminals, masks, cables, pins and "
                 "device blocks can all be moved on their own. For an inserted device the move belongs to that "
                 "one instance, the symbol itself stays as it is.",
                 "Klicke den Schutzschalter an, um ihn zu wählen: Gelbe Griffe erscheinen an seinen Texten, dem "
                 "Gerätenamen und den Anschlussbezeichnungen. Ziehe einen Griff an eine neue Stelle. Die "
                 "Beschriftungen von Klemmen, Masken, Kabeln, Anschlüssen und Geräteblöcken lassen sich alle "
                 "einzeln verschieben. Bei einem eingefügten Gerät gilt die Verschiebung nur für diese eine "
                 "Instanz, das Symbol selbst bleibt, wie es ist."),
                verschoben, ziel=lambda: t._rect_mm(*ds[0].rahmen(), pad=6))

    def zurueckgesetzt():
        ind = z.get("ind")
        if not ind:
            return False
        ziele = [e for e in geraete_mit_texten() if str(e.attribute.get("IND", "")) == ind]
        return bool(ziele) and all(not e.text_versatz for e in ziele)

    _hz_schritt(w, ("Put the texts back", "Die Texte zurücksetzen"),
                ("Right-click the same device and choose {menu.bearbeiten.texte_zuruecksetzen}: its texts return "
                 "to their automatic positions. Use it when you moved a label too far and want to start over.",
                 "Klicke dasselbe Gerät mit der rechten Maustaste an und wähle "
                 "{menu.bearbeiten.texte_zuruecksetzen}: Seine Texte kehren an die automatischen Positionen "
                 "zurück. Nutze es, wenn du eine Beschriftung zu weit verschoben hast und von vorn beginnen "
                 "willst."),
                zurueckgesetzt, ziel=lambda: t._rect_mm(*ds[0].rahmen(), pad=6))

    def sperr_vorher():
        z["auto"] = {e.inhalt for e in nummern()}

    def gesperrt():
        return any(e.fest and e.inhalt not in z.get("auto", set()) and e.inhalt.strip() for e in nummern())

    _hz_schritt(w, ("Change a number and lock it", "Eine Nummer ändern und sperren"),
                ("Double-click a wire number and type your own, for example L1. Then right-click that number and "
                 "choose {menu.elektro.nummer_sperren}: the edited number is applied to the whole wire and "
                 "stays when you number the wires again.",
                 "Doppelklicke eine Drahtnummer und tippe eine eigene, zum Beispiel L1. Klicke diese Nummer "
                 "dann mit der rechten Maustaste an und wähle {menu.elektro.nummer_sperren}: Die geänderte "
                 "Nummer gilt für die ganze Leitung und bleibt beim erneuten Nummerieren erhalten."),
                gesperrt, ziel=lambda: t._rect_mm(40, 100 + w.dy, 90, 175 + w.dy, pad=6), vorher=sperr_vorher)

    def erneut_vorher():
        z["alt"] = list(nummern())
        z["fest"] = {e.inhalt for e in nummern() if e.fest}

    def erneut_nummeriert():
        neu = nummern()
        if not neu or not z.get("fest"):
            return False
        if any(e is o for e in neu for o in z.get("alt", [])):
            return False
        return z["fest"] <= {e.inhalt for e in neu if e.fest}

    _hz_schritt(w, ("Number again: the locked number stays", "Erneut nummerieren: Die gesperrte Nummer bleibt"),
                ("Choose {menu.elektro} > Number wires once more. All labels are placed afresh, but the locked "
                 "number keeps its value and the other wires keep theirs.",
                 "Wähle noch einmal {menu.elektro} > Drahtnummern vergeben. Alle Beschriftungen werden neu "
                 "gesetzt, aber die gesperrte Nummer behält ihren Wert, und die anderen Leitungen behalten "
                 "ihre."),
                erneut_nummeriert, ziel=lambda: t._rect_menue("menu.elektro"), vorher=erneut_vorher)

    def entsperrt():
        n = nummern()
        return bool(n) and bool(z.get("fest")) and not any(e.fest for e in n)

    _hz_schritt(w, ("Give it back to the automatic numbering", "Der Automatik zurückgeben"),
                ("Right-click the locked number and choose {menu.elektro.nummer_entsperren}. The wire is "
                 "numbered by the program again.",
                 "Klicke die gesperrte Nummer mit der rechten Maustaste an und wähle "
                 "{menu.elektro.nummer_entsperren}. Die Leitung wird wieder vom Programm nummeriert."),
                entsperrt, ziel=lambda: t._rect_mm(40, 100 + w.dy, 90, 175 + w.dy, pad=6))
    w.ende(("Labels stay where you put them", "Beschriftungen bleiben, wo du sie hinsetzt"),
           ("Move what is in the way, reset what you overdid, and lock the numbers a customer has already "
            "approved.",
            "Verschiebe, was im Weg ist, setze zurück, was du übertrieben hast, und sperre die Nummern, die ein "
            "Kunde schon freigegeben hat."))


# ================================================================== 49
@lektion(49, ("edit like a draftsperson", "Bearbeiten wie ein Zeichner"),
         ("edit like a draftsperson", "Bearbeiten wie ein Zeichner"))
def l49(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 49: edit like a draftsperson", "Lektion 49: bearbeiten wie ein Zeichner"),
            ("The 2D edit tools that reshape lines: change a length, round or cut a corner, undo and redo, and "
             "read a distance. The lesson sets out a few lines to practise on. About ten minutes.",
             "Die 2D-Werkzeuge, die Linien umformen: eine Länge ändern, eine Ecke abrunden oder abschrägen, "
             "rückgängig machen und wiederherstellen und einen Abstand ablesen. Die Lektion legt ein paar "
             "Linien zum Üben aus. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Edit tools", "Bearbeitungswerkzeuge")
    bereich = (30.0, 60.0, 215.0, 175.0)

    def objekte(app):
        f = lambda farbe: _hz_farbig(app, farbe)
        return [Linie(40.0, 170.0, 70.0, 170.0, **f(_HZ_ORANGE)),
                Linie(100.0, 150.0, 100.0, 110.0, **f(_HZ_ROT)), Linie(100.0, 110.0, 140.0, 110.0, **f(_HZ_ROT)),
                Linie(170.0, 150.0, 170.0, 110.0, **f(_HZ_BLAU)), Linie(170.0, 110.0, 210.0, 110.0, **f(_HZ_BLAU)),
                Linie(60.0, 70.0, 100.0, 70.0, **f(_HZ_LILA))]

    def alles_da():
        return (len(_hz_mit_farbe(t, Linie, _HZ_ORANGE)) == 1 and len(_hz_mit_farbe(t, Linie, _HZ_ROT)) == 2
                and len(_hz_mit_farbe(t, Linie, _HZ_BLAU)) >= 2 and len(_hz_mit_farbe(t, Linie, _HZ_LILA)) == 1)

    _hz_uebung(w, ("Set out the practice lines", "Die Übungslinien auslegen"),
               ("Press the button. The sheet gets a short orange line, a red corner, a blue corner and a purple "
                "line of 40 mm.",
                "Drücke den Knopf. Das Blatt bekommt eine kurze orange Linie, eine rote Ecke, eine blaue Ecke "
                "und eine lila Linie von 40 mm."),
               objekte, alles_da, bereich)

    def laenge_50():
        o = _hz_mit_farbe(t, Linie, _HZ_ORANGE)
        return len(o) == 1 and abs(_hz_laenge(o[0]) - 50.0) < 0.05

    def laenge_hinweis():
        o = _hz_mit_farbe(t, Linie, _HZ_ORANGE)
        return ("%.2f" % _hz_laenge(o[0])) if len(o) == 1 else ""

    _hz_schritt(w, ("Change a length", "Eine Länge ändern"),
                ("Choose {menu.bearbeiten} > {menu.bearbeiten.laenge}, click the orange line near its right end, "
                 "then type =50 and press Enter: the line gets a length of 50 mm. Instead of typing you can click "
                 "the new end, and +5 lengthens by 5, -5 shortens by 5. The far end stays where it is.",
                 "Wähle {menu.bearbeiten} > {menu.bearbeiten.laenge}, klicke die orange Linie nahe ihrem rechten "
                 "Ende an, tippe dann =50 und drücke Enter: Die Linie bekommt eine Länge von 50 mm. Statt zu "
                 "tippen kannst du das neue Ende anklicken, und +5 verlängert um 5, -5 verkürzt um 5. Das "
                 "andere Ende bleibt, wo es ist."),
                laenge_50, ziel=lambda: t._rect_mm(40, 165, 75, 175, pad=8),
                hinweis=lambda: (_x("The line is %s mm long now; it should be 50." % laenge_hinweis(),
                                    "Die Linie ist jetzt %s mm lang; sie soll 50 sein." % laenge_hinweis())
                                 if laenge_hinweis() not in ("", "30.00", "50.00") else ""))

    def rund():
        return bool(_hz_mit_farbe(t, Bogen, _HZ_ROT))

    _hz_schritt(w, ("Round a corner", "Eine Ecke abrunden"),
                ("Choose {menu.bearbeiten} > {menu.bearbeiten.abrunden}, keep the suggested radius of 5 and "
                 "press OK, then click the two red lines one after another. They are trimmed back and an arc "
                 "joins them. With a radius of 0 the lines are only joined at the corner. Clicking a rectangle or "
                 "polyline rounds the corner you click, or all corners when you click an edge.",
                 "Wähle {menu.bearbeiten} > {menu.bearbeiten.abrunden}, behalte den vorgeschlagenen Radius 5, "
                 "bestätige mit OK und klicke dann nacheinander die beiden roten Linien an. Sie werden "
                 "zurückgekürzt, und ein Bogen verbindet sie. Bei Radius 0 werden die Linien nur an der Ecke "
                 "verbunden. Klickst du ein Rechteck oder eine Polylinie an, wird die angeklickte Ecke "
                 "abgerundet, oder alle Ecken, wenn du eine Kante anklickst."),
                rund, ziel=lambda: t._rect_mm(95, 105, 145, 155, pad=6))

    z = {}

    def fase_da():
        ok = len(_hz_mit_farbe(t, Linie, _HZ_BLAU)) >= 3
        if ok:
            z["fase"] = True
        return ok

    _hz_schritt(w, ("Cut a corner", "Eine Ecke abschrägen"),
                ("Choose {menu.bearbeiten} > {menu.bearbeiten.fase}, keep the distance 5 on both lines and click "
                 "the two blue lines one after another. Both are shortened and a straight bevel joins them "
                 "instead of an arc.",
                 "Wähle {menu.bearbeiten} > {menu.bearbeiten.fase}, behalte den Abstand 5 auf beiden Linien und "
                 "klicke nacheinander die beiden blauen Linien an. Beide werden gekürzt, und eine gerade Fase "
                 "verbindet sie statt eines Bogens."),
                fase_da, ziel=lambda: t._rect_mm(165, 105, 215, 155, pad=6))

    def rueckgaengig():
        ok = bool(z.get("fase")) and len(_hz_mit_farbe(t, Linie, _HZ_BLAU)) == 2
        if ok:
            z["rueck"] = True
        return ok

    _hz_schritt(w, ("Take it back", "Zurücknehmen"),
                ("Not happy with the bevel? Choose {menu.bearbeiten} > {menu.bearbeiten.undo}: the corner is "
                 "sharp again.",
                 "Die Fase gefällt dir nicht? Wähle {menu.bearbeiten} > {menu.bearbeiten.undo}: Die Ecke ist "
                 "wieder scharf."),
                rueckgaengig, ziel=lambda: t._rect_menue("menu.bearbeiten"))
    _hz_schritt(w, ("Bring it back", "Wiederherstellen"),
                ("Changed your mind? Choose {menu.bearbeiten} > {menu.bearbeiten.redo}: the bevel returns.",
                 "Doch anders überlegt? Wähle {menu.bearbeiten} > {menu.bearbeiten.redo}: Die Fase kommt "
                 "zurück."),
                lambda: bool(z.get("rueck")) and len(_hz_mit_farbe(t, Linie, _HZ_BLAU)) >= 3,
                ziel=lambda: t._rect_menue("menu.bearbeiten"))

    def mess_vorher():
        a.messergebnis = ""

    def gemessen():
        txt = str(getattr(a, "messergebnis", "") or "")
        return "40.000" in txt or "40,000" in txt

    _hz_schritt(w, ("Read a distance", "Einen Abstand ablesen"),
                ("Choose {menu.bearbeiten} > {menu.bearbeiten.messen} and click the two ends of the purple line "
                 "(the object snap finds the ends). The status bar shows the distance, dX, dY and the angle, "
                 "and no dimension is created. It should read 40.000 mm.",
                 "Wähle {menu.bearbeiten} > {menu.bearbeiten.messen} und klicke die beiden Enden der lila Linie "
                 "an (der Objektfang findet die Enden). Die Statusleiste zeigt den Abstand, dX, dY und den "
                 "Winkel, und es entsteht keine Bemaßung. Es sollte 40.000 mm anzeigen."),
                gemessen, ziel=lambda: t._rect_mm(55, 65, 105, 75, pad=8), vorher=mess_vorher,
                hinweis=lambda: (_x("Last reading: %s" % getattr(a, "messergebnis", ""),
                                    "Letzter Wert: %s" % getattr(a, "messergebnis", ""))
                                 if str(getattr(a, "messergebnis", "") or "").strip() else ""))
    w.ende(("Reshape lines", "Linien umformen"),
           ("Length, corner and distance: the small tools you reach for every day.",
            "Länge, Ecke und Abstand: die kleinen Werkzeuge, nach denen du jeden Tag greifst."))
