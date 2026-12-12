"""relaycad_skin/lektionen_neu.py - series 3, the new features series, lessons 30 onward (BSD-3-Clause).

One lesson (sometimes two) per feature of docs/FEATURE_PLAN.md, written in the release that adds the
feature. The lessons register in the same tables as lessons 3 to 29 (lektionen_plc.LEKTIONEN ...);
this module adds the numbers and the tracks of the Help menu."""
from relaycad_skin.lektionen import Geraet as G
from relaycad_skin.lektionen_plc import KONT, SCHUTZ, SPULE, lektion

SPUREN = (
    (("Symbols", "Symbole"), (30,)),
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
