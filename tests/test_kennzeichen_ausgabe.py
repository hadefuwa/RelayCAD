"""Structure identifiers in the output: lists, drawings, netlist, navigator, check messages."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.model.core as core
from relaycad.electrical import kennzeichen as KZ, navigator as NV, drahtliste as DR, io_liste as IO, potentiale
from relaycad.electrical.pruefung import pruefe
from relaycad.fileio import neutral as NE
from relaycad.reports import seiten as SEI, etiketten_export as ET, daten_listen as DL
from relaycad.reports.anwenden import csv_sicher

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + str(m)
    ok += 1


def blatt():
    """-K1 (coil), -F1, strip X1, cable W1 and a connector X5, wired; -K1 A1 to X1:1."""
    k1 = core.ElektroMaske(60, 100, {"IND": "-K1", "TYP": "RT1"})
    f1 = core.ElektroMaske(90, 100, {"IND": "-F1", "TYP": "B16"})
    kl = core.Klemme(20, 60, {"IND": "-X1", "NUM": "1", "TYP": "UT"})
    pins = [core.Verbindungspunkt(0, 0, wert="A1")]
    ref = core.BlockReferenz(20, 90, "rel", pins, attribute={"IND": "-X5"})
    ref2 = core.BlockReferenz(120, 90, "rel", [core.Verbindungspunkt(0, 0, wert="13")], attribute={"IND": "-K2"})
    oben = kl.anschluss_oben()
    return [k1, f1, kl, ref, ref2, core.Kabel(10, 40, {"CAB": "-W1"}),
            core.Leitung(*oben, 20, 90), core.Leitung(20, 90, 120, 90)]


bl = [(0, blatt()), (1, blatt())]
b3 = [(0, "A", bl[0][1]), (1, "B", bl[1][1])]
orte, fkt = {0: "CAB1", 1: "FIELD"}, {0: "A1", 1: "A1"}
nr = lambda k: k + 1
t = SEI.tabellen_fuer_export(bl, nr, einbauorte=orte, funktionen=fkt)
z = lambda typ: t[typ][1]
C, F = "=A1+CAB1", "=A1+FIELD"

inds = [r["ind"] for r in z("geraete")]
for kz in ("-K1", "-F1", "-X1"):
    check(C + kz in inds and F + kz in inds, ("device list", kz, inds))
check({r["einbauort"] for r in z("geraete")} == {"CAB1", "FIELD"}, "location column")
check({r["leiste"] for r in z("klemmen")} == {C + "-X1", F + "-X1"}, "terminal diagram")
check({r["cab"] for r in z("kabel")} == {C + "-W1", F + "-W1"}, "cable plan")
verb = z("verbindungen")
check(any(r["von"].startswith(C + "-") and r["nach"].startswith(C + "-") for r in verb), ("connections", verb))
check(any(F + "-X1:1" in (r["von"], r["nach"]) for r in verb), "terminal targets")
check({r["stecker"] for r in z("stecker")} == {C + "-X5", F + "-X5"}, ("plugs", z("stecker")))
check(C + "-K1" in [r["etikett"] for r in z("etiketten")], "labels")
check(any(C + "-X1:1" == r["etikett"] for r in z("etiketten")), "terminal label")
kreise = {r["kreis"] for r in z("pruefprotokoll") if r["kreis"]}
check(kreise == {C + "-F1 B16", F + "-F1 B16"}, ("test certificate finds -F behind the prefix", kreise))
check(any(C + "-K1" in r["kennzeichen"] for r in z("stueckliste")), "parts list")
check(any(r["teil"].startswith(F + "-K1") for r in z("checkliste")), "checklist")

# drawings: the heading says the location once
netz = SEI.netz_aufbauen(bl, orte, fkt)
for typ, name in (("klemmenbild", "-X1"), ("kabelbild", "-W1"), ("steckerbild", "-X5")):
    texte = [e.inhalt for s in SEI.BI.seiten(typ, SEI.listen_zeilen(typ, bl, nr, netz, einbauorte=orte, funktionen=fkt),
                                             (10, 10, 280, 190)) for e in s if hasattr(e, "inhalt")]
    check(C + name in [x.strip() for x in texte] or any(x.startswith(C + name) for x in texte), (typ, texte))
    check(not any(x.startswith("CAB1 " + C) for x in texte), (typ, "location twice"))

# only the ambiguous tags are written out
nur = SEI.tabellen_fuer_export([(0, bl[0][1]), (1, [core.ElektroMaske(30, 30, {"IND": "-K1"})])], nr,
                               einbauorte=orte, funktionen=fkt)["geraete"][1]
check(sorted(r["ind"] for r in nur) == sorted([C + "-K1", F + "-K1", "-F1", "-X1"]), nur)

# one device's own location separates two rows of one sheet; same function and place stay one row
zwei = [core.ElektroMaske(30, 30, {"IND": "-S1"}), core.ElektroMaske(60, 30, {"IND": "-S1", KZ.ORT: "FIELD"})]
rows = SEI.listen_zeilen("geraete", [(0, zwei)], nr, einbauorte={0: "CAB1"})
check([(r["ind"], r["einbauort"]) for r in rows] == [("+CAB1-S1", "CAB1"), ("+FIELD-S1", "FIELD")], rows)
fz = SEI.listen_zeilen("geraete", [(0, [zwei[0]]), (1, [core.ElektroMaske(30, 30, {"IND": "-S1"})])], nr,
                       einbauorte={0: "C", 1: "C"}, funktionen={0: "A1", 1: "A2"})
check([r["ind"] for r in fz] == ["=A1+C-S1", "=A2+C-S1"], ("function alone separates", fz))

# label export, navigator, netlist
et = ET.etiketten(bl, nr, orte, fkt)
check({C + "-K1", F + "-K1"} <= {r["text"] for r in et["geraete"]}, "label export")
check(C + "-W1" in [r["text"] for r in et["kabel"]], "cable labels")
nav = [e["name"] for e in NV.eintraege(b3, orte, fkt)]
check({C + "-K1", F + "-X1:1", C + "-W1"} <= set(nav), nav)
check(len(NV.suchen(NV.eintraege(b3, orte, fkt), "FIELD-K1")) == 1, "navigator search")
daten = NE.lesen(NE.exportieren(b3, "p", {}, orte, fkt))
check({C + "-K2", F + "-K2", C + "-X5"} <= set(daten["devices"]), daten["devices"])
check(set(daten["terminals"]) == {C + "-X1", F + "-X1"}, daten["terminals"])
check(any(C + "-X5:A1" in n["pins"] for n in daten["nets"]), daten["nets"])
check(NE.gleich(NE.vergleichen(daten, NE.lesen(NE.exportieren(b3, "p", {}, orte, fkt)))), "compare with itself")

# PLC list
def sps(x):
    return core.BlockReferenz(x, 30, "di", [core.Verbindungspunkt(0, 0, tag="VP1", wert="I0.0")],
                              attribute={"SPS": "DI", "IND": "-A1"})


zwei_sps = [(0, [sps(30)]), (1, [sps(30)])]
rows = SEI.listen_zeilen("sps", zwei_sps, nr, SEI.netz_aufbauen(zwei_sps, orte), einbauorte=orte)
check({r["baugruppe"] for r in rows} == {"+CAB1-A1", "+FIELD-A1"}, rows)

# importing a list with full module names puts function and location back into their own fields
text = "address;symbol;comment;module\nI0.0;S1;x;'=A1+CAB1-A1\nI1.0;S2;y;-A2\n"
plan = IO.module_planen(IO.lesen(text))
attrs = [IO.referenz_attribute(m, []) for m in plan]
check(sorted((a["IND"], a.get(KZ.FUNKTION), a.get(KZ.ORT)) for a in attrs) ==
      [("-A1", "A1", "CAB1"), ("-A2", None, None)], attrs)

# wire list: ends keep the full name, footprints match it, the CSV is guarded
check(DR.geraet_von(C + "-K1:A1") == C + "-K1", "device of a wire end")
drahte = DR.drahtliste([{"von": C + "-K1:A1", "nach": "+X-S1:1", "kabel": ""}], {})
csv_text = DR.nach_csv(drahte)
check(";'=A1+CAB1-K1:A1;'+X-S1:1;" in csv_text, csv_text)
check(csv_sicher(C + "-K1") == "'" + C + "-K1", "guard unchanged")
namen = netz.namen
check(namen.passend("-K1", ("", "CAB1")) == [C + "-K1"] and len(namen.passend("-K1", ("", ""))) == 2, "footprints")
check(namen.passend("Q9", ("", "")) == ["Q9"], "unambiguous footprint")

# connectors behind a prefix
check(DL.ist_stecker("=A1+UV-1-X5") and DL.ist_stecker("+A1-X5") and not DL.ist_stecker("+X1-K1"), "connector")

# project check: full designations in the messages, ignore keys as before
haupt = lambda: core.ElektroMaske(30, 30, {"IND": "-K1"})
befunde = pruefe([(0, "A", [haupt(), haupt()])], einbauorte={0: "CAB1"}, netz_regeln=())
check("+CAB1-K1" in befunde[0].text and befunde[0].schluessel == "pr.haupt_doppelt|n=2|per=-K1",
      (befunde[0].text, befunde[0].schluessel))
kl = pruefe([(0, "A", [core.Klemme(20, 60, {"IND": "-X1", "NUM": "1"})])], einbauorte={0: "CAB1"}, netz_regeln=())
check("+CAB1-X1:1" in kl[0].text and "name=-X1:1|" in kl[0].schluessel, (kl[0].text, kl[0].schluessel))
offen = [core.BlockReferenz(30, 30, "x", [core.Verbindungspunkt(0, 0, wert="1")], attribute={"IND": "-S3"}),
         core.Leitung(60, 60, 80, 60)]
a = pruefe([(0, "A", offen)], netz_regeln=(potentiale.REGEL_OFFEN,))
b = pruefe([(0, "A", offen)], einbauorte={0: "CAB1"}, netz_regeln=(potentiale.REGEL_OFFEN,))
check("+CAB1-S3" in b[0].text and "+CAB1" not in a[0].text and a[0].schluessel == b[0].schluessel,
      (b[0].text, a[0].schluessel, b[0].schluessel))

# the whole report set carries the designations (BlattInfo.funktion)
infos = [SEI.BlattInfo("A", bl[0][1], einbauort="CAB1", funktion="A1"),
         SEI.BlattInfo("B", bl[1][1], einbauort="FIELD", funktion="A1")]
vorne, hinten = SEI._berichte_erzeugen(infos, "p", {}, {"geraete", "klemmen"}, None, "en")
texte = [getattr(e, "inhalt", "") for s in hinten for e in s.elemente]
check(C + "-K1" in texte and F + "-K1" in texte, "report sheets")

# the running program: device navigator of the open sheet, command line exports
from relaycad import cli
from relaycad.model.project import Projekt
with tempfile.TemporaryDirectory() as tmp:
    p = Projekt.erstellen("Anlage", tmp)
    for name in ("A", "B"):
        b = p.blatt_hinzufuegen(name)
        with open(p.blatt_pfad(b), "w", encoding="utf-8") as f:
            import json
            json.dump({"elemente": [dict(core.ElektroMaske(30, 30, {"IND": "-K1"}).to_dict(), typ="maske")]}, f)
    p.speichern()
    app = cli.laden(p.projektdatei)
    zeigen = lambda: [i for i, _t, _e in app.geraete_liste()]
    app.projekt.aktiv, app.elemente = 0, [core.ElektroMaske(30, 30, {"IND": "-K1"})]   # sheet A is open
    check(zeigen() == ["-K1"], ("no locations: short tag", zeigen()))
    app.projekt.blaetter[0].einbauort, app.projekt.blaetter[1].einbauort = "CAB1", "FIELD"
    check(zeigen() == ["+CAB1-K1"], ("sidebar", zeigen()))
    app.projekt.aktiv, app.elemente = -1, []                    # as the command line has it
    app.projekt.speichern()
    aus = os.path.join(tmp, "aus")
    os.makedirs(aus)
    text = ""
    for pfad in cli.exportieren(app, "csv", aus):
        with open(pfad, encoding="utf-8-sig") as f:
            text += f.read()
    check("'+CAB1-K1" in text and "'+FIELD-K1" in text, ("CSV export, guarded", text[:600]))

print(f"test_kennzeichen_ausgabe - OK ({ok} Pruefungen)")
