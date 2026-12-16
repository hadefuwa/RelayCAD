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


# ================================================================== 36 - 42: hands-on feature lessons
def _beispielordner(t, anlegen=False):
    """Folder for the example files a lesson writes (inside the project folder, else the temp folder)."""
    import tempfile
    p = getattr(t.app, "projekt", None)
    basis = getattr(p, "ordner", "") or ""
    if not basis or not os.path.isdir(basis):
        basis = tempfile.gettempdir()
    ordner = os.path.join(basis, "tutorial_beispiele")
    if anlegen:
        try:
            os.makedirs(ordner, exist_ok=True)
        except OSError:
            ordner = basis
    return ordner


def _beispiel_schreiben(t, name, inhalt):
    """Writes an example file and returns its path."""
    pfad = os.path.join(_beispielordner(t, True), name)
    try:
        with open(pfad, "w", encoding="utf-8", newline="") as f:
            f.write(inhalt)
    except OSError:
        pass
    return pfad


def _fenster(t, titel):
    """The open dialog window with this title, or None."""
    try:
        for fw in t._fremde_fenster():
            if fw.title() == titel:
                return fw
    except Exception:
        pass
    return None


def _unterwidgets(w):
    aus = []
    try:
        for c in w.winfo_children():
            aus.append(c)
            aus.extend(_unterwidgets(c))
    except Exception:
        pass
    return aus


def _fenster_texte(fw):
    """All label texts of a dialog window (also labels that show a text variable), one string."""
    texte = []
    for c in _unterwidgets(fw):
        try:
            texte.append(str(c.cget("text")))
        except Exception:
            pass
        try:
            v = str(c.cget("textvariable"))
            if v:
                texte.append(str(c.getvar(v)))
        except Exception:
            pass
    return "\n".join(x for x in texte if x)


def _baum_texte(fw):
    """The rows of all list widgets of a dialog window, one string."""
    zeilen = []
    for c in _unterwidgets(fw):
        try:
            if c.winfo_class() == "Treeview":
                for i in c.get_children():
                    zeilen.append(" ".join(str(v) for v in c.item(i, "values")))
        except Exception:
            pass
    return "\n".join(zeilen)


def _projekt_daten(t):
    p = getattr(t.app, "projekt", None)
    return p.daten if p is not None else {}


def _blatt_zahl(t, anfang=""):
    """Number of drawing sheets whose name starts with `anfang`."""
    p = getattr(t.app, "projekt", None)
    if p is None:
        return 0
    return sum(1 for b in p.blaetter if not getattr(b, "bericht", False) and b.name.startswith(anfang))


def _schritt(w, titel, text, ziel, fertig, vorher=None, dialog=None, nur_wenn=None):
    """A feature step: done when `fertig()` reads the real state; the user may skip it. `ziel` None points at the
    Project menu."""
    t = w.t
    st = dict(titel=_x(*titel), text=text if callable(text) else _x(*text),
              dialog_text=(dialog if callable(dialog) else _x(*dialog)) if dialog else None,
              ziel=ziel if ziel is not None else (lambda: t._rect_menue("menu.projekt")),
              vorher=vorher, fertig=fertig, knoepfe=_ueberspringen())
    if nur_wenn is not None:
        st["nur_wenn"] = nur_wenn
    return w.add(**st)


# ------------------------------------------------------------------ 36: I/O list import
_IO_DATEI = "io_list_example.csv"
_IO_ZEILEN = (("I0.0", "S_START", "Start button"), ("I0.1", "S_STOP", "Stop button"),
              ("I0.2", "B_DOOR", "Door closed"), ("Q0.0", "K_MOTOR", "Motor contactor"),
              ("Q0.1", "H_RUN", "Run lamp"), ("IW64", "T_TANK", "Tank temperature"))
_IO_TEXT = ("Address,Symbol,Comment\n" + "".join("%s,%s,%s\n" % z for z in _IO_ZEILEN)
            + "none,NOT_A_CHANNEL,This row has no valid address and is skipped\n")


def _io_kanaele(t):
    """{address: (symbol, comment)} of every channel of every PLC module on the sheet."""
    from relaycad.electrical import io_liste as IO
    from relaycad.reports import daten_sps as SPS
    aus = {}
    for b in t._liste():
        if not isinstance(b, BlockReferenz) or SPS.sps_art(b) not in SPS.ARTEN:
            continue
        a = b.attribute
        for p in SPS.kanaele(b):
            aus[IO.adresse_normal(a.get(p.tag, p.wert))] = (str(a.get(p.tag + "_SYM", "")),
                                                          str(a.get(p.tag + "_KOM", "")))
    return aus


def _io_module(t):
    from relaycad.reports import daten_sps as SPS
    return sum(1 for b in t._liste() if isinstance(b, BlockReferenz) and SPS.sps_art(b) in SPS.ARTEN)


@lektion(36, ("an I/O list becomes a PLC drawing", "Aus einer E/A-Liste wird ein SPS-Plan"),
         ("an I/O list becomes a PLC drawing", "Aus einer E/A-Liste wird ein SPS-Plan"))
def l36(w):
    t = w.t
    w.intro(("Lesson 36: an I/O list becomes a PLC drawing", "Lektion 36: aus einer E/A-Liste wird ein SPS-Plan"),
            ("The PLC programmer sends the channels as a CSV or Excel file. You import it so the PLC modules "
             "appear with their symbols and comments, then change the file and import it again. The lesson "
             "writes an example list for you. About ten minutes.",
             "Der SPS-Programmierer schickt die Kanäle als CSV- oder Excel-Datei. Du importierst sie, damit die "
             "SPS-Module mit Symbolen und Kommentaren entstehen, änderst dann die Datei und importierst erneut. "
             "Die Lektion schreibt dir eine Beispielliste. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("I/O list", "E/A-Liste")
    w.blockleiste()

    def pfad():
        return os.path.join(_beispielordner(t), _IO_DATEI)

    def importiert():
        k = _io_kanaele(t)
        return all(k.get(adr, ("", ""))[0] == sym for adr, sym, _c in _IO_ZEILEN)

    def neu_importiert():
        from relaycad.electrical import io_liste as IO
        try:
            with open(pfad(), "rb") as f:
                jetzt = IO.lesen(f.read(), _IO_DATEI)
            original = IO.lesen(_IO_TEXT.encode("utf-8"), _IO_DATEI)
        except (OSError, IO.IoFehler):
            return False
        if jetzt == original:
            return False
        k = _io_kanaele(t)
        return all(k.get(r["adresse"], ("", ""))[1] == r["kommentar"] for r in jetzt if r["kommentar"])

    def modul_gewaehlt():
        from relaycad.reports import daten_sps as SPS
        return any(isinstance(e, BlockReferenz) and SPS.sps_art(e) in SPS.ARTEN
                   for e in (getattr(t.app, "auswahl", []) or []))

    _schritt(w, ("Import the example list", "Die Beispielliste importieren"),
             lambda: _x("The lesson has written an example list with six channels to:\n%s\n"
                        "Choose {menu.projekt} > {menu.projekt.io} and pick that file. The columns are found by "
                        "their headings (address, symbol, comment; German and Spanish headings work too). "
                        "Addresses like I0.0, Q0.1 or IW64 are read as digital or analogue inputs and outputs. "
                        "The last row has no valid address and is skipped. When RelayCAD asks whether to create "
                        "modules for the channels, answer Yes." % pfad(),
                        "Die Lektion hat eine Beispielliste mit sechs Kanälen geschrieben nach:\n%s\n"
                        "Wähle {menu.projekt} > {menu.projekt.io} und diese Datei. Die Spalten werden an ihren "
                        "Überschriften erkannt (Adresse, Symbol, Kommentar; auch englische und spanische "
                        "Überschriften). Adressen wie I0.0, Q0.1 oder IW64 werden als digitale oder analoge "
                        "Ein- und Ausgänge gelesen. Die letzte Zeile hat keine gültige Adresse und wird "
                        "übersprungen. Fragt RelayCAD, ob es Module für die Kanäle anlegen soll, antworte "
                        "Ja." % pfad()),
             None, importiert, vorher=lambda: _beispiel_schreiben(t, _IO_DATEI, _IO_TEXT),
             dialog=("Pick the file named in the card before (it is in the folder tutorial_beispiele of your "
                     "project folder) and answer Yes to the question about new modules.",
                     "Wähle die Datei aus der Karte davor (sie liegt im Ordner tutorial_beispiele deines "
                     "Projektordners) und antworte Ja auf die Frage nach neuen Modulen."))
    _schritt(w, ("Look at the modules", "Die Module ansehen"),
             lambda: _x("The import placed %d PLC module(s): 8-channel digital modules and a 4-channel analogue "
                        "one, as many as the list needs. Each channel carries the symbol and the comment of its "
                        "list row; the free channels of a module carry on the numbering. Click one of the "
                        "modules on the sheet." % _io_module(t),
                        "Der Import hat %d SPS-Modul(e) gesetzt: digitale mit 8 Kanälen und ein analoges mit 4 "
                        "Kanälen, so viele, wie die Liste braucht. Jeder Kanal trägt Symbol und Kommentar seiner "
                        "Listenzeile; die freien Kanäle eines Moduls führen die Nummerierung fort. Klicke eines "
                        "der Module auf dem Blatt an." % _io_module(t)),
             lambda: None, modul_gewaehlt)
    _schritt(w, ("Change the list and import again", "Die Liste ändern und erneut importieren"),
             lambda: _x("The list stays the master. Open %s in a text editor or Excel, change the comment of "
                        "one channel (for example Start button to Start button (lit)) and save the file "
                        "as CSV. Then choose {menu.projekt} > {menu.projekt.io} again. Only the channels whose "
                        "text changed are touched, nothing is drawn twice, and the status bar counts changed "
                        "and unchanged channels." % pfad(),
                        "Die Liste bleibt das Original. Öffne %s in einem Texteditor oder Excel, ändere den "
                        "Kommentar eines Kanals (zum Beispiel Start button in Start button (lit)) und "
                        "speichere die Datei als CSV. Wähle dann erneut {menu.projekt} > {menu.projekt.io}. Nur "
                        "Kanäle, deren Text sich geändert hat, werden angefasst, nichts wird doppelt gezeichnet, "
                        "und die Statuszeile zählt geänderte und unveränderte Kanäle." % pfad()),
             None, neu_importiert)
    w.ende(("One list, one truth", "Eine Liste, eine Wahrheit"),
           ("The I/O list stays the master: import it again instead of editing channel texts by hand.",
            "Die E/A-Liste bleibt das Original: Importiere sie erneut, statt Kanaltexte von Hand zu ändern."))


# ------------------------------------------------------------------ 37: single-line to multi-line
EINPOLIG = "12 Single-pole"


@lektion(37, ("from single-line to multi-line", "Vom einpoligen zum mehrpoligen Plan"),
         ("from single-line to multi-line", "Vom einpoligen zum mehrpoligen Plan"))
def l37(w):
    t = w.t
    z = {"tab": None}
    w.intro(("Lesson 37: from single-line to multi-line", "Lektion 37: vom einpoligen zum mehrpoligen Plan"),
            ("You draw an overview with single-pole symbols once and let RelayCAD build the multi-pole power "
             "circuit on a new sheet. About ten minutes.",
             "Du zeichnest einmal eine Übersicht mit einpoligen Symbolen und lässt RelayCAD den mehrpoligen "
             "Hauptstromkreis auf einem neuen Blatt bauen. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Single-line", "Einpolig")
    w.blockleiste()
    spalte = [G(EINPOLIG, "Circuit breaker 1p", "Q37"),
              G(EINPOLIG, "Motor protection switch 1p", "F37"),
              G(EINPOLIG, "Motor 3 phase 1p", "M37")]
    w.geraete(spalte, (60.0,), 160.0)

    def gruppen():
        """The groups of connected single-pole symbols of the sheet."""
        from relaycad.automation import SYMBOL_DIR
        from relaycad.electrical import mehrpolig as MP
        if z["tab"] is None:
            z["tab"] = MP.tabelle(SYMBOL_DIR)
        liste = t._liste()
        ger = [e for e in liste if MP._einpolig_symbol(e, z["tab"])]
        return MP._verbunden(liste, ger) if ger else []

    def verdrahtet():
        return any(len(g) >= 3 for g in gruppen())

    def multi_name():
        from relaycad.common.i18n import tr
        return tr("dlg.mehr.blatt")

    def erzeugt():
        bloecke = [e for e in t._liste() if isinstance(e, BlockReferenz)]
        namen = " ".join(str(e.attribute.get("IND", "")) for e in bloecke)
        return (_blatt_zahl(t, multi_name()) > z.get("n0", 0) and len(bloecke) >= 3
                and all(x in namen for x in ("Q37", "F37", "M37")))

    def nochmal():
        from relaycad_skin.lektionen import wert
        bloecke = [e for e in t._liste() if isinstance(e, BlockReferenz)]
        return (_blatt_zahl(t, multi_name()) > z.get("n1", 0)
                and any(wert(e, "TYP") for e in bloecke))

    def typfeld():
        from relaycad.common.i18n import tr
        return tr("dlg.feld.TYP")

    _schritt(w, ("Join the symbols with wires", "Die Symbole mit Leitungen verbinden"),
             ("The generator follows the wires: symbols that sit on one wire network form one feeder. Where "
              "two pins face each other the wire appears by itself; otherwise draw it with the Wire tool from "
              "the breaker to the protection switch and from there to the motor.",
              "Der Erzeuger folgt den Leitungen: Symbole an einem Leitungsnetz bilden einen Abgang. Wo zwei "
              "Anschlüsse einander gegenüberliegen, erscheint die Leitung von selbst; sonst zeichne sie mit "
              "dem Leitungswerkzeug vom Schalter zum Motorschutz und von dort zum Motor."),
             lambda: t._rect_mm(*spalte[0].rahmen(), pad=6), verdrahtet, nur_wenn=lambda: not verdrahtet())
    _schritt(w, ("Generate the power circuit", "Den Hauptstromkreis erzeugen"),
             ("Choose {menu.projekt} > {menu.projekt.mehr}. A new sheet appears with the multi-pole symbol of "
              "every device, in the same order and wired pole by pole. The devices keep their names and values, "
              "and the status bar counts feeders, devices and wires.",
              "Wähle {menu.projekt} > {menu.projekt.mehr}. Es entsteht ein neues Blatt mit dem mehrpoligen Symbol "
              "jedes Geräts, in derselben Reihenfolge und polweise verdrahtet. Die Geräte behalten Namen und "
              "Werte, und die Statuszeile zählt Abgänge, Geräte und Leitungen."),
             None, erzeugt, vorher=lambda: z.update(n0=_blatt_zahl(t, multi_name())))
    _schritt(w, ("Change the overview and generate again", "Die Übersicht ändern und erneut erzeugen"),
             lambda: _x("Click the single-line sheet in the sheet list, double-click the breaker and enter a "
                        "type in the field %s, for example C16. The single-pole symbols are marked as second "
                        "representations, so a device shown on both sheets is counted once in the lists and the "
                        "checks. Choose {menu.projekt} > {menu.projekt.mehr} again: a second sheet is built and "
                        "the type is on the breaker there." % typfeld(),
                        "Klicke das einpolige Blatt in der Blattliste an, doppelklicke den Schalter und trage im "
                        "Feld %s einen Typ ein, zum Beispiel C16. Die einpoligen Symbole sind als zweite "
                        "Darstellung gekennzeichnet, ein Gerät auf beiden Blättern wird in Listen und Prüfungen "
                        "nur einmal gezählt. Wähle erneut {menu.projekt} > {menu.projekt.mehr}: Ein zweites "
                        "Blatt wird gebaut, und der Typ steht dort am Schalter." % typfeld()),
             lambda: t._rect_baum(), nochmal, vorher=lambda: z.update(n1=_blatt_zahl(t, multi_name())),
             dialog=lambda: _x("Fill in the field %s, then press OK." % typfeld(),
                               "Fülle das Feld %s aus und bestätige mit OK." % typfeld()))
    w.ende(("Draw once", "Einmal zeichnen"),
           ("The overview is the master of the power circuit: draw it first, generate the rest.",
            "Die Übersicht ist das Original des Hauptstromkreises: Erst zeichnen, dann den Rest erzeugen."))


# ------------------------------------------------------------------ 38: pre-planning
_VP_DATEI = "pre_planning_example.csv"
_VP_ZEILEN = (("Q38", "Motor protection switch", "Protects the pump motor", "Motor protection switch 3-pole"),
              ("K38", "Contactor", "Main contactor", "Contactor 3-pole with auxiliary blocks"),
              ("M38", "Motor", "Pump motor", "Motor 3 phase"),
              ("S38", "Push-button", "Start button", "NO push-button switch"))
_VP_TEXT = "ind;typ;funktion;symbol\n" + "".join("%s;%s;%s;%s\n" % r for r in _VP_ZEILEN)


@lektion(38, ("plan first, then draw", "Erst planen, dann zeichnen"),
         ("plan first, then draw", "Erst planen, dann zeichnen"))
def l38(w):
    t = w.t
    w.intro(("Lesson 38: plan first, then draw", "Lektion 38: erst planen, dann zeichnen"),
            ("You list the devices of the machine before you draw a line. The list shows what is still open "
             "and the project check warns about what is not drawn yet. The lesson writes an example list for "
             "you. About ten minutes.",
             "Du listest die Geräte der Maschine auf, bevor du eine Linie zeichnest. Die Liste zeigt, was noch "
             "offen ist, und die Projektprüfung warnt vor allem, was noch nicht gezeichnet ist. Die Lektion "
             "schreibt dir eine Beispielliste. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Pre-planning", "Vorplanung")
    w.blockleiste()

    def plan():
        from relaycad.electrical import vorplanung as VP
        return VP.plan_lesen(_projekt_daten(t))

    def pfad():
        return os.path.join(_beispielordner(t), _VP_DATEI)

    def status():
        from relaycad.electrical import vorplanung as VP
        return VP.status(plan(), [(0, "", t._liste())])

    def gezeichnet():
        """Identifiers (lower case) of the planned entries that are drawn on the open sheet."""
        return [e["ind"].lower() for e in status()[1]]

    def importiert():
        ids = {e["ind"].lower() for e in plan()}
        return all(r[0].lower() in ids for r in _VP_ZEILEN)

    def zeile_h():
        return any(e["ind"].lower() == "h38" and e["funktion"] for e in plan())

    def pruefung_mit_offenem():
        from relaycad.common.i18n import tr
        fw = _fenster(t, tr("dlg.pr.titel"))
        if fw is None:
            return False
        zeilen = _baum_texte(fw)
        return any(e["ind"] in zeilen for e in status()[0])

    _schritt(w, ("Import a plan", "Einen Plan importieren"),
             lambda: _x("The lesson has written an example plan with four devices to:\n%s\n"
                        "Choose {menu.projekt} > {menu.projekt.vorplan}, press {dlg.vorplan.import}, pick that "
                        "file and press {dlg.vorplan.ok}. Every row is a device: name, type, function and the "
                        "symbol to use. All four show the status {dlg.vorplan.offen}." % pfad(),
                        "Die Lektion hat einen Beispielplan mit vier Geräten geschrieben nach:\n%s\n"
                        "Wähle {menu.projekt} > {menu.projekt.vorplan}, drücke {dlg.vorplan.import}, wähle die "
                        "Datei und drücke {dlg.vorplan.ok}. Jede Zeile ist ein Gerät: Name, Typ, Funktion und "
                        "das zu verwendende Symbol. Alle vier haben den Status {dlg.vorplan.offen}." % pfad()),
             None, importiert,
             vorher=lambda: _beispiel_schreiben(t, _VP_DATEI, _VP_TEXT),
             dialog=("Press {dlg.vorplan.import}, pick the file named in the card before and press "
                     "{dlg.vorplan.ok}.",
                     "Drücke {dlg.vorplan.import}, wähle die Datei aus der Karte davor und drücke "
                     "{dlg.vorplan.ok}."))
    _schritt(w, ("Add a row by hand", "Eine Zeile von Hand ergänzen"),
             ("Open {menu.projekt} > {menu.projekt.vorplan} again, press {dlg.vorplan.neu} and type H38 as the "
              "device. Then double-click the Function cell of the new row and type Run lamp. Press "
              "{dlg.vorplan.ok}. A row needs only a name; type, function and symbol can follow.",
              "Öffne {menu.projekt} > {menu.projekt.vorplan} erneut, drücke {dlg.vorplan.neu} und tippe H38 als "
              "Gerät. Doppelklicke dann die Zelle Funktion der neuen Zeile und tippe Run lamp. Drücke "
              "{dlg.vorplan.ok}. Eine Zeile braucht nur einen Namen; Typ, Funktion und Symbol können folgen."),
             None, zeile_h,
             dialog=("Press {dlg.vorplan.neu}, type H38, double-click its Function cell, type Run lamp and press "
                     "{dlg.vorplan.ok}.",
                     "Drücke {dlg.vorplan.neu}, tippe H38, doppelklicke die Zelle Funktion, tippe Run lamp und "
                     "drücke {dlg.vorplan.ok}."))
    _schritt(w, ("Place a device from the list", "Ein Gerät aus der Liste setzen"),
             ("Open {menu.projekt} > {menu.projekt.vorplan}, select the row Q38 and press {dlg.vorplan.platz}. "
              "RelayCAD closes the window and starts inserting the planned symbol: click a spot on the sheet "
              "and enter Q38 as the device name. The status of the row turns from open to drawn.",
              "Öffne {menu.projekt} > {menu.projekt.vorplan}, wähle die Zeile Q38 und drücke "
              "{dlg.vorplan.platz}. RelayCAD schließt das Fenster und startet das Einfügen des geplanten Symbols: "
              "Klicke eine Stelle auf dem Blatt und trage Q38 als Gerätenamen ein. Der Status der Zeile wechselt "
              "von offen auf gezeichnet."),
             None, lambda: "q38" in gezeichnet(),
             dialog=("Type Q38 as the device name, then press OK.",
                     "Trage Q38 als Gerätenamen ein und bestätige mit OK."))
    _schritt(w, ("Place a second device", "Ein zweites Gerät setzen"),
             ("Do the same for the row M38: select it, press {dlg.vorplan.platz}, click a free spot and enter "
              "M38 as the device name.",
              "Mache dasselbe für die Zeile M38: wähle sie, drücke {dlg.vorplan.platz}, klicke eine freie Stelle "
              "und trage M38 als Gerätenamen ein."),
             None, lambda: "m38" in gezeichnet(),
             dialog=("Type M38 as the device name, then press OK.",
                     "Trage M38 als Gerätenamen ein und bestätige mit OK."))
    _schritt(w, ("Let the check count", "Die Prüfung zählen lassen"),
             ("Run {menu.projekt} > {menu.projekt.pruefen}. Among the warnings are the devices that are planned "
              "but not drawn yet (K38, S38, H38). A device that is drawn but not in the plan would be noted "
              "as well. Leave the window open until this card goes on.",
              "Starte {menu.projekt} > {menu.projekt.pruefen}. Unter den Warnungen stehen die Geräte, die "
              "geplant, aber noch nicht gezeichnet sind (K38, S38, H38). Ein gezeichnetes Gerät, das nicht im "
              "Plan steht, würde ebenfalls vermerkt. Lass das Fenster offen, bis diese Karte weitergeht."),
             None, pruefung_mit_offenem,
             dialog=("The list holds a warning for every planned device that is not drawn yet. Double-click one "
                     "to jump to the sheet.",
                     "Die Liste hat eine Warnung für jedes geplante Gerät, das noch nicht gezeichnet ist. "
                     "Doppelklick auf eine springt zum Blatt."))
    w.ende(("Nothing forgotten", "Nichts vergessen"),
           ("Plan the parts first and the check tells you when the drawing is complete.",
            "Plane zuerst die Teile, dann sagt dir die Prüfung, wann die Zeichnung vollständig ist."))


# ------------------------------------------------------------------ 39: systems and configurations
@lektion(39, ("systems and configurations", "Systeme und Konfigurationen"),
         ("systems and configurations", "Systeme und Konfigurationen"))
def l39(w):
    t = w.t
    z = {}
    w.intro(("Lesson 39: systems and configurations", "Lektion 39: Systeme und Konfigurationen"),
            ("You save a sheet once as a system with a parameter, insert it as often as you need, and switch "
             "parts of the project on and off with options. About ten minutes.",
             "Du speicherst ein Blatt einmal als System mit einem Parameter, fügst es beliebig oft ein und "
             "schaltest Teile des Projekts mit Optionen ein und aus. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Systems", "Systeme")
    w.blockleiste()
    spalte = [G(SCHUTZ, "Motor protection switch 3-pole", "Q39"),
              G("05 Motors and drives", "Motor 3 phase", "M39")]
    w.geraete(spalte, (60.0,), 160.0)

    def systeme():
        from relaycad.model import systeme as S
        p = getattr(t.app, "projekt", None)
        if p is None:
            return []
        return S.auflisten(os.path.join(p.ordner, S.ORDNER_NAME))

    def mit_parameter():
        return any("{N}" in str(e.attribute.get("IND", "")) for e in t._liste() if isinstance(e, BlockReferenz))

    def gespeichert():
        return any("N" in s["parameter"] for s in systeme() if s["name"] not in z.get("namen", set()))

    def eingefuegt(nummer):
        def f():
            if _blatt_zahl(t) <= z.get("blaetter", 0):
                return False
            for e in t._liste():
                if isinstance(e, BlockReferenz):
                    ind = str(e.attribute.get("IND", ""))
                    if "{" not in ind and ind.endswith(nummer):
                        return True
            return False
        return f

    def konf():
        from relaycad.model import konfiguration as K
        return K.lesen(_projekt_daten(t))

    _schritt(w, ("Turn the number into a parameter", "Die Nummer zum Parameter machen"),
             ("Double-click the motor and change its device name so the number becomes a parameter: M, then a "
              "left curly bracket, the letter N and a right curly bracket. N is a placeholder that is replaced "
              "when the system is inserted.",
              "Doppelklicke den Motor und ändere seinen Gerätenamen so, dass die Nummer zum Parameter wird: M, "
              "dann eine linke geschweifte Klammer, der Buchstabe N und eine rechte geschweifte Klammer. N ist "
              "ein Platzhalter, der beim Einfügen des Systems ersetzt wird."),
             lambda: t._rect_mm(*spalte[1].rahmen(), pad=6), mit_parameter,
             dialog=("Type the new device name, then press OK.",
                     "Trage den neuen Gerätenamen ein und bestätige mit OK."))
    _schritt(w, ("Save the sheet as a system", "Das Blatt als System speichern"),
             ("Choose {menu.projekt} > {menu.projekt.sys} and press {dlg.sys.speichern}. Name it Motor feeder "
              "and leave the description empty. The list then shows the system with its parameter N, and the "
              "file is saved in the folder systeme of your project.",
              "Wähle {menu.projekt} > {menu.projekt.sys} und drücke {dlg.sys.speichern}. Nenne es Motorabgang und "
              "lass die Beschreibung leer. Die Liste zeigt dann das System mit seinem Parameter N, und die Datei "
              "liegt im Ordner systeme deines Projekts."),
             None, gespeichert,
             vorher=lambda: z.update(namen={s["name"] for s in systeme()}),
             dialog=("Press {dlg.sys.speichern}, name the system Motor feeder and confirm.",
                     "Drücke {dlg.sys.speichern}, nenne das System Motorabgang und bestätige."))
    _schritt(w, ("Insert it with N = 2", "Es mit N = 2 einfügen"),
             ("In the same window select the system and press {dlg.sys.einfuegen}. Enter 2 as the value of N: a "
              "new sheet appears with M2 in place of the placeholder.",
              "Wähle im selben Fenster das System und drücke {dlg.sys.einfuegen}. Gib 2 als Wert von N an: Es "
              "entsteht ein neues Blatt mit M2 anstelle des Platzhalters."),
             None, eingefuegt("2"), vorher=lambda: z.update(blaetter=_blatt_zahl(t)),
             dialog=("Select the system, press {dlg.sys.einfuegen} and enter 2.",
                     "Wähle das System, drücke {dlg.sys.einfuegen} und gib 2 ein."))
    _schritt(w, ("Insert it again with N = 3", "Es erneut mit N = 3 einfügen"),
             ("Insert the system once more and enter 3. The new sheet holds M3; the first insertion is "
              "untouched, so nothing is duplicated.",
              "Füge das System noch einmal ein und gib 3 ein. Das neue Blatt enthält M3; die erste "
              "Einfügung bleibt unberührt, nichts wird doppelt."),
             None, eingefuegt("3"), vorher=lambda: z.update(blaetter=_blatt_zahl(t)),
             dialog=("Select the system, press {dlg.sys.einfuegen} and enter 3.",
                     "Wähle das System, drücke {dlg.sys.einfuegen} und gib 3 ein."))
    _schritt(w, ("Make an option", "Eine Option anlegen"),
             ("Choose {menu.projekt} > {menu.projekt.konf} and press {dlg.konf.option_neu}: name it Conveyor 2. "
              "Then select a sheet in the list, press {dlg.konf.blatt_option} and enter Conveyor 2 to assign the "
              "sheet to it. Press {dlg.vorplan.ok} to save. Sheets without an option are always in.",
              "Wähle {menu.projekt} > {menu.projekt.konf} und drücke {dlg.konf.option_neu}: Nenne sie "
              "Förderband 2. Wähle dann ein Blatt in der Liste, drücke {dlg.konf.blatt_option} und gib "
              "Förderband 2 ein, um das Blatt ihr zuzuordnen. Drücke {dlg.vorplan.ok} zum Speichern. Blätter "
              "ohne Option sind immer dabei."),
             None, lambda: bool(konf()["optionen"]) and bool(konf()["blaetter"]),
             dialog=("Add the option, assign a sheet to it by the exact name of the option and press "
                     "{dlg.vorplan.ok}.",
                     "Lege die Option an, ordne ihr ein Blatt mit dem genauen Namen der Option zu und drücke "
                     "{dlg.vorplan.ok}."))
    _schritt(w, ("Switch a configuration on", "Eine Konfiguration einschalten"),
             ("Open {menu.projekt} > {menu.projekt.konf} again, press {dlg.konf.konfig_neu}, name a "
              "configuration Basic machine and leave the option list empty (the option is off in it). Pick it "
              "in {dlg.konf.aktiv} and press {dlg.vorplan.ok}. The status bar says how many sheets are now left "
              "out of print and export.",
              "Öffne {menu.projekt} > {menu.projekt.konf} erneut, drücke {dlg.konf.konfig_neu}, nenne eine "
              "Konfiguration Grundmaschine und lass die Optionsliste leer (die Option ist darin aus). Wähle sie "
              "bei {dlg.konf.aktiv} und drücke {dlg.vorplan.ok}. Die Statuszeile sagt, wie viele Blätter jetzt "
              "aus Druck und Export herausfallen."),
             None, lambda: bool(konf()["konfigurationen"]) and bool(konf()["aktiv"]),
             dialog=("Add the configuration, pick it as the active one and press {dlg.vorplan.ok}.",
                     "Lege die Konfiguration an, wähle sie als aktive und drücke {dlg.vorplan.ok}."))
    w.ende(("Design by building blocks", "Konstruieren mit Bausteinen"),
           ("Keep your systems in a folder and a new machine is a handful of insertions.",
            "Halte deine Systeme in einem Ordner, dann ist eine neue Maschine eine Handvoll Einfügungen."))


# ------------------------------------------------------------------ 40: ratings, snapshots, revisions
@lektion(40, ("ratings, snapshots and revisions", "Kenndaten, Schnappschüsse und Revisionen"),
         ("ratings, snapshots and revisions", "Kenndaten, Schnappschüsse und Revisionen"))
def l40(w):
    t = w.t
    z = {}
    w.intro(("Lesson 40: ratings, snapshots and revisions", "Lektion 40: Kenndaten, Schnappschüsse und Revisionen"),
            ("You enter ratings in the parts catalogue, freeze the project in a snapshot before a change, "
             "compare and restore it, and mark the revision on the sheet. About ten minutes.",
             "Du trägst Kenndaten im Bauteilkatalog ein, frierst das Projekt vor einer Änderung als "
             "Schnappschuss ein, vergleichst und holst ihn zurück und kennzeichnest die Revision auf dem Blatt. "
             "Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Ratings and revisions", "Kenndaten und Revisionen")
    w.blockleiste()
    q = G(SCHUTZ, "Circuit breaker 3-pole", "Q40")
    w.geraete([q], (60.0,), 160.0)

    def schnappschuesse():
        from relaycad.model import schnappschuss as SN
        p = getattr(t.app, "projekt", None)
        return SN.auflisten(p.ordner) if p is not None else []

    def eigener_eintrag():
        from relaycad.electrical import bauteile as B
        start = {e["typ"].strip().upper() for e in B.start_katalog()}
        for e in _projekt_daten(t).get("bauteile", []) or []:
            if isinstance(e, dict) and str(e.get("typ", "")).strip().upper() not in start:
                n = B.nennwerte(e)
                if all(k in n for k in ("U", "I", "P", "Pv")):
                    return True
        return False

    def gesichert():
        return any(not d.get("automatisch") and d["id"] not in z.get("ids", set()) for d in schnappschuesse())

    def zurueckgeholt():
        return any(d.get("automatisch") and d["id"] not in z.get("auto", set()) for d in schnappschuesse())

    def revision_da():
        from relaycad.electrical import revisionsmarke as RM
        return bool(RM.letzte_revision(_projekt_daten(t)))

    def wolken():
        from relaycad.model.core import Polylinie
        return sum(1 for e in t._liste() if isinstance(e, Polylinie) and getattr(e, "geschlossen", False))

    _schritt(w, ("Ratings in the catalogue", "Kenndaten im Katalog"),
             ("Open {menu.projekt} > {menu.projekt.bauteile}, press {txt.0245} and enter a new type, for example "
              "DEMO PSU, with voltage 24 V, current 5 A, power 120 W and loss 8 W, written the way they are "
              "printed on the part (also 0,75 kW or 500 mA work). Press OK in both windows. The calculations "
              "of the next lesson read these numbers.",
              "Öffne {menu.projekt} > {menu.projekt.bauteile}, drücke {txt.0245} und trage einen neuen Typ ein, "
              "zum Beispiel DEMO PSU, mit Spannung 24 V, Strom 5 A, Leistung 120 W und Verlust 8 W, so "
              "geschrieben, wie sie auf dem Teil stehen (auch 0,75 kW oder 500 mA gehen). Bestätige in beiden "
              "Fenstern mit OK. Die Berechnungen der nächsten Lektion lesen diese Zahlen."),
             None, eigener_eintrag,
             dialog=("Fill TYP and the four rating columns of one new row, press OK, then OK again in the "
                     "catalogue.",
                     "Fülle TYP und die vier Kenndaten-Spalten einer neuen Zeile, bestätige mit OK und dann "
                     "noch einmal OK im Katalog."))
    _schritt(w, ("Take a snapshot", "Einen Schnappschuss machen"),
             ("Choose {menu.projekt} > {menu.projekt.schnapp}, press {dlg.schnapp.speichern} and name the "
              "snapshot Before rebuild. It freezes the project files as they are now, inside the project "
              "folder.",
              "Wähle {menu.projekt} > {menu.projekt.schnapp}, drücke {dlg.schnapp.speichern} und nenne den "
              "Schnappschuss Vor dem Umbau. Er friert die Projektdateien so ein, wie sie jetzt sind, im "
              "Projektordner."),
             None, gesichert, vorher=lambda: z.update(ids={d["id"] for d in schnappschuesse()}),
             dialog=("Press {dlg.schnapp.speichern} and name the snapshot.",
                     "Drücke {dlg.schnapp.speichern} und nenne den Schnappschuss."))
    _schritt(w, ("Change the drawing", "Die Zeichnung ändern"),
             ("Close the snapshot window and change the sheet: place any symbol from the symbol bar, or draw a "
              "line.",
              "Schließe das Schnappschuss-Fenster und ändere das Blatt: Setze ein beliebiges Symbol aus der "
              "Symbolleiste oder zeichne eine Linie."),
             lambda: t._rect_blockleiste(), lambda: len(t._liste()) > z.get("n0", 0),
             vorher=lambda: z.update(n0=len(t._liste())))
    _schritt(w, ("Compare, then restore", "Vergleichen, dann zurückholen"),
             ("Open {menu.projekt} > {menu.projekt.schnapp}, select the snapshot and press "
              "{dlg.schnapp.vergleichen}: the added, removed and changed elements are listed sheet by sheet. "
              "Then press {dlg.schnapp.wiederherstellen} and confirm. Your change disappears; the state before "
              "the restore is saved as an automatic snapshot, marked with a star.",
              "Öffne {menu.projekt} > {menu.projekt.schnapp}, wähle den Schnappschuss und drücke "
              "{dlg.schnapp.vergleichen}: Hinzugefügte, entfernte und geänderte Elemente stehen blattweise in "
              "der Liste. Drücke dann {dlg.schnapp.wiederherstellen} und bestätige. Deine Änderung verschwindet; "
              "der Stand vor dem Zurückholen wird als automatischer Schnappschuss gesichert, mit einem Stern "
              "markiert."),
             None, zurueckgeholt,
             vorher=lambda: z.update(auto={d["id"] for d in schnappschuesse() if d.get("automatisch")}),
             dialog=("Select the snapshot, press {dlg.schnapp.vergleichen}, then "
                     "{dlg.schnapp.wiederherstellen} and confirm.",
                     "Wähle den Schnappschuss, drücke {dlg.schnapp.vergleichen}, dann "
                     "{dlg.schnapp.wiederherstellen} und bestätige."))
    _schritt(w, ("Fill the revision table", "Die Revisionstabelle füllen"),
             ("Open {menu.projekt} > {menu.projekt.eigenschaften}. In the revision table enter the index A, the "
              "change Rebuilt and your name in the first row. The table feeds the title block, and the last "
              "index is the one the revision mark uses. Press OK.",
              "Öffne {menu.projekt} > {menu.projekt.eigenschaften}. Trage in der Revisionstabelle in der ersten "
              "Zeile den Index A, die Änderung Umbau und deinen Namen ein. Die Tabelle speist das Schriftfeld, "
              "und der letzte Index ist der, den die Revisionsmarke benutzt. Bestätige mit OK."),
             None, revision_da,
             dialog=("Fill the Index column of the revision table and press OK.",
                     "Fülle die Spalte Stand der Revisionstabelle und bestätige mit OK."))
    _schritt(w, ("Mark the change with a cloud", "Die Änderung mit einer Wolke kennzeichnen"),
             ("Select the breaker and choose {menu.projekt} > {menu.projekt.revmarke}. A cloud is drawn around "
              "the selection with a triangle that carries the last revision index.",
              "Wähle den Schalter und {menu.projekt} > {menu.projekt.revmarke}. Um die Auswahl wird eine Wolke "
              "gezeichnet, dazu ein Dreieck mit dem letzten Revisionsindex."),
             lambda: t._rect_mm(*q.rahmen(), pad=6), lambda: wolken() >= z.get("w0", 0) + 2,
             vorher=lambda: z.update(w0=wolken()))
    w.ende(("Every change has a trace", "Jede Änderung hinterlässt eine Spur"),
           ("Snapshot before big changes and mark every revision on the sheet.",
            "Mache vor großen Änderungen einen Schnappschuss und kennzeichne jede Revision auf dem Blatt."))


# ------------------------------------------------------------------ 41: cable sizing and heat load
def _kabel_ergebnis(strom, laenge, gruppe):
    """(result dict, the first line of the dialog's answer in the interface language) for the dialog defaults."""
    from relaycad.common.i18n import tr
    from relaycad.electrical import kabel_rechnung as KR
    r = KR.berechne(float(strom), float(laenge), 400.0, 3, 0.85, "C", 30.0, int(gruppe))
    zeile = tr("msg.rechnen.querschnitt", q="%g" % r["querschnitt"], iz="%.1f" % r["strom_zul"],
               ib="%.1f" % float(strom))
    return r, zeile


@lektion(41, ("cable sizing and heat load", "Kabelquerschnitt und Wärmelast"),
         ("cable sizing and heat load", "Kabelquerschnitt und Wärmelast"))
def l41(w):
    t = w.t
    w.intro(("Lesson 41: cable sizing and heat load", "Lektion 41: Kabelquerschnitt und Wärmelast"),
            ("Two calculation screens: the cable cross-section for a motor feeder and the heat load of the "
             "parts on your sheets. Both are design aids, not certified calculations. About ten minutes.",
             "Zwei Berechnungsfenster: der Kabelquerschnitt für einen Motorabgang und die Wärmelast der Teile "
             "auf deinen Blättern. Beide sind Auslegungshilfen, keine zertifizierten Berechnungen. Etwa zehn "
             "Minuten."))
    w.projekt()
    w.blatt("Calculations", "Berechnungen")
    w.blockleiste()
    spalte = [G(SCHUTZ, "Motor protection switch 3-pole", "Q41", "MPCB 6-10 A"),
              G("04 Coils and actuators", "Contactor 3-pole with auxiliary blocks", "K41", "CONTACTOR 9 A"),
              G("05 Motors and drives", "Motor 3 phase", "M41", "AUX FAN 0.2 kW")]
    w.geraete(spalte, (60.0,), 160.0)

    def katalog():
        return [e for e in (_projekt_daten(t).get("bauteile", []) or []) if isinstance(e, dict)]

    def standardteile():
        return any(str(e.get("typ", "")).strip().upper() == "MPCB 6-10 A" and e.get("verlust") for e in katalog())

    def fan_eintrag():
        from relaycad.electrical import bauteile as B
        return any(str(e.get("typ", "")).strip().upper() == "AUX FAN 0.2 KW" and "Pv" in B.nennwerte(e)
                   for e in katalog())

    def waerme_text():
        from relaycad.common.i18n import tr
        fw = _fenster(t, tr("dlg.rechnen.waerme"))
        return _fenster_texte(fw) if fw is not None else None

    def kabel_zeigt(strom, laenge, gruppe):
        def f():
            from relaycad.common.i18n import tr
            fw = _fenster(t, tr("dlg.rechnen.kabel"))
            if fw is None:
                return False
            return _kabel_ergebnis(strom, laenge, gruppe)[1] in _fenster_texte(fw)
        return f

    def kabel_text(strom, laenge, gruppe, en, de):
        """A step text that quotes the result the dialog will show (worked out with the same function)."""
        r, _zeile = _kabel_ergebnis(strom, laenge, gruppe)
        grund_en = "the voltage drop" if r["grund"] == "spannungsfall" else "the current rating"
        grund_de = "der Spannungsfall" if r["grund"] == "spannungsfall" else "die Strombelastbarkeit"
        return lambda: _x(en % ("%g" % r["querschnitt"], grund_en, "%.1f" % r["dU_prozent"]),
                          de % ("%g" % r["querschnitt"], grund_de, "%.1f" % r["dU_prozent"]))

    def fan_fehlt():
        txt = waerme_text()
        return txt is not None and "AUX FAN 0.2 kW" in txt

    def fan_ok():
        txt = waerme_text()
        return txt is not None and "AUX FAN 0.2 kW" not in txt

    _schritt(w, ("Add the standard parts", "Die Standardteile ergänzen"),
             ("The heat load reads the power loss of each type from the parts catalogue. Open "
              "{menu.projekt} > {menu.projekt.bauteile}, press {dlg.bauteil.start} and then OK. The devices on "
              "this sheet have the types MPCB 6-10 A and CONTACTOR 9 A from the standard list, and AUX FAN "
              "0.2 kW, which is not in it.",
              "Die Wärmelast liest die Verlustleistung jedes Typs aus dem Bauteilkatalog. Öffne "
              "{menu.projekt} > {menu.projekt.bauteile}, drücke {dlg.bauteil.start} und dann OK. Die Geräte "
              "auf diesem Blatt haben die Typen MPCB 6-10 A und CONTACTOR 9 A aus der Standardliste und AUX "
              "FAN 0.2 kW, der nicht darin steht."),
             None, standardteile, nur_wenn=lambda: not standardteile(),
             dialog=("Press {dlg.bauteil.start}, then OK.", "Drücke {dlg.bauteil.start} und dann OK."))
    _schritt(w, ("Run the heat load", "Die Wärmelast rechnen"),
             ("Choose {menu.projekt} > {menu.projekt.waerme}. The losses of the parts list of the whole project "
              "are added up. The answer names the smallest cabinet that gives off that heat without cooling "
              "(at 35 degrees inside, 25 outside and a 20 % margin), or says how much cooling is missing. "
              "Another line lists the types without a loss value: AUX FAN 0.2 kW is among them. Close the "
              "window with OK.",
              "Wähle {menu.projekt} > {menu.projekt.waerme}. Die Verluste der Stückliste des ganzen Projekts "
              "werden addiert. Die Antwort nennt den kleinsten Schrank, der diese Wärme ohne Kühlung abgibt "
              "(bei 35 Grad innen, 25 außen und 20 % Reserve), oder sagt, wie viel Kühlleistung fehlt. Eine "
              "weitere Zeile nennt die Typen ohne Verlustwert: AUX FAN 0.2 kW gehört dazu. Schließe das Fenster "
              "mit OK."),
             None, fan_fehlt)
    _schritt(w, ("Fill in the missing loss", "Den fehlenden Verlust eintragen"),
             ("Open {menu.projekt} > {menu.projekt.bauteile}, press {txt.0247}, select the row AUX FAN 0.2 kW, "
              "press {txt.0246} and enter a loss of 4 W. Press OK in both windows.",
              "Öffne {menu.projekt} > {menu.projekt.bauteile}, drücke {txt.0247}, wähle die Zeile AUX FAN "
              "0.2 kW, drücke {txt.0246} und trage einen Verlust von 4 W ein. Bestätige in beiden Fenstern "
              "mit OK."),
             None, fan_eintrag,
             dialog=("Take over the types, edit the row of AUX FAN 0.2 kW, enter the loss and press OK twice.",
                     "Übernimm die Typen, bearbeite die Zeile AUX FAN 0.2 kW, trage den Verlust ein und "
                     "bestätige zweimal mit OK."))
    _schritt(w, ("Calculate again", "Erneut rechnen"),
             ("Choose {menu.projekt} > {menu.projekt.waerme} again. The total has grown by the new loss and the "
              "fan is no longer in the list of types without a value.",
              "Wähle {menu.projekt} > {menu.projekt.waerme} erneut. Die Summe ist um den neuen Verlust "
              "gewachsen, und der Lüfter steht nicht mehr in der Liste der Typen ohne Wert."),
             None, fan_ok)
    _schritt(w, ("Size a cable", "Ein Kabel auslegen"),
             kabel_text(32, 50, 1,
                        "Choose {menu.projekt} > {menu.projekt.kabel}. Enter an operating current of 32 A and a "
                        "length of 50 m (one way) and press {dlg.rechnen.berechnen}. The other fields keep their "
                        "values: 400 V, 3 phases, cos phi 0.85, 30 degrees, installation method C, one cable. "
                        "Expected: %s mm2, decided by %s (voltage drop %s %%).",
                        "Wähle {menu.projekt} > {menu.projekt.kabel}. Gib einen Betriebsstrom von 32 A und eine "
                        "Länge von 50 m (einfach) ein und drücke {dlg.rechnen.berechnen}. Die anderen Felder "
                        "behalten ihre Werte: 400 V, 3 Phasen, cos phi 0.85, 30 Grad, Verlegeart C, ein Kabel. "
                        "Erwartet: %s mm2, bestimmt durch %s (Spannungsfall %s %%)."),
             None, kabel_zeigt(32, 50, 1),
             dialog=("Enter 32 for the current and 50 for the length, then press {dlg.rechnen.berechnen}.",
                     "Trage 32 als Strom und 50 als Länge ein und drücke {dlg.rechnen.berechnen}."))
    _schritt(w, ("A longer run", "Eine längere Strecke"),
             kabel_text(32, 100, 1,
                        "Change the length to 100 m and calculate again. Expected: %s mm2, decided by %s "
                        "(voltage drop %s %%). A long run needs more copper although the current is the same.",
                        "Ändere die Länge auf 100 m und rechne erneut. Erwartet: %s mm2, bestimmt durch %s "
                        "(Spannungsfall %s %%). Eine lange Strecke braucht mehr Kupfer, obwohl der Strom "
                        "gleich bleibt."),
             lambda: None, kabel_zeigt(32, 100, 1),
             dialog=("Enter 100 for the length and press {dlg.rechnen.berechnen}.",
                     "Trage 100 als Länge ein und drücke {dlg.rechnen.berechnen}."))
    _schritt(w, ("Bundled cables", "Gebündelte Kabel"),
             kabel_text(32, 100, 4,
                        "Set the field for bundled cables to 4 and calculate again. Expected: %s mm2, decided "
                        "by %s (voltage drop %s %%). Cables that run together heat each other, so each may "
                        "carry less current.",
                        "Setze das Feld für gebündelte Kabel auf 4 und rechne erneut. Erwartet: %s mm2, "
                        "bestimmt durch %s (Spannungsfall %s %%). Kabel, die zusammen laufen, erwärmen "
                        "einander, deshalb darf jedes weniger Strom tragen."),
             lambda: None, kabel_zeigt(32, 100, 4),
             dialog=("Enter 4 for the bundled cables and press {dlg.rechnen.berechnen}.",
                     "Trage 4 für die gebündelten Kabel ein und drücke {dlg.rechnen.berechnen}."))
    w.ende(("Numbers, not guesses", "Zahlen statt Schätzungen"),
           ("Keep the ratings in the catalogue and every calculation uses the same numbers. The cable tables "
            "live in a data file, so a different standard can replace them.",
            "Halte die Kenndaten im Katalog, dann benutzt jede Berechnung dieselben Zahlen. Die Kabeltabellen "
            "liegen in einer Datendatei, eine andere Norm kann sie ersetzen."))


# ------------------------------------------------------------------ 42: terminal strips
@lektion(42, ("terminal strips", "Klemmenleisten"), ("terminal strips", "Klemmenleisten"))
def l42(w):
    t = w.t
    z = {}
    w.intro(("Lesson 42: terminal strips", "Lektion 42: Klemmenleisten"),
            ("You place a terminal strip from a template, save a strip as your own template, stack terminals "
             "into one multi-level terminal and find things with the project navigator. About ten minutes.",
             "Du setzt eine Klemmenleiste aus einer Vorlage, speicherst eine Leiste als eigene Vorlage, "
             "stapelst Klemmen zu einer Mehrstockklemme und findest mit dem Projekt-Navigator alles wieder. "
             "Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Terminal strips", "Klemmenleisten")
    w.blockleiste()

    def klemmen():
        from relaycad.model.core import Klemme
        return [e for e in t._liste() if isinstance(e, Klemme)]

    def leiste_da():
        from relaycad.electrical import klemmenleiste as KL
        kl = klemmen()
        nummern = {str(k.werte.get("NUM", "")).strip() for k in kl}
        reserve, _alle = KL.reserve_zaehlen(kl)
        return len(kl) >= z.get("k0", 0) + 7 and {"PE", "L1", "L2", "L3", "N"} <= nummern and reserve >= 2

    def eigene_vorlagen():
        from relaycad.electrical import klemmenleiste as KL
        return set(KL.vorlagen(_projekt_daten(t))) - set(KL.VORLAGEN)

    def gestapelt():
        return any(getattr(k, "ebene", 1) >= 2 for k in klemmen())

    def navigator_gesucht():
        nav = getattr(t.app, "_navigator_fenster", None)
        try:
            if nav is None or not nav.winfo_exists():
                return False
        except Exception:
            return False
        for c in _unterwidgets(nav):
            try:
                if c.winfo_class() == "TEntry" and c.get().strip():
                    return True
            except Exception:
                pass
        return False

    _schritt(w, ("A strip from a template", "Eine Leiste aus der Vorlage"),
             ("Choose {menu.projekt} > {menu.projekt.kvorl}, pick the template power (PE, L1, L2, L3, N), name "
              "the strip -X1, set {dlg.kvorl.reserve} to 2 and press {dlg.kvorl.platzieren}. The strip is placed "
              "above the existing drawing with the two reserve terminals marked; zoom out with the mouse wheel "
              "if you do not see it.",
              "Wähle {menu.projekt} > {menu.projekt.kvorl}, nimm die Vorlage power (PE, L1, L2, L3, N), nenne "
              "die Leiste -X1, stelle {dlg.kvorl.reserve} auf 2 und drücke {dlg.kvorl.platzieren}. Die Leiste "
              "wird über der vorhandenen Zeichnung gesetzt, die zwei Reserveklemmen sind gekennzeichnet; zoome "
              "mit dem Mausrad heraus, falls du sie nicht siehst."),
             None, leiste_da, vorher=lambda: z.update(k0=len(klemmen())),
             dialog=("Pick power, name the strip -X1, enter 2 for the reserve terminals and press "
                     "{dlg.kvorl.platzieren}.",
                     "Wähle power, nenne die Leiste -X1, trage 2 Reserveklemmen ein und drücke "
                     "{dlg.kvorl.platzieren}."))
    _schritt(w, ("Your own template", "Eine eigene Vorlage"),
             ("Select the terminals of the strip with a selection window, open {menu.projekt} > "
              "{menu.projekt.kvorl} and press {dlg.kvorl.speichern}. Name the template My power strip. It is "
              "stored in the project and offered in the template list from now on.",
              "Wähle die Klemmen der Leiste mit einem Auswahlfenster, öffne {menu.projekt} > "
              "{menu.projekt.kvorl} und drücke {dlg.kvorl.speichern}. Nenne die Vorlage Meine Leiste. Sie wird "
              "im Projekt gespeichert und steht ab jetzt in der Vorlagenliste."),
             None, lambda: bool(eigene_vorlagen() - z.get("vorlagen", set())),
             vorher=lambda: z.update(vorlagen=eigene_vorlagen()),
             dialog=("With the terminals selected press {dlg.kvorl.speichern} and name the template.",
                     "Drücke bei gewählten Klemmen {dlg.kvorl.speichern} und nenne die Vorlage."))
    _schritt(w, ("Stack terminals", "Klemmen stapeln"),
             ("Select the two reserve terminals and choose {menu.projekt} > {menu.projekt.stapel}. They become "
              "the levels of one terminal with the same strip and number, marked E2 in the box. The terminal "
              "list shows them as 3, 3 (E2).",
              "Wähle die zwei Reserveklemmen und {menu.projekt} > {menu.projekt.stapel}. Sie werden zu den "
              "Ebenen einer Klemme mit derselben Leiste und Nummer, im Kasten mit E2 gekennzeichnet. Die "
              "Klemmenliste zeigt sie als 3, 3 (E2)."),
             None, gestapelt, nur_wenn=lambda: not gestapelt())
    _schritt(w, ("Find anything", "Alles finden"),
             ("Choose {menu.projekt} > {menu.projekt.nav}. Devices, terminals, cables and connectors of the "
              "whole project are in one list. Type X1 into the search field, then double-click an entry to "
              "jump to its symbol. Leave the window open until this card goes on.",
              "Wähle {menu.projekt} > {menu.projekt.nav}. Geräte, Klemmen, Kabel und Stecker des ganzen Projekts "
              "stehen in einer Liste. Tippe X1 ins Suchfeld und doppelklicke dann einen Eintrag, um zu seinem "
              "Symbol zu springen. Lass das Fenster offen, bis diese Karte weitergeht."),
             None, navigator_gesucht,
             dialog=("Type X1 into the search field and double-click an entry.",
                     "Tippe X1 ins Suchfeld und doppelklicke einen Eintrag."))
    w.ende(("Strips in minutes", "Leisten in Minuten"),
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
