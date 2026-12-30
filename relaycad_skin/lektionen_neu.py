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
    return b is not None and any(all(x in f.text for x in teile) for f in b
                                 # the lessons wait for the rule they teach, not for the loose pins of a half-wired sheet
                                 if not str(getattr(f, "schluessel", "")).startswith(("pr.netz.offen", "pr.netz.lose")))


def _offen_wort():
    """The words of the unconnected-pins finding in the language in use."""
    from relaycad.common.i18n import tr
    return tr("pr.netz.offen", ind="X", pins="Y").split(":")[1].strip()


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
@lektion(31, ("the new symbols", "Die neuen Symbole"), ("new symbols", "Neue Symbole"))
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
    w.add(titel=_x("Open the details", "Die Details aufklappen"),
          text=_x("Under the preview click Details. It opens the size of the symbol and the names of its "
                  "attributes. It stays open until you click it again.",
                  "Klicke unter der Vorschau auf Details. Darunter erscheinen die Größe des Symbols und die "
                  "Namen seiner Attribute. Es bleibt offen, bis du noch einmal klickst."),
          ziel=t._rect_blockleiste,
          fertig=lambda: bool(getattr(getattr(a, "_blockleiste", None), "_details_offen", False)),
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
         ("macros", "Makros"))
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
@lektion(33, ("the rule check", "Die Regelprüfung"), ("rule check", "Regelprüfung"))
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

    w.add(titel=_x("Find a loose pin", "Einen offenen Anschluss finden"),
          text=_x("The check also lists pins that no wire joins to anything: the top of the button and the bottom "
                  "of the coil still are open here. Double-click one of those warnings to jump to the device.",
                  "Die Prüfung listet auch Anschlüsse, die keine Leitung mit etwas verbindet: Hier sind noch der "
                  "Anschluss oben am Taster und unten an der Spule offen. Doppelklicke eine dieser Warnungen, um "
                  "zum Gerät zu springen."),
          ziel=lambda: t._rect_mm(*spalte[0].rahmen(), pad=6),
          fertig=lambda: _offen_wort() in str(a.status.get()),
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
    def ignoriert():
        return (getattr(a.projekt, "daten", None) or {}).get("pr_ignoriert") or []

    w.add(titel=_x("Ignore a finding", "Einen Befund ignorieren"),
          text=_x("Sometimes a finding is right but wanted. Select one line in the check window and press "
                  "Ignore / restore: it leaves the list and the count, and the project file remembers it, also "
                  "after closing RelayCAD.",
                  "Manchmal stimmt ein Befund, ist aber so gewollt. Wähle eine Zeile im Prüffenster und drücke "
                  "Ignorieren / wieder anzeigen: Sie verschwindet aus Liste und Zählung, und die Projektdatei "
                  "merkt es sich, auch nach dem Schließen von RelayCAD."),
          fertig=lambda: bool(ignoriert()),
          knoepfe=_ueberspringen())
    w.add(titel=_x("Bring it back", "Zurückholen"),
          text=_x("Tick Show ignored under the list. The finding appears again, marked Ignored. Select it and "
                  "press Ignore / restore once more.",
                  "Setze unter der Liste den Haken bei Ignorierte zeigen. Der Befund erscheint wieder, als "
                  "Ignoriert gekennzeichnet. Wähle ihn und drücke noch einmal Ignorieren / wieder anzeigen."),
          fertig=lambda: not ignoriert(),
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


@lektion(34, ("a pneumatic circuit", "Ein Druckluft-Stromkreis"), ("pneumatics", "Pneumatik"))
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
         ("symbol wizard", "Symbol-Assistent"))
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
         ("I/O list to PLC", "E/A-Liste zu SPS"))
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
    z = {}

    def exportiert():
        p = getattr(t.app, "_sps_ziel", None)
        try:
            return bool(p) and os.path.getmtime(p) >= z.get("t0", 1e18)
        except OSError:
            return False

    _schritt(w, ("Send the tags to the programmer", "Die Variablen an den Programmierer geben"),
             lambda: _x("The way back: choose {menu.projekt} > {menu.projekt.sps_export} and the tool your "
                        "programmer uses, TIA Portal, Studio 5000, TwinCAT or CODESYS, and save the file. It "
                        "holds one tag per channel with symbol, address and comment, ready to import there.",
                        "Der Rückweg: Wähle {menu.projekt} > {menu.projekt.sps_export} und das Werkzeug deines "
                        "Programmierers, TIA Portal, Studio 5000, TwinCAT oder CODESYS, und speichere die Datei. "
                        "Sie enthält je Kanal eine Variable mit Symbol, Adresse und Kommentar, fertig zum "
                        "Importieren."),
             None, exportiert, vorher=lambda: z.update(t0=_hz_zeit.time() - 1.0))
    w.ende(("One list, one truth", "Eine Liste, eine Wahrheit"),
           ("The I/O list stays the master: import it again instead of editing channel texts by hand.",
            "Die E/A-Liste bleibt das Original: Importiere sie erneut, statt Kanaltexte von Hand zu ändern."))


# ------------------------------------------------------------------ 37: single-line to multi-line
EINPOLIG = "12 Single-pole"


@lektion(37, ("from single-line to multi-line", "Vom einpoligen zum mehrpoligen Plan"),
         ("single to multi-line", "Ein- zu mehrpolig"))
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
         ("plan, then draw", "Planen, dann zeichnen"))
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
         ("configurations", "Konfigurationen"))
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
         ("ratings, revisions", "Kenndaten, Revisionen"))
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
         ("cable sizing, heat", "Querschnitt, Wärme"))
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
    _schritt(w, ("End stops and plates", "Endwinkel und Platten"),
             ("Open {menu.projekt} > {menu.projekt.kvorl} again and tick {dlg.kvorl.zubehoer}. The parts list "
              "now counts two end stops per strip, the end plates, and a partition wherever mains terminals "
              "meet 24 V terminals. You do not draw them.",
              "Öffne noch einmal {menu.projekt} > {menu.projekt.kvorl} und setze den Haken "
              "{dlg.kvorl.zubehoer}. Die Stückliste zählt jetzt je Leiste zwei Endwinkel, die "
              "Abschlussplatten und eine Trennplatte, wo Netzklemmen auf 24-V-Klemmen treffen. Gezeichnet "
              "werden sie nicht."),
             None, lambda: bool(getattr(t.app.projekt, "daten", {}).get("klemmenzubehoer")),
             dialog=("Tick {dlg.kvorl.zubehoer}.", "Setze den Haken {dlg.kvorl.zubehoer}."))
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
         ("automatic panel", "Automatischer Schrank"))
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
    _schritt(w, ("Short circuit and safety", "Kurzschluss und Sicherheit"),
             ("Open {menu.projekt} > {menu.projekt.kurz} and press {dlg.rechnen.berechnen}. It shows the fault "
              "current at the cable end and whether the breaker trips. {menu.projekt.sich} does the same for a "
              "safety function. Both are design aids: check the result against the standard. The documentation "
              "window also offers {rep.pruefprotokoll}.",
              "Öffne {menu.projekt} > {menu.projekt.kurz} und drücke {dlg.rechnen.berechnen}. Es zeigt den "
              "Kurzschlussstrom am Kabelende und ob der Schalter auslöst. {menu.projekt.sich} macht dasselbe "
              "für eine Sicherheitsfunktion. Beides sind Bemessungshilfen: Prüfe das Ergebnis gegen die Norm. "
              "Das Dokumentationsfenster bietet außerdem {rep.pruefprotokoll}."),
             None, lambda: bool(getattr(t.app, "_nachweis_gerechnet", "")),
             vorher=lambda: setattr(t.app, "_nachweis_gerechnet", ""),
             dialog=("Press {dlg.rechnen.berechnen}, read the answer, then close.",
                     "Drücke {dlg.rechnen.berechnen}, lies die Antwort und schließe."))
    _schritt(w, ("The panel report", "Der Schaltschrankbericht"),
             ("Choose {menu.projekt} > {menu.projekt.pber}. It shows how full each wiring duct gets, colours the "
              "parts by their power loss, and saves the holes for rails and ducts as a drill list or an NC program.",
              "Wähle {menu.projekt} > {menu.projekt.pber}. Er zeigt, wie voll jeder Verdrahtungskanal wird, färbt "
              "die Teile nach ihrer Verlustleistung und speichert die Bohrungen für Schienen und Kanäle als "
              "Bohrliste oder NC-Programm."),
             None, lambda: bool(getattr(t.app, "_plattenbericht_offen", False)),
             vorher=lambda: setattr(t.app, "_plattenbericht_offen", False),
             dialog=("Look at both tabs, then close the window.", "Sieh dir beide Reiter an und schließe das Fenster."))
    _schritt(w, ("The example projects", "Die Beispielprojekte"),
             ("Finished projects come with the program, from a lamp circuit to reversing contactors. Choose "
              "{menu.projekt} > {menu.projekt.beispiele} and pick one; a copy opens from your Documents folder. "
              "Each passes the project check.",
              "Dem Programm liegen fertige Projekte bei, von der Lampenschaltung bis zur Wendeschützschaltung. "
              "Wähle {menu.projekt} > {menu.projekt.beispiele} und eines davon; eine Kopie aus deinem "
              "Dokumente-Ordner wird geöffnet. Jedes besteht die Projektprüfung."),
             None, lambda: bool(getattr(t.app, "_beispiel_geoeffnet", False)),
             vorher=lambda: setattr(t.app, "_beispiel_geoeffnet", False))
    w.ende(("From diagram to cabinet", "Vom Plan zum Schrank"),
           ("Lengths are estimates (path along the plate plus loops): add your own margin for the final cut. "
            "Run the layout again after you add devices: footprints you already moved stay where they are.",
            "Die Längen sind Schätzungen (Weg über die Platte plus Schlaufen): Rechne für den Zuschnitt deine "
            "eigene Zugabe dazu. Starte den Aufbauplan nach neuen Geräten erneut: Fußabdrücke, die du schon "
            "verschoben hast, bleiben, wo sie sind."))


# ================================================================== 44
@lektion(44, ("one project in two languages", "Ein Projekt in zwei Sprachen"),
         ("two languages", "Zwei Sprachen"))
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
         ("catalogues, teamwork", "Kataloge, Teamarbeit"))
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
         ("scripting", "Skripte"))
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
    def bericht_pfad():
        return os.path.join(os.path.dirname(_hz_pfad(t, "batch_job.py")), "check.txt")

    def befehl():
        if getattr(sys, "frozen", False):
            programm = '& "%s"' % sys.executable
        else:
            programm = 'python "%s"' % os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                    "main.py")
        return '%s --cli check "%s" --report "%s"' % (programm, getattr(a.projekt, "projektdatei", "project.relayprj"), bericht_pfad())

    def kopieren():
        t.app.root.clipboard_clear()
        t.app.root.clipboard_append(befehl())

    _hz_schritt(w, ("Check without opening a window", "Prüfen ohne Fenster"),
                lambda: _x("For a nightly job or a build server no window is needed. Paste this into PowerShell "
                           "and press Enter:\n%s\nThe rule check of the saved project is written to check.txt. "
                           "With export and --format (pdf, svg, csv, xlsx, labels, tia, studio, twincat, "
                           "codesys) the same command writes files instead." % befehl(),
                           "Für einen nächtlichen Auftrag oder einen Build-Server braucht es kein Fenster. Füge "
                           "dies in PowerShell ein und drücke Enter:\n%s\nDie Regelprüfung des gespeicherten "
                           "Projekts wird in check.txt geschrieben. Mit export und --format (pdf, svg, csv, "
                           "xlsx, labels, tia, studio, twincat, codesys) schreibt derselbe Befehl stattdessen "
                           "Dateien." % befehl()),
                lambda: _hz_neu(bericht_pfad(), z.get("t3", 1e18)),
                vorher=lambda: z.update(t3=_hz_zeit.time() - 1.0),
                knoepfe=[(_x("Copy the command", "Befehl kopieren"), kopieren), _ueberspringen()[0]])
    w.ende(("Batch jobs", "Stapelaufträge"),
           ("Anything you do the same way on every sheet is a candidate for a script.",
            "Alles, was du auf jedem Blatt gleich machst, ist ein Kandidat für ein Skript."))


# ================================================================== 47
@lektion(47, ("tidy a drawing quickly", "Eine Zeichnung schnell aufräumen"),
         ("tidy a drawing", "Zeichnung aufräumen"))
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
         ("labels and numbers", "Texte und Nummern"))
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
                gesperrt, ziel=lambda: t._rect_mm(40, 100, 90, 175, pad=6), vorher=sperr_vorher)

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
                entsperrt, ziel=lambda: t._rect_mm(40, 100, 90, 175, pad=6))
    w.ende(("Labels stay where you put them", "Beschriftungen bleiben, wo du sie hinsetzt"),
           ("Move what is in the way, reset what you overdid, and lock the numbers a customer has already "
            "approved.",
            "Verschiebe, was im Weg ist, setze zurück, was du übertrieben hast, und sperre die Nummern, die ein "
            "Kunde schon freigegeben hat."))


# ================================================================== 49
@lektion(49, ("edit like a draftsperson", "Bearbeiten wie ein Zeichner"),
         ("precise editing", "Genaues Bearbeiten"))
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
