"""relaycad_skin/lektionen_neu.py - series 3, the new features series, lessons 30 onward (BSD-3-Clause).

One lesson (sometimes two) per feature of docs/FEATURE_PLAN.md, written in the release that adds the
feature. The lessons register in the same tables as lessons 3 to 29 (lektionen_plc.LEKTIONEN ...);
this module adds the numbers and the tracks of the Help menu."""
from relaycad.model.core import BlockReferenz
from relaycad_skin.lektionen import Geraet as G
from relaycad_skin.lektionen_cad import _anz, _fertig, _ueberspringen
from relaycad_skin.lektionen_plc import KONT, SCHUTZ, SPULE, _x, lektion


SPUREN = (
    (("Symbols", "Symbole"), (30,)),
    (("Reuse", "Wiederverwenden"), (31,)),
)


# ================================================================== 30
@lektion(30, ("the new symbols", "Die neuen Symbole"), ("the new symbols", "Die neuen Symbole"))
def l30(w):
    t = w.t
    w.intro(("Lesson 30: the new symbols", "Lektion 30: die neuen Symbole"),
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
@lektion(31, ("macros: save and reuse a circuit", "Makros: einen Stromkreis speichern und wiederverwenden"),
         ("macros: save and reuse a circuit", "Makros: einen Stromkreis speichern und wiederverwenden"))
def l31(w):
    t = w.t
    w.intro(("Lesson 31: macros", "Lektion 31: Makros"),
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
