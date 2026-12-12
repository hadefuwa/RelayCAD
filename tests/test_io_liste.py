# -*- coding: utf-8 -*-
"""Tests of relaycad/electrical/io_liste.py (reading, updating placed modules, planning modules)."""
import io, os, sys, types, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as i18n
i18n.SPRACHE["aktuell"] = "en"
import relaycad.ui.app as A
from relaycad.model.blocks import block_laden
from relaycad.electrical import io_liste as IO
from relaycad.reports import daten_sps as SPS

h = types.SimpleNamespace(); h._dict_zu_element = lambda d: A.CadApp._dict_zu_element(h, d)
n = [0, 0]
def ok(name, bed):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name)

def lade(name):
    return block_laden(os.path.join(ROOT, "symbols", "10 PLC", name + ".relayblock"), h._dict_zu_element)

# addresses
z = IO.adresse_zerlegen
ok("I0.3", z("I0.3") == ("DI", 0, 3)); ok("%Q1.7", z("%Q1.7") == ("DO", 1, 7))
ok("German E", z("E 2.1") == ("DI", 2, 1)); ok("IW64", z("IW64") == ("AI", 64, None)); ok("QW10", z("QW10") == ("AO", 10, None))
ok("AI0", z("AI0") == ("AI", 0, None)); ok("I0.15", z("I0.15") == ("DI", 0, 15))
ok("bad", z("X1") is None and z("") is None and z("I5") is None)
ok("normal", IO.adresse_normal("%i 0.3") == "I0.3")

csv = "Address;Symbol;Comment;Station\n%I0.0;S_START;Start button;PLC1\nI0.1;S_STOP;Stop button;PLC1\nQ0.0;K_MOTOR;Motor contactor;PLC1\nIW64;T_TANK;Tank temperature;PLC1\nfoo;x;y;z\nI0.1;S_STOP2;Stop 2;PLC1\n"
rows = IO.lesen(csv)
ok("rows read", [r["adresse"] for r in rows] == ["I0.0", "I0.1", "Q0.0", "IW64"])
ok("last duplicate wins", [r["symbol"] for r in rows][1] == "S_STOP2")
ok("art", [r["art"] for r in rows] == ["DI", "DI", "DO", "AI"])
ok("no header", IO.lesen("I0.0,A,B\nQ0.0,C,D\n")[1]["kommentar"] == "D")
ok("german header", IO.lesen("Adresse;Symbol;Kommentar\nE0.0;S1;Taster\n")[0]["kommentar"] == "Taster")
ok("empty", IO.lesen("") == [] and IO.lesen("\n\n") == [])

def xlsx(rows):
    sst = []
    def si(t):
        if t not in sst: sst.append(t)
        return sst.index(t)
    sheet = "".join('<row r="%d">%s</row>' % (i + 1, "".join('<c r="%s%d" t="s"><v>%d</v></c>' % ("ABCDEF"[j], i + 1, si(c)) for j, c in enumerate(r) if c))
                    for i, r in enumerate(rows))
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as zf:
        zf.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>%s</sheetData></worksheet>' % sheet)
        zf.writestr("xl/sharedStrings.xml", '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">%s</sst>' % "".join("<si><t>%s</t></si>" % t for t in sst))
    return b.getvalue()
xr = IO.lesen(xlsx([["Address", "Symbol", "Comment"], ["I0.0", "S1", "Start"], ["Q0.0", "K1", ""]]), "list.xlsx")
ok("xlsx read", [r["symbol"] for r in xr] == ["S1", "K1"] and xr[0]["kommentar"] == "Start")
try:
    IO.lesen(b"PKnot a zip", "x.xlsx"); ok("bad xlsx", False)
except IO.IoFehler:
    ok("bad xlsx raises", True)

# planning
many = IO.lesen("address;symbol\n" + "".join("I0.%d;S%d\n" % (i, i) for i in range(8)) + "".join("I1.%d;T%d\n" % (i, i) for i in range(3)) +
                "Q0.0;K0\nQ0.1;K1\nIW64;A0\nIW66;A1\nIW68;A2\nIW70;A3\nIW72;A4\nQW80;V0\n")
plan = IO.module_planen(many)
ok("module kinds", [(m["art"], m["block"]) for m in plan] ==
   [("DI", "PLC DI 16"), ("DO", "PLC DO 8"), ("AI", "PLC AI4"), ("AI", "PLC AI4"), ("AO", "PLC AO 4")])
ok("DI 16 channels", len(plan[0]["kanaele"]) == 16 and plan[0]["kanaele"][8] == "I1.0")
ok("spare continue", plan[0]["kanaele"][11:14] == ["I1.3", "I1.4", "I1.5"])
ok("spare byte wrap", IO._weiter("I0.7") == "I1.0")
ok("analog spare step", plan[3]["kanaele"][:2] == ["IW72", "IW74"])
ok("ind sequence", [m["ind"] for m in plan] == ["A1", "A2", "A3", "A4", "A5"])
nm = IO.module_planen(IO.lesen("address;symbol;module\nI0.0;a;X1\nI0.1;b;X1\nI0.2;c;X2\n"))
ok("named modules", [(m["ind"], len(m["zeilen"])) for m in nm] == [("X1", 2), ("X2", 1)] and nm[0]["block"] == "PLC DI 8")
ok("big named module splits", len(IO.module_planen(IO.lesen("address;module\n" + "".join("I0.%d;M\n" % i for i in range(8)) + "".join("I1.%d;M\n" % i for i in range(8)) + "I2.0;M\n"))) == 2)

# build references from the library and read them back with the PLC list code
refs, fehler = IO.referenzen_bauen(plan, lambda nm_: lade(nm_))
ok("references built", len(refs) == 5 and not fehler)
r0 = refs[0]
ok("sps attr", r0.attribute["SPS"] == "DI" and r0.attribute["IND"] == "A1")
ok("channel address set", r0.attribute["VP2"] == "I0.0" and r0.attribute["VP10"] == "I1.0")
ok("symbol set", r0.attribute["VP2_SYM"] == "S0" and r0.attribute["VP10_SYM"] == "T0")
ok("sps_art reads it", SPS.sps_art(r0) == "DI")
ok("modules side by side", all(refs[i + 1].x > refs[i].x for i in range(4)))
liste = SPS.sps_liste(None, [(0, refs)], lambda i: 1)
ok("plc list rows", sum(1 for r in liste if r["baugruppe"] == "A1" and r["symbol"]) == 11)
ok("missing block reported", IO.referenzen_bauen(plan[:1], lambda x: None)[1])

# update of placed modules
mod = IO.referenzen_bauen(IO.module_planen(IO.lesen("address;symbol\nI0.0;OLD\nI0.1;KEEP\n")), lade)[0]
res = IO.aktualisieren(mod, many)
ok("update changed", ("A1", "I0.0") in res["geaendert"] and mod[0].attribute["VP2_SYM"] == "S0")
ok("update comment untouched when empty", mod[0].attribute.get("VP2_KOM", "") == "")
res2 = IO.aktualisieren(mod, many)
ok("second import changes nothing", res2["geaendert"] == [] and res2["gleich"] >= 3)
ok("rows without module", {r["adresse"] for r in res["ohne_modul"]} >= {"Q0.0", "IW64"})
edited = IO.lesen("address;symbol;comment\nI0.0;S_START;Start\nI0.1;S_STOP2;\n")
res3 = IO.aktualisieren(mod, edited)
ok("only edited channels move", sorted(a for _m, a in res3["geaendert"]) == ["I0.0", "I0.1"])
ok("kind must match", IO.aktualisieren(mod, IO.lesen("address;symbol\nQ0.0;nope\n"))["geaendert"] == [])
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
