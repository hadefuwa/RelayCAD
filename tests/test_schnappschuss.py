"""C2 revision control: named snapshots, restore (with a safety snapshot) and compare sheet by sheet."""
import datetime
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
from relaycad.model import schnappschuss as S
from relaycad.model.project import Projekt

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


def blatt_schreiben(p, blatt, elemente):
    with open(p.blatt_pfad(blatt), "w", encoding="utf-8") as f:
        json.dump({"einheit": "mm", "elemente": elemente, "layers": {}}, f)


def geraet(ind, typ="3RT2015", x=0):
    return {"typ": "block", "name": "Coil", "x": x, "y": 0, "attribute": {"IND": ind, "TYP": typ}}


linie = {"typ": "linie", "x1": 0, "y1": 0, "x2": 10, "y2": 0}

with tempfile.TemporaryDirectory() as tmp:
    p = Projekt.erstellen("Anlage", tmp)
    b1 = p.blatt_hinzufuegen("Netz")
    b2 = p.blatt_hinzufuegen("Motor")
    blatt_schreiben(p, b1, [geraet("K1"), linie])
    blatt_schreiben(p, b2, [geraet("M1", "A"), linie])
    p.speichern()

    t0 = datetime.datetime(2026, 12, 12, 10, 0, 0)
    s1 = S.erstellen(p, "Stand A", "erster Stand", "Hannah", jetzt=t0)
    check(os.path.isdir(os.path.join(S.ordner_von(p.ordner), s1)), "Ordner angelegt")
    check(s1.startswith("20261212-100000-Stand_A"), "Id aus Datum und Namen: " + s1)
    s1b = S.erstellen(p, "Stand A", jetzt=t0)
    check(s1b != s1, "gleicher Name zur gleichen Sekunde: eigene Id")
    try:
        S.erstellen(p, "  ")
        check(False, "leerer Name")
    except S.SchnappschussFehler:
        check(True, "leerer Name wird abgelehnt")

    # change the project: edit sheet 1, remove sheet 2, add sheet 3
    blatt_schreiben(p, b1, [geraet("K1", "NEU-TYP"), geraet("K2", x=50), linie])
    p.blatt_entfernen(1, datei_loeschen=True)
    b3 = p.blatt_hinzufuegen("Pumpe")
    blatt_schreiben(p, b3, [geraet("P1")])
    p.speichern()
    s2 = S.erstellen(p, "Stand B", jetzt=t0 + datetime.timedelta(hours=1))

    liste = S.auflisten(p.ordner)
    check([d["name"] for d in liste][0] == "Stand B", "neuester zuerst")
    check(any(d["autor"] == "Hannah" and d["beschreibung"] == "erster Stand" for d in liste), "Autor und Beschreibung")

    # compare A with B
    u = {x["blatt"]: x for x in S.vergleichen(p, s1, s2)}
    check(u["Motor"]["art"] == "entfernt", "Blatt entfernt: %s" % list(u))
    check(u["Pumpe"]["art"] == "neu", "Blatt neu")
    n = u["Netz"]
    check(n["art"] == "geaendert", "Blatt geaendert")
    check(n["geaendert"] == ["Coil K1"], "K1 geaendert (Typ), nicht entfernt und neu: %s" % n)
    check(n["hinzu"] == ["Coil K2"] and n["weg"] == [], "K2 hinzugekommen: %s" % n)
    check("Netz" in S.bericht_text(list(u.values())) and "new sheet" in S.bericht_text(list(u.values())), "Berichtstext")
    check(S.vergleichen(p, s1, s1b) == [], "gleiche Staende: kein Unterschied")
    jetzt = {x["blatt"]: x for x in S.vergleichen(p, s2)}
    check(jetzt == {}, "Stand B gegen jetzt: nichts geaendert (%s)" % jetzt)

    # restore A: Motor is back, Pumpe gone, Netz as before; a safety snapshot of B exists
    sicher = S.wiederherstellen(p, s1, "Hannah")
    p2 = Projekt.laden(p.projektdatei)
    check([b.name for b in p2.blaetter] == ["Netz", "Motor"], "Blaetter wie in Stand A: %s" % [b.name for b in p2.blaetter])
    with open(p2.blatt_pfad(0), encoding="utf-8") as f:
        check([e.get("attribute", {}).get("IND") for e in json.load(f)["elemente"] if e["typ"] == "block"] == ["K1"], "Netz wie vorher")
    check(not os.path.exists(os.path.join(tmp, "Anlage", b3.datei)), "Blatt der neueren Staende entfernt")
    info = [d for d in S.auflisten(p.ordner) if d["id"] == sicher][0]
    check(info["automatisch"] is True and info["name"] == "vor Wiederherstellung", "Sicherungsstand angelegt")
    # and the restore can be undone through that safety snapshot
    S.wiederherstellen(p2, sicher)
    p3 = Projekt.laden(p.projektdatei)
    check([b.name for b in p3.blaetter] == ["Netz", "Pumpe"], "Wiederherstellung rueckgaengig: %s" % [b.name for b in p3.blaetter])

    # delete and bad ids
    S.loeschen(p.ordner, s1b)
    check(all(d["id"] != s1b for d in S.auflisten(p.ordner)), "geloescht")
    for schlecht in ("../x", "", ".hidden", "gibt-es-nicht"):
        try:
            S.loeschen(p.ordner, schlecht)
            check(False, "ungueltige Id " + schlecht)
        except S.SchnappschussFehler:
            check(True, "ungueltige Id abgelehnt: %r" % schlecht)

# element diff on its own: identical lists, a pure move, multiset counts
check(S.elemente_vergleichen([linie, linie], [linie]) == {"hinzu": [], "weg": ["linie"], "geaendert": []}, "doppelte Linie: eine weg")
check(S.elemente_vergleichen([linie], [dict(linie, x2=20)]) == {"hinzu": ["linie"], "weg": ["linie"], "geaendert": []}, "geaenderte Linie: weg und hinzu")
check(S.elemente_vergleichen([geraet("K1", x=0)], [geraet("K1", x=9)])["geaendert"] == ["Coil K1"], "verschobenes Geraet: geaendert")
# the dialog's text in every language
import relaycad.common.i18n as I
from relaycad.ui.schnappschuesse import vergleich_text
diff = [{"blatt": "Netz", "art": "geaendert", "hinzu": ["Coil K2"], "weg": [], "geaendert": ["Coil K1"]},
        {"blatt": "Pumpe", "art": "neu", "hinzu": [], "weg": [], "geaendert": []},
        {"blatt": "Motor", "art": "entfernt", "hinzu": [], "weg": [], "geaendert": []}]
for lang in ("de", "en", "es", "fr"):
    I.SPRACHE["aktuell"] = lang
    txt = vergleich_text(diff)
    check("{" not in txt and "msg.schnapp" not in txt and "Netz" in txt and "Coil K1" in txt, "Vergleichstext " + lang)
    check("msg.schnapp" not in vergleich_text([]) and I.tr("menu.projekt.schnapp") != "menu.projekt.schnapp", "leerer Vergleich und Menue " + lang)
I.SPRACHE["aktuell"] = "en"
print("OK     test_schnappschuss - OK (%d Pruefungen)" % ok)
