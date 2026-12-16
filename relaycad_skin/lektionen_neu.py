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


# ---- helpers of lessons 31 to 35: they read the real state of the program (dialogs, sheet, settings)
def _n3_fenster(t, titel):
    """The open dialog window with this title, or None."""
    try:
        for wdg in t.app.root.winfo_children():
            if wdg.winfo_class() == "Toplevel" and wdg.winfo_viewable() and wdg.title() == titel:
                return wdg
    except Exception:
        pass
    return None


def _n3_befunde(t):
    """The findings the open project check window shows now (None: the window is not open)."""
    from relaycad.common.i18n import tr
    d = _n3_fenster(t, tr("dlg.pr.titel"))
    return None if d is None else list(getattr(d, "_befunde", []))


def _n3_befund_da(t, *teile):
    """True when the project check window lists a finding whose text holds all of these parts."""
    b = _n3_befunde(t)
    return b is not None and any(all(x in f.text for x in teile) for f in b)


def _n3_regel_da(t, regel):
    """True when the net rule finds something on the open sheet (the same function the project check uses)."""
    from relaycad.electrical import potentiale
    try:
        return bool(potentiale.netz_befunde(t._liste(), (regel,)))
    except Exception:
        return False


def _n3_ind(g, t):
    """The device name of a placed lesson device, upper case, without a leading minus."""
    from relaycad_skin.lektionen import wert
    return wert(g.finden(t), "IND").strip().upper().lstrip("-")


def _n3_suche(t):
    """What is typed into the search field of the symbol bar."""
    try:
        return t.app._blockleiste.suche_var.get().strip().lower()
    except Exception:
        return ""


# ================================================================== 30
@lektion(31, ("the new symbols", "Die neuen Symbole"), ("the new symbols", "Die neuen Symbole"))
def l30(w):
    t = w.t
    a = t.app
    w.intro(("Lesson 31: the new symbols", "Lektion 31: die neuen Symbole"),
            ("The library grew by switches, protection devices and relays. You learn to find a symbol "
             "fast (search, Recent row, preview) and build a small timed-start circuit with the new parts. "
             "About ten minutes.",
             "Die Bibliothek ist um Schalter, Schutzgeräte und Relais gewachsen. Du lernst, ein Symbol schnell "
             "zu finden (Suche, Zeile Zuletzt benutzt, Vorschau), und baust mit den neuen Teilen einen kleinen "
             "Zeitstart-Stromkreis. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("New symbols", "Neue Symbole")
    w.blockleiste()
    w.add(titel=_x("Search the library", "Die Bibliothek durchsuchen"),
          text=_x("In the symbol bar click the field Search blocks and type: key switch. The list shows "
                  "every symbol whose name or folder holds all the words, from all folders at once. "
                  "Click an entry to see its preview.",
                  "Klicke in der Symbolleiste in das Feld Blöcke suchen und tippe: key switch. Die Liste zeigt "
                  "jedes Symbol, in dessen Name oder Ordner alle Wörter vorkommen, aus allen Ordnern auf einmal. "
                  "Klicke einen Eintrag an, um seine Vorschau zu sehen."),
          ziel=t._rect_blockleiste,
          fertig=lambda: "key" in _n3_suche(t) and "switch" in _n3_suche(t),
          knoepfe=_ueberspringen())
    spalte = [G(SCHUTZ, "Thermal-magnetic breaker 1-pole", "F30", "B10"),
              G(KONT, "Key switch NO", "S30"),
              G("04 Coils and actuators", "Relay coil", "K30")]
    w.geraete(spalte, (60.0, 110.0), 160.0)
    lampe = [G(KONT, "NO contact on-delay", "K30", spalte=1, neben=True),
             G(SPULE, "Indicator Lamp", "H30", "24 V", spalte=1)]
    w.geraete(lampe, (110.0,), 160.0)

    def modus():
        try:
            return a._blockleiste.schnell_modus.get()
        except Exception:
            return ""

    w.add(titel=_x("The Recent row", "Die Zeile Zuletzt benutzt"),
          text=_x("Above the search field a row of small buttons shows the symbols you placed last: one "
                  "click starts placing that symbol again. Switch the row to Most used to see your favourites "
                  "instead.",
                  "Über dem Suchfeld zeigt eine Reihe kleiner Knöpfe die zuletzt gesetzten Symbole: Ein Klick "
                  "startet das Setzen dieses Symbols erneut. Schalte die Zeile auf Am häufigsten, um stattdessen "
                  "deine Favoriten zu sehen."),
          ziel=t._rect_blockleiste,
          fertig=lambda: modus() == "haeufig",
          knoepfe=_ueberspringen())
    w.add(titel=_x("Back to Recent", "Zurück zu Zuletzt benutzt"),
          text=_x("Switch the row back to Recent.", "Schalte die Zeile zurück auf Zuletzt benutzt."),
          ziel=t._rect_blockleiste,
          fertig=lambda: modus() == "zuletzt",
          knoepfe=_ueberspringen())
    w.felder(lampe[0], ("TYP",), ("Set the delay", "Die Verzögerung eintragen"),
             ("Double-click the contact K30 and enter 5 s as the type: the delay lives in the device data. "
              "The contact and the relay coil share the name K30, so the contact closes 5 s after the coil "
              "is energised.",
              "Doppelklicke den Kontakt K30 und trage 5 s als Typ ein: Die Verzögerung steht in den "
              "Gerätedaten. Kontakt und Relaisspule tragen denselben Namen K30, der Kontakt schließt also "
              "5 s nach dem Einschalten der Spule."))
    w.add(titel=_x("Find more new symbols", "Weitere neue Symbole finden"),
          text=_x("Empty the search field and search for another new symbol: pull-cord, foot, level, flow, "
                  "fuse-switch, latching or plug-in. Click a hit to see its preview. The new symbols sit in "
                  "the folders Contacts and switches, Protection, Coils and actuators and Relays and "
                  "monitoring.",
                  "Leere das Suchfeld und suche ein weiteres neues Symbol: pull-cord, foot, level, flow, "
                  "fuse-switch, latching oder plug-in. Klicke einen Treffer an, um die Vorschau zu sehen. Die "
                  "neuen Symbole liegen in den Ordnern Schalter, Schutz, Spulen und Relais."),
          ziel=t._rect_blockleiste,
          fertig=lambda: bool(_n3_suche(t)) and "key" not in _n3_suche(t) and _n3_treffer(t),
          knoepfe=_ueberspringen())
    w.bericht(["stueckliste"], ("List the parts", "Teile auflisten"))
    w.ende(("The new symbols work", "Die neuen Symbole funktionieren"),
           ("The new symbols are devices like any other: they appear in the lists and take part in the net "
            "list. The search and the Recent row get you to any symbol in seconds.",
            "Die neuen Symbole sind Geräte wie alle anderen: Sie erscheinen in den Listen und nehmen am Netz "
            "teil. Mit Suche und Zeile Zuletzt benutzt bist du in Sekunden bei jedem Symbol."))


def _n3_treffer(t):
    """True when a hit of the symbol search is selected in the list of the symbol bar."""
    try:
        return bool(t.app._blockleiste.liste.selection())
    except Exception:
        return False


# ================================================================== 31
@lektion(32, ("macros: save and reuse a circuit", "Makros: einen Stromkreis speichern und wiederverwenden"),
         ("macros: save and reuse a circuit", "Makros: einen Stromkreis speichern und wiederverwenden"))
def l31(w):
    import os
    import time
    t = w.t
    a = t.app
    w.intro(("Lesson 32: macros", "Lektion 32: Makros"),
            ("A macro is a piece of a drawing saved as a file and inserted anywhere, with its devices renumbered. "
             "You save a circuit as a macro for the user and for the project, insert it, and delete a macro. "
             "About ten minutes.",
             "Ein Makro ist ein Zeichnungsausschnitt, als Datei gespeichert und überall einfügbar, mit "
             "umnummerierten Geräten. Du speicherst einen Stromkreis als Makro für den Benutzer und für das "
             "Projekt, fügst ihn ein und löschst ein Makro. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Macros", "Makros")
    w.blockleiste()
    spalte = [G(KONT, "NO push-button switch", "S31"),
              G(KONT, "NO contact", "K31"),
              G(SPULE, "Coil", "K31")]
    w.geraete(spalte, (60.0,), 160.0)
    n0 = {}

    def makros():
        from relaycad.model import macros as MK
        try:
            return MK.auflisten(*a._makro_ordner())
        except Exception:
            return []

    def neu_gespeichert(name, quelle):
        """A macro of this name and place written since the step began."""
        for m in makros():
            try:
                if (m["name"].strip().lower() == name and m["quelle"] == quelle
                        and os.path.getmtime(m["pfad"]) >= n0.get("zeit", 0.0) - 1.0):
                    return True
            except OSError:
                pass
        return False

    def vorhanden(name, quelle):
        return any(m["name"].strip().lower() == name and m["quelle"] == quelle for m in makros())

    def namen():
        out = []
        for e in t._liste():
            if isinstance(e, BlockReferenz):
                ind = str(e.attribute.get("IND", "")).strip()
                if ind:
                    out.append(ind)
        return out

    w.add(titel=_x("Select the circuit", "Den Stromkreis wählen"),
          text=_x("Drag a selection window around the push button, the contact and the coil, wires "
                  "included. A macro holds what is selected.",
                  "Ziehe ein Auswahlfenster um Taster, Kontakt und Spule, Leitungen eingeschlossen. Ein Makro "
                  "enthält, was gewählt ist."),
          ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6),
          fertig=lambda: sum(1 for e in (getattr(a, "auswahl", []) or []) if isinstance(e, BlockReferenz)) >= 3,
          knoepfe=_ueberspringen())
    w.add(titel=_x("Save it for the user", "Für den Benutzer speichern"),
          text=_x("Choose {menu.bearbeiten} > {menu.bearbeiten.makro_speichern}, name it Start stop and answer "
                  "No to the question about the project folder. The macro goes to the folder of your user "
                  "account and is there in every project.",
                  "Wähle {menu.bearbeiten} > {menu.bearbeiten.makro_speichern}, nenne es Start stop und "
                  "antworte Nein auf die Frage nach dem Projektordner. Das Makro liegt im Ordner deines "
                  "Benutzerkontos und steht in jedem Projekt bereit."),
          dialog_text=_x("Type the name, press OK, then answer No to the project folder question.",
                         "Namen eintippen, mit OK bestätigen, dann die Frage nach dem Projektordner mit Nein "
                         "beantworten."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          vorher=lambda: n0.update(zeit=time.time()),
          fertig=lambda: neu_gespeichert("start stop", "benutzer"),
          hinweis=lambda: (_x("The macro must stay selected and the name must be Start stop. If a macro of "
                              "that name exists, answer Yes to replace it.",
                              "Das Makro braucht eine Auswahl und den Namen Start stop. Gibt es schon "
                              "eines mit dem Namen, antworte Ja zum Ersetzen.")
                           if not neu_gespeichert("start stop", "benutzer") else ""),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Save it for the project", "Für das Projekt speichern"),
          text=_x("Save the same selection once more as {menu.bearbeiten} > {menu.bearbeiten.makro_speichern}, "
                  "name it Start stop project and answer Yes to the project folder question. That macro goes "
                  "to the folder macros next to the project, so a project folder can be handed on with its "
                  "own macros.",
                  "Speichere dieselbe Auswahl noch einmal mit {menu.bearbeiten} > "
                  "{menu.bearbeiten.makro_speichern}, nenne es Start stop Projekt und antworte Ja auf die "
                  "Frage nach dem Projektordner. Dieses Makro liegt im Ordner makros neben dem Projekt, ein "
                  "Projektordner lässt sich also mit seinen eigenen Makros weitergeben."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          vorher=lambda: n0.update(zeit=time.time()),
          fertig=lambda: neu_gespeichert("start stop project", "projekt")
          or neu_gespeichert("start stop projekt", "projekt"),
          hinweis=lambda: (_x("Answer Yes to the question about the project folder.",
                              "Beantworte die Frage nach dem Projektordner mit Ja.")
                           if not neu_gespeichert("start stop project", "projekt")
                           and not neu_gespeichert("start stop projekt", "projekt") else ""),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Insert it again", "Erneut einfügen"),
          text=_x("Choose {menu.bearbeiten} > {menu.bearbeiten.makro_einfuegen}. The list shows the macros of "
                  "the user and of the project. Double-click Start stop: the circuit hangs on the mouse like a "
                  "paste. Click a free spot to the right of the original.",
                  "Wähle {menu.bearbeiten} > {menu.bearbeiten.makro_einfuegen}. Die Liste zeigt die Makros des "
                  "Benutzers und des Projekts. Doppelklicke Start stop: Der Stromkreis hängt wie beim Einfügen "
                  "an der Maus. Klicke rechts neben dem Original auf eine freie Stelle."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          vorher=lambda: n0.update(n=_anz(t, BlockReferenz)),
          fertig=lambda: _anz(t, BlockReferenz) >= n0.get("n", 0) + 3 and not getattr(a, "_paste_aktiv", False),
          knoepfe=_ueberspringen())

    def renummeriert():
        n = namen()
        return "Devices now on the sheet: %s." % ", ".join(sorted(n)) if n else ""

    w.info(("The devices renumber themselves", "Die Geräte nummerieren sich um"),
           lambda: _x("Look at the inserted circuit: the coil got the next free number, and the contact "
                      "follows its coil. %s A macro keeps wires and layout; only the numbers change."
                      % (renummeriert()),
                      "Sieh dir den eingefügten Stromkreis an: Die Spule hat die nächste freie Nummer "
                      "bekommen, und der Kontakt folgt seiner Spule. %s Ein Makro behält Leitungen und "
                      "Anordnung; nur die Nummern ändern sich."
                      % (renummeriert().replace("Devices now on the sheet", "Geräte auf dem Blatt"))),
           ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6))
    w.add(titel=_x("Delete a macro", "Ein Makro löschen"),
          text=_x("Open {menu.bearbeiten} > {menu.bearbeiten.makro_einfuegen} again, select Start stop (User) "
                  "and press Delete. The file is removed; the project macro stays, so you can still insert "
                  "it later.",
                  "Öffne {menu.bearbeiten} > {menu.bearbeiten.makro_einfuegen} erneut, wähle Start stop "
                  "(Benutzer) und drücke Löschen. Die Datei wird entfernt; das Projektmakro bleibt, du kannst "
                  "es also später noch einfügen."),
          ziel=lambda: t._rect_menue("menu.bearbeiten"),
          fertig=lambda: not vorhanden("start stop", "benutzer"),
          knoepfe=_ueberspringen())
    w.ende(("Reuse is one click", "Wiederverwenden mit einem Klick"),
           ("Macros are plain files: copy a macro folder to a colleague to share your circuits.",
            "Makros sind einfache Dateien: Kopiere einen Makroordner zu einem Kollegen, um deine Stromkreise "
            "zu teilen."))


# ================================================================== 32
@lektion(33, ("the rule check", "Die Regelprüfung"), ("the rule check", "Die Regelprüfung"))
def l32(w):
    from relaycad.electrical import potentiale as POT
    from relaycad_skin.lektionen import anordnen
    from relaycad_skin.lektionen_plc import MOTOR
    t = w.t
    a = t.app
    w.intro(("Lesson 33: the rule check", "Lektion 33: die Regelprüfung"),
            ("The project check follows the wires and reports mistakes by rule: coil and contact that do not "
             "pair, a motor without protective device, two supplies on one wire, two outputs on one wire. You "
             "draw each mistake, find it in the check window and fix it. About fifteen minutes.",
             "Die Projektprüfung folgt den Leitungen und meldet Fehler nach Regeln: Spule und Kontakt, die "
             "nicht zusammenpassen, ein Motor ohne Schutzgerät, zwei Versorgungen auf einer Leitung, zwei "
             "Ausgänge auf einer Leitung. Du zeichnest jeden Fehler, findest ihn im Prüffenster und "
             "behebst ihn. Etwa fünfzehn Minuten."))
    w.projekt()
    w.blatt("Rule check", "Regelprüfung")
    w.blockleiste()
    spalte = [G(KONT, "NO push-button switch", "S60"),
              G(KONT, "NO contact", "K61"),
              G(SPULE, "Coil", "K60")]
    w.geraete(spalte, (40.0,), 160.0)
    w.info(("A circuit with one mistake", "Ein Stromkreis mit einem Fehler"),
           ("The coil is K60, but the contact above it is K61, a coil that does not exist. That is the "
            "rule Coil and contact.",
            "Die Spule ist K60, der Kontakt darüber aber K61, eine Spule, die es nicht gibt. Das ist die "
            "Regel Spule und Kontakt."),
           ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6))
    w.add(titel=_x("Run the project check", "Die Projektprüfung starten"),
          text=_x("Choose {menu.projekt} > {menu.projekt.pruefen}. The window lists the findings of the whole "
                  "project by level: errors, warnings, notes. Find the findings for K61 and K60.",
                  "Wähle {menu.projekt} > {menu.projekt.pruefen}. Das Fenster listet die Befunde des ganzen "
                  "Projekts nach Stufe: Fehler, Warnungen, Hinweise. Finde die Befunde zu K61 und K60."),
          ziel=lambda: t._rect_menue("menu.projekt"),
          fertig=lambda: _n3_befunde(t) is not None,
          knoepfe=_ueberspringen())
    w.add(titel=_x("Jump to a finding", "Zu einem Befund springen"),
          text=_x("Double-click the finding about contact K61. The sheet opens at the part and the finding "
                  "shows in the status bar.",
                  "Doppelklicke den Befund zum Kontakt K61. Das Blatt öffnet sich an dem Teil, und der Befund "
                  "steht in der Statusleiste."),
          ziel=lambda: t._rect_mm(*spalte[1].rahmen(), pad=6),
          fertig=lambda: "K61" in str(a.status.get()),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Fix the name", "Den Namen berichtigen"),
          text=_x("Double-click the contact and change its name to K60 so it belongs to the coil. Leave the "
                  "check window open.",
                  "Doppelklicke den Kontakt und ändere seinen Namen in K60, damit er zur Spule gehört. Lass "
                  "das Prüffenster offen."),
          dialog_text=_x("Change the device tag to K60, then press OK.",
                         "Ändere das Gerätekennzeichen in K60 und bestätige mit OK."),
          ziel=lambda: t._rect_mm(*spalte[1].rahmen(), pad=4),
          fertig=lambda: _n3_ind(spalte[1], t) == "K60",
          knoepfe=_ueberspringen())
    w.add(titel=_x("Check again", "Erneut prüfen"),
          text=_x("In the check window press Check again. The findings about K61 and K60 are gone.",
                  "Drücke im Prüffenster Erneut prüfen. Die Befunde zu K61 und K60 sind weg."),
          ziel=lambda: t._rect_mm(*spalte[1].rahmen(), pad=6),
          fertig=lambda: _n3_befunde(t) is not None and not _n3_befund_da(t, "K61")
          and not _n3_befund_da(t, "K60"),
          hinweis=lambda: (_x("Open the check window with the project menu first.",
                              "Öffne zuerst das Prüffenster über das Projektmenü.")
                           if _n3_befunde(t) is None else ""),
          knoepfe=_ueberspringen())

    # ---- rule: protective device (Q60 breaker above S61 main switch above motor M60)
    schutz = [G(SCHUTZ, "Circuit breaker 3-pole", "Q60"),
              G(KONT, "Main switch 3-pole", "S61"),
              G(MOTOR, "Motor 3 phase", "M60")]
    anordnen(a, schutz, [130.0], 170.0)
    w.info(("Rule: protective device", "Regel: Schutzgerät"),
           ("Every motor needs a protective device in its feeder. Place a main switch and a motor: the wires "
            "between them draw themselves.",
            "Jeder Motor braucht ein Schutzgerät in seinem Abgang. Setze einen Hauptschalter und einen Motor: "
            "Die Leitungen dazwischen zeichnen sich selbst."))
    w.geraete(schutz[1:], (130.0,), 170.0)
    w.add(titel=_x("Find the missing protection", "Den fehlenden Schutz finden"),
          text=_x("In the check window press Check again. A new warning says there is no protective device in "
                  "the feeder of M60.",
                  "Drücke im Prüffenster Erneut prüfen. Eine neue Warnung sagt, dass im Abgang von M60 kein "
                  "Schutzgerät ist."),
          ziel=lambda: t._rect_mm(*schutz[2].rahmen(), pad=6),
          fertig=lambda: _n3_befund_da(t, "M60"),
          knoepfe=_ueberspringen())
    w.info(("Add the protection", "Den Schutz ergänzen"),
           ("Place the circuit breaker above the main switch: the wires follow.",
            "Setze den Leitungsschutzschalter über den Hauptschalter: Die Leitungen folgen."))
    w.geraete(schutz[:1], (130.0,), 170.0)
    w.add(titel=_x("The warning is gone", "Die Warnung ist weg"),
          text=_x("Press Check again: M60 is no longer reported. The check follows the feeder through switches "
                  "and terminals until it meets a protective device.",
                  "Drücke Erneut prüfen: M60 wird nicht mehr gemeldet. Die Prüfung folgt dem Abgang durch "
                  "Schalter und Klemmen, bis sie ein Schutzgerät findet."),
          ziel=lambda: t._rect_mm(*schutz[0].rahmen(), pad=6),
          fertig=lambda: _n3_befunde(t) is not None and not _n3_befund_da(t, "M60"),
          knoepfe=_ueberspringen())

    # ---- rule: short circuit between supplies (two arrows on the wire between S60 and K61)
    s_unten = spalte[0].unten()
    k_oben = spalte[1].oben()
    w.pfeile(("Rule: two supplies on one wire", "Regel: zwei Versorgungen auf einer Leitung"),
             ("Mark the supplies the way real drawings do: with cross reference arrows named like the "
              "potential. Choose {menu.elektro} > {menu.elektro.querverweis} and place an arrow L1 at the "
              "bottom end of the push button S60 and an arrow N at the top end of the contact, both pointing "
              "left. Both touch the same wire. Tick Handover / external on each.",
              "Kennzeichne die Versorgungen wie echte Zeichnungen: mit Querverweispfeilen, die wie das "
              "Potential heißen. Wähle {menu.elektro} > {menu.elektro.querverweis} und setze einen Pfeil L1 "
              "an das untere Ende des Tasters S60 und einen Pfeil N an das obere Ende des Kontakts, beide "
              "nach links zeigend. Beide berühren dieselbe Leitung. Hake bei beiden Übergabe / extern an."),
             [("L1", spalte[0].x + s_unten[1][0], spalte[0].y + s_unten[0], 180),
              ("N", spalte[1].x + k_oben[1][0], spalte[1].y + k_oben[0], 180)],
             ("Type the name, tick Handover / external, then press OK.",
              "Namen eintippen, Übergabe / extern anhaken, OK."))
    w.add(titel=_x("Find the short circuit", "Den Kurzschluss finden"),
          text=_x("Press Check again. An error says one net joins different potentials: L1, N. Supplies are "
                  "recognised by their arrow text: L1, L2, L3, N, PE, +24V, 0V and similar.",
                  "Drücke Erneut prüfen. Ein Fehler sagt, dass ein Netz verschiedene Potentiale verbindet: "
                  "L1, N. Versorgungen erkennt die Prüfung am Pfeiltext: L1, L2, L3, N, PE, +24V, 0V und "
                  "ähnlich."),
          ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6),
          fertig=lambda: _n3_befund_da(t, "L1, N"),
          hinweis=lambda: (_x("Not found. Both arrows must touch the wire between S60 and the contact: one at "
                              "its bottom end, one at its top end.",
                              "Nicht gefunden. Beide Pfeile müssen die Leitung zwischen S60 und dem Kontakt "
                              "berühren: einer am unteren, einer am oberen Ende.")
                           if _n3_regel_da(t, POT.REGEL_KURZSCHLUSS) is False
                           and _n3_befunde(t) is not None else ""),
          knoepfe=_ueberspringen())

    # ---- rule: output to output (two outputs of one PLC module joined by a wire)
    modul = G("10 PLC", "PLC DO 8", "A60", spalte=2, x=200.0, y=120.0)
    w.info(("Rule: output to output", "Regel: Ausgang an Ausgang"),
           ("Two outputs must never drive the same wire. Place an eight-channel output module.",
            "Zwei Ausgänge dürfen nie dieselbe Leitung treiben. Setze ein Ausgangsmodul mit acht Kanälen."))
    w.geraete([modul], (200.0,), 120.0)
    w.add(titel=_x("Join two outputs", "Zwei Ausgänge verbinden"),
          text=_x("Choose the Wire tool and join the pins Q0.0 and Q0.1 at the top of the module with one "
                  "short wire. Then press Check again: an error lists the two outputs.",
                  "Wähle das Leitungswerkzeug und verbinde die Anschlüsse Q0.0 und Q0.1 oben am Modul mit "
                  "einer kurzen Leitung. Drücke dann Erneut prüfen: Ein Fehler nennt die beiden Ausgänge."),
          ziel=lambda: t._rect_mm(modul.x - 2, modul.y - 2, modul.x + 7, modul.y + 2, pad=12),
          fertig=lambda: _n3_befund_da(t, "A60:Q0.0"),
          hinweis=lambda: (_x("Not found. The wire must join the pins Q0.0 and Q0.1 of A60.",
                              "Nicht gefunden. Die Leitung muss die Anschlüsse Q0.0 und Q0.1 von A60 "
                              "verbinden.")
                           if _n3_regel_da(t, POT.REGEL_AUSGANG) is False
                           and _n3_befunde(t) is not None and a.aktives_werkzeug.get() == "leitung" else ""),
          knoepfe=_ueberspringen())

    # ---- switching rules off and on
    def aktive():
        return tuple(getattr(a, "_netz_regeln", POT.ALLE_REGELN))

    w.add(titel=_x("Switch a rule off", "Eine Regel ausschalten"),
          text=_x("Under the list the check window has a tick box for each net rule. Untick Output to output: "
                  "the finding disappears. Switch a rule off when a finding does not apply to your plant.",
                  "Unter der Liste hat das Prüffenster für jede Netzregel ein Kästchen. Entferne den Haken bei "
                  "Ausgang an Ausgang: Der Befund verschwindet. Schalte eine Regel aus, wenn ein Befund für "
                  "deine Anlage nicht gilt."),
          fertig=lambda: _n3_befunde(t) is not None and POT.REGEL_AUSGANG not in aktive(),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Switch it on again", "Wieder einschalten"),
          text=_x("Tick Output to output again: the finding is back. The rule Voltage compares a part's rated "
                  "voltage in the {menu.projekt.bauteile} with the supply arrow it sits on.",
                  "Setze den Haken bei Ausgang an Ausgang wieder: Der Befund ist zurück. Die Regel Spannung "
                  "vergleicht die Nennspannung eines Teils im {menu.projekt.bauteile} mit dem Versorgungspfeil, "
                  "an dem es hängt."),
          fertig=lambda: _n3_befunde(t) is not None and POT.REGEL_AUSGANG in aktive(),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Clean up the test faults", "Die Testfehler aufräumen"),
          text=_x("Delete the N arrow and the short wire between Q0.0 and Q0.1 (select, press Delete) so the "
                  "sheet is clean again.",
                  "Lösche den Pfeil N und die kurze Leitung zwischen Q0.0 und Q0.1 (wählen, Entf drücken), "
                  "damit das Blatt wieder sauber ist."),
          fertig=lambda: not _n3_regel_da(t, POT.REGEL_KURZSCHLUSS) and not _n3_regel_da(t, POT.REGEL_AUSGANG),
          knoepfe=_ueberspringen())
    w.ende(("Catch it before the panel builder does", "Vor dem Schaltschrankbauer finden"),
           ("Run the check before you print or hand a project over; it is much cheaper to find a mistake on "
            "screen than in the cabinet.",
            "Starte die Prüfung, bevor du ein Projekt ausdruckst oder übergibst; einen Fehler findet man am "
            "Bildschirm viel billiger als im Schaltschrank."))


# ================================================================== 33
FLUID = "16 Fluid power"


@lektion(34, ("a pneumatic circuit", "Ein Druckluft-Stromkreis"), ("a pneumatic circuit", "Ein Druckluft-Stromkreis"))
def l33(w):
    from relaycad_skin import drahtnummern
    from relaycad_skin.lektionen import netz_ok
    t = w.t
    a = t.app
    w.intro(("Lesson 34: a pneumatic circuit", "Lektion 34: ein Druckluft-Stromkreis"),
            ("The folder Fluid power holds hydraulic and pneumatic symbols after ISO 1219. You place a "
             "compressed-air supply, a 5/2 valve and a cylinder, join them with lines, enter their sizes and see "
             "how the project check and the parts list treat air parts. About ten minutes.",
             "Der Ordner Fluidtechnik enthält hydraulische und pneumatische Symbole nach ISO 1219. Du setzt "
             "eine Druckluftquelle, ein 5/2-Wegeventil und einen Zylinder, verbindest sie mit Leitungen, "
             "trägst ihre Größen ein und siehst, wie Projektprüfung und Stückliste Druckluftteile "
             "behandeln. Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Pneumatics", "Pneumatik")
    w.blockleiste()
    reihe = [G(FLUID, "Pneumatic supply", "Q34"),
             G(FLUID, "Valve 5_2 solenoid spring", "Y34", spalte=1, neben=True),
             G(FLUID, "Double-acting cylinder", "M34", spalte=2, neben=True)]
    w.geraete(reihe, (40.0, 100.0, 160.0), 120.0, draehte=False)
    w.werkzeug(("Pick the Wire tool", "Das Leitungswerkzeug wählen"),
               ("Air lines are drawn like wires. Pick the Wire tool in the Electrical toolbar.",
                "Druckluftleitungen zeichnest du wie Leitungen. Wähle das Leitungswerkzeug in der "
                "Elektro-Werkzeugleiste."), "leitung")
    w.add(titel=_x("Connect the supply", "Die Quelle verbinden"),
          text=_x("Draw a line from the supply pin P to the valve pin P (the middle pin at the bottom of the "
                  "valve). Pins join pin to pin like electrical ones.",
                  "Zeichne eine Leitung vom Anschluss P der Quelle zum Anschluss P des Ventils (der mittlere "
                  "Anschluss unten am Ventil). Anschlüsse verbinden sich wie elektrische."),
          ziel=lambda: t._rect_mm(reihe[0].x - 8, reihe[0].y - 10, reihe[1].x + 12, reihe[1].y + 12, pad=6),
          fertig=lambda: netz_ok(t._liste(), [("Q34:P", "Y34:P")]),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Connect the cylinder", "Den Zylinder verbinden"),
          text=_x("Draw two lines: valve pin A to cylinder pin A, and valve pin B to cylinder pin B. Which "
                  "port feeds which side of the piston decides the direction of travel.",
                  "Zeichne zwei Leitungen: Ventilanschluss A zu Zylinderanschluss A und Ventilanschluss B zu "
                  "Zylinderanschluss B. Welcher Anschluss welche Kolbenseite speist, bestimmt die "
                  "Bewegungsrichtung."),
          ziel=lambda: t._rect_mm(reihe[1].x - 2, reihe[2].y - 10, reihe[2].x + 8, reihe[2].y + 12, pad=6),
          fertig=lambda: netz_ok(t._liste(), [("Y34:A", "M34:A"), ("Y34:B", "M34:B")]),
          knoepfe=_ueberspringen())

    def luftnetze():
        try:
            return sum(1 for n in drahtnummern.netze(t._liste()) if n.get("fluid"))
        except Exception:
            return 0

    w.info(("Air lines are a net type of their own", "Druckluftleitungen sind eine eigene Netzart"),
           lambda: _x("A line with only air or oil symbols on it is a fluid net and gets no wire number. "
                      "RelayCAD recognises %d fluid net(s) on this sheet." % luftnetze(),
                      "Eine Leitung, an der nur Luft- oder Ölsymbole hängen, ist ein Fluidnetz und bekommt "
                      "keine Drahtnummer. RelayCAD erkennt auf diesem Blatt %d Fluidnetz(e)." % luftnetze()),
           ziel=lambda: t._rect_mm(reihe[0].x - 8, reihe[0].y - 10, reihe[2].x + 8, reihe[2].y + 12, pad=6))
    w.felder(reihe[2], ("TYP",), ("Enter the size", "Die Größe eintragen"),
             ("Double-click the cylinder and enter its bore and stroke as the type, for example 32 x 100.",
              "Doppelklicke den Zylinder und trage Bohrung und Hub als Typ ein, zum Beispiel 32 x 100."))
    w.felder(reihe[0], ("PER",), ("Enter the pressure", "Den Druck eintragen"),
             ("Double-click the supply and enter the pressure as the rating, for example 6 bar.",
              "Doppelklicke die Quelle und trage den Druck als Leistung ein, zum Beispiel 6 bar."))
    w.add(titel=_x("Air parts and the project check", "Druckluftteile und Projektprüfung"),
          text=_x("Choose {menu.projekt} > {menu.projekt.pruefen}. The check leaves fluid parts out of its "
                  "electrical rules: none of Q34, Y34 and M34 is reported, although the valve has no coil on "
                  "the sheet.",
                  "Wähle {menu.projekt} > {menu.projekt.pruefen}. Die Prüfung lässt Fluidteile bei ihren "
                  "elektrischen Regeln aus: Weder Q34 noch Y34 noch M34 wird gemeldet, obwohl das Ventil keine "
                  "Spule auf dem Blatt hat."),
          ziel=lambda: t._rect_menue("menu.projekt"),
          fertig=lambda: _n3_befunde(t) is not None and not any(
              _n3_befund_da(t, k) for k in ("Q34", "Y34", "M34")),
          knoepfe=_ueberspringen())
    w.bericht(["stueckliste"], ("The parts list", "Die Stückliste"))
    w.ende(("Air and electricity in one project", "Luft und Strom in einem Projekt"),
           ("Air parts are devices like any other: they carry a name, a type and a rating and appear in the "
            "parts list. The project check treats them as fluid parts and leaves them out of its electrical "
            "rules.",
            "Druckluftteile sind Geräte wie alle anderen: Sie tragen Namen, Typ und Leistung und erscheinen in "
            "der Stückliste. Die Projektprüfung behandelt sie als Fluidteile und lässt sie bei ihren "
            "elektrischen Regeln aus."))


# ================================================================== 34
_N3_PINS = ("L", "N", "+", "-")
_N3_BIB = {}


def _n3_in_bibliothek(name):
    """True when a symbol of this block name ships with the program (cached: the folder is large)."""
    if name not in _N3_BIB:
        import os
        from relaycad.model.blocks import symbol_ordner, vorschlag_dateiname
        ziel = vorschlag_dateiname(name)
        _N3_BIB[name] = any(ziel in dateien for _p, _d, dateien in os.walk(symbol_ordner()))
    return _N3_BIB[name]


def _n3_eigene(t):
    """The placed devices made with the wizard: blocks with the pins L, N, + and - that are not library symbols."""
    from relaycad.electrical.logic import verbindungspunkte
    out = []
    for e in t._liste():
        if isinstance(e, BlockReferenz):
            try:
                if (set(_N3_PINS) <= {str(v.wert) for v in verbindungspunkte([e])}
                        and not _n3_in_bibliothek(e.block_name)):
                    out.append(e)
            except Exception:
                pass
    return out


def _n3_blockdatei(t, name):
    """The block file of a saved symbol in one of the user's block folders, or None."""
    import os
    from relaycad.model.blocks import symbol_ordner, vorschlag_dateiname
    ziel = vorschlag_dateiname(name)
    try:
        for _bez, ordner in t.app._block_wurzeln():
            if os.path.normpath(ordner) == os.path.normpath(symbol_ordner()):
                continue
            for pfad, _d, dateien in os.walk(ordner):
                if ziel in dateien:
                    return os.path.join(pfad, ziel)
    except Exception:
        pass
    return None


def _n3_stifte(t):
    """The named connection points lying loose on the sheet (before the wizard's body is made a block)."""
    from relaycad.model.core import Verbindungspunkt
    return {str(e.wert) for e in t._liste() if isinstance(e, Verbindungspunkt)}


@lektion(35, ("your own symbol with the wizard", "Ein eigenes Symbol mit dem Assistenten"),
         ("your own symbol with the wizard", "Ein eigenes Symbol mit dem Assistenten"))
def l34(w):
    import re
    from relaycad.common.i18n import tr
    from relaycad.model.core import Rechteck
    from relaycad_skin import drahtnummern
    t = w.t
    a = t.app
    w.intro(("Lesson 35: your own symbol with the wizard", "Lektion 35: ein eigenes Symbol mit dem Assistenten"),
            ("A part you need is not in the library. The symbol wizard builds it from a list of pin names: it "
             "draws the body, puts the pins on the grid and adds the device mask. You make a small power supply, "
             "save it as a block file and use it. About ten minutes.",
             "Ein Teil, das du brauchst, fehlt in der Bibliothek. Der Symbol-Assistent baut es aus einer Liste "
             "von Anschlussnamen: Er zeichnet den Körper, setzt die Anschlüsse aufs Raster und fügt die "
             "Geräte-Maske hinzu. Du machst ein kleines Netzteil, speicherst es als Blockdatei und benutzt es. "
             "Etwa zehn Minuten."))
    w.projekt()
    w.blatt("Own symbol", "Eigenes Symbol")
    w.blockleiste()
    w.add(titel=_x("Start the wizard", "Den Assistenten starten"),
          text=_x("Choose {menu.bloecke} > {menu.bloecke.symass}. With nothing selected the wizard draws a new "
                  "rectangle device from your pin lists.",
                  "Wähle {menu.bloecke} > {menu.bloecke.symass}. Ist nichts gewählt, zeichnet der Assistent "
                  "ein neues Rechteck-Gerät aus deinen Anschlusslisten."),
          ziel=lambda: t._rect_menue("menu.bloecke"),
          fertig=lambda: _n3_fenster(t, tr("dlg.symass.titel")) is not None or bool(_n3_stifte(t)),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Name the pins", "Die Anschlüsse nennen"),
          text=_x("Enter L, N in the field Top and +, - in the field Bottom, separated by commas. Leave Left and "
                  "Right empty. Give the designation letter -G, keep the role Main, give the label 24 V and "
                  "choose Draw a new rectangle device. Press OK.",
                  "Trage im Feld Oben L, N und im Feld Unten +, - ein, durch Kommas getrennt. Links und "
                  "Rechts bleiben leer. Als Kennbuchstabe gibst du -G ein, die Rolle bleibt Haupt, die "
                  "Beschriftung ist 24 V, und wähle Neues Rechteck-Gerät zeichnen. Bestätige mit OK."),
          dialog_text=_x("Top: L, N. Bottom: +, -. Designation letter: -G. Label: 24 V. Press OK.",
                         "Oben: L, N. Unten: +, -. Kennbuchstabe: -G. Beschriftung: 24 V. Mit OK bestätigen."),
          fertig=lambda: set(_N3_PINS) <= _n3_stifte(t) or bool(_n3_eigene(t)),
          hinweis=lambda: (_x("The wizard has not put the four pins on the sheet yet. Check the pin lists.",
                              "Der Assistent hat die vier Anschlüsse noch nicht auf das Blatt gesetzt. "
                              "Prüfe die Anschlusslisten.")
                           if _n3_fenster(t, tr("dlg.symass.titel")) is None
                           and not (set(_N3_PINS) <= _n3_stifte(t)) else ""),
          knoepfe=_ueberspringen())

    def mitte():
        for e in t._liste():
            if isinstance(e, Rechteck):
                return t._rect_mm((e.x1 + e.x2) / 2 - 3, (e.y1 + e.y2) / 2 - 3, (e.x1 + e.x2) / 2 + 3,
                                  (e.y1 + e.y2) / 2 + 3, pad=8)
        return None

    w.add(titel=_x("Click the base point", "Den Basispunkt klicken"),
          text=_x("The wizard drew the body with its four pins and the mask. Now it asks for the base point, "
                  "the spot by which the symbol is held when you place it: click the middle of the box.",
                  "Der Assistent hat den Körper mit den vier Anschlüssen und der Maske gezeichnet. Nun fragt "
                  "er nach dem Basispunkt, dem Punkt, an dem das Symbol beim Setzen hängt: Klicke auf die "
                  "Mitte des Kastens."),
          ziel=mitte,
          fertig=lambda: getattr(a, "_block_erzeuge_auswahl", None) is None
          and (set(_N3_PINS) <= _n3_stifte(t) or bool(_n3_eigene(t))),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Save it as a block", "Als Block speichern"),
          text=_x("A window asks for the name and the folder. Name the symbol Power supply 24 V, keep Save as "
                  "file in the folder ticked and press OK. Small device windows may follow: accept them with OK. "
                  "The box becomes one device.",
                  "Ein Fenster fragt nach Name und Ordner. Nenne das Symbol Netzteil 24 V, lass Als Datei im "
                  "Ordner speichern angehakt und bestätige mit OK. Kleine Gerätefenster können folgen: "
                  "Bestätige sie mit OK. Aus dem Kasten wird ein Gerät."),
          dialog_text=_x("Name: Power supply 24 V. Save as file in the folder: ticked. Press OK.",
                         "Name: Netzteil 24 V. Als Datei im Ordner speichern: angehakt. Mit OK bestätigen."),
          fertig=lambda: bool(_n3_eigene(t)),
          knoepfe=_ueberspringen())

    def eigenes_symbol():
        liste = _n3_eigene(t)
        return liste[0] if liste else None

    def namensteile():
        e = eigenes_symbol()
        return [x for x in re.findall(r"\w{3,}", e.block_name.lower())] if e is not None else []

    w.add(titel=_x("It is a file like every other", "Es ist eine Datei wie jede andere"),
          text=_x("The symbol is saved as a block file. In the symbol bar type the first word of its name in the "
                  "search field: it is found next to the library symbols, and you can place it in any project.",
                  "Das Symbol ist als Blockdatei gespeichert. Tippe in der Symbolleiste das erste Wort seines "
                  "Namens ins Suchfeld: Es steht neben den Bibliothekssymbolen und lässt sich in jedem "
                  "Projekt setzen."),
          ziel=t._rect_blockleiste,
          fertig=lambda: (eigenes_symbol() is not None
                          and _n3_blockdatei(t, eigenes_symbol().block_name) is not None
                          and any(wd in _n3_suche(t) for wd in namensteile())),
          hinweis=lambda: (_x("No block file found for this symbol: it lives only in this drawing. Save it "
                              "again with Save as file in the folder ticked.",
                              "Keine Blockdatei für dieses Symbol gefunden: Es lebt nur in dieser Zeichnung. "
                              "Speichere es erneut mit angehaktem Als Datei im Ordner speichern.")
                           if eigenes_symbol() is not None
                           and _n3_blockdatei(t, eigenes_symbol().block_name) is None else ""),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Place a second copy", "Eine zweite Kopie setzen"),
          text=_x("Double-click your symbol in the list of the symbol bar and click below the first copy. "
                  "Fill in the device name in the window that appears.",
                  "Doppelklicke dein Symbol in der Liste der Symbolleiste und klicke unter die erste Kopie. "
                  "Trage im Fenster, das erscheint, den Gerätenamen ein."),
          ziel=t._rect_blockleiste,
          fertig=lambda: (eigenes_symbol() is not None
                          and sum(1 for e in t._liste()
                                  if isinstance(e, BlockReferenz) and e.block_name == eigenes_symbol().block_name) >= 2),
          knoepfe=_ueberspringen())

    def verbunden():
        try:
            for n in drahtnummern.netze(t._liste()):
                enden = {p.rsplit(":", 1)[-1] for p in n["pins"]}
                if ("+" in enden and "L" in enden) or ("-" in enden and "N" in enden):
                    return True
        except Exception:
            pass
        return False

    w.add(titel=_x("Wire the copies", "Die Kopien verbinden"),
          text=_x("The pins sit on the grid, so wires snap to them like to any library symbol. Connect the "
                  "output + of one copy to the input L of the other with the Wire tool.",
                  "Die Anschlüsse liegen auf dem Raster, Leitungen rasten also wie bei jedem "
                  "Bibliothekssymbol ein. Verbinde den Ausgang + der einen Kopie mit dem Eingang L der anderen "
                  "mit dem Leitungswerkzeug."),
          fertig=verbunden,
          knoepfe=_ueberspringen())
    w.info(("Around your own drawing", "Um eine eigene Zeichnung herum"),
           ("The wizard also works around a drawing: draw an outline with lines and arcs, select it and start "
            "the wizard. The window then offers Around the selected drawing, and only the pins and the mask "
            "are added around your outline.",
            "Der Assistent arbeitet auch um eine Zeichnung herum: Zeichne eine Form mit Linien und Bögen, "
            "wähle sie und starte den Assistenten. Das Fenster bietet dann Um die gewählte Zeichnung herum "
            "an, und nur die Anschlüsse und die Maske kommen um deine Form hinzu."))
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
