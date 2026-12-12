import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub  # noqa: F401
from relaycad.electrical import katalogdatei as KD
from relaycad.model.core import ElektroMaske, BlockReferenz

n = [0, 0]
def ok(name, bed, msg=""):
    n[0] += 1
    if not bed:
        n[1] += 1; print("FAIL", name, msg)

csv_text = ("Type;Manufacturer;Order number;Description;Voltage;Current;Footprint;Symbol\n"
            "C16;ACME;A-100;MCB C16;400 V;16 A;Panel MCB 3-pole;Circuit breaker 3-pole\n"
            "LC1D09;ACME;A-200;Contactor 9 A;24 V DC;9 A;Panel contactor 3-pole;\n"
            "C16;Other;X;dup;;;;\n;NoType;1;;;;;\n")
e = KD.lesen(csv_text)
ok("two parts, duplicates and empty rows dropped", [x["typ"] for x in e] == ["C16", "LC1D09"])
ok("columns mapped", e[0]["hersteller"] == "ACME" and e[0]["bestellnr"] == "A-100" and e[0]["strom"] == "16 A" and e[0]["fussabdruck"] == "Panel MCB 3-pole" and e[0]["symbol"] == "Circuit breaker 3-pole")
ok("first row of a repeated TYP wins", e[0]["hersteller"] == "ACME")
ok("german headers and comma", KD.lesen("Typ,Hersteller,Bestellnr\nM1,Fa,77\n")[0]["bestellnr"] == "77")
ok("tab and bom", KD.lesen("﻿typ\thersteller\nM1\tFa\n")[0]["hersteller"] == "Fa")
ok("bytes", KD.lesen(csv_text.encode("utf-8"))[1]["typ"] == "LC1D09")
js = json.dumps([{"type": "J1", "manufacturer": "Fa", "order": "9"}, {"typ": "J2"}])
ok("json list", [x["typ"] for x in KD.lesen(js)] == ["J1", "J2"] and KD.lesen(js)[0]["bestellnr"] == "9")
ok("json object with parts", KD.lesen(json.dumps({"parts": [{"typ": "J3"}]}))[0]["typ"] == "J3")
for bad in ("name;value\na;b\n", "{broken"):
    try: KD.lesen(bad); ok("bad file raises", False)
    except KD.KatalogFehler: ok("bad file raises", True)
ok("empty", KD.lesen("") == [] and KD.lesen("typ;x\n") == [])

alt = [{"typ": "C16", "hersteller": "Mine", "bestellnr": "", "beschreibung": ""}]
neu, add, kept = KD.importieren(alt, csv_text)
ok("merge keeps existing", neu[0]["hersteller"] == "Mine" and add == 1 and kept == 1 and len(neu) == 2)
ok("csv roundtrip", [x["typ"] for x in KD.lesen(KD.nach_csv(e))] == ["C16", "LC1D09"] and KD.lesen(KD.nach_csv(e))[0]["symbol"] == "Circuit breaker 3-pole")

kat = e + KD.lesen("typ;symbol\nZ9;Fuse 3-pole\nPlain;\n")
w = KD.waehlbar(kat, "Circuit breaker 3-pole", "Leitungsschutz 3pol")
ok("fits: exact symbol first, then general", [x["typ"] for x in w] == ["C16", "LC1D09", "Plain"], str([x["typ"] for x in w]))
ok("german name matches too", [x["typ"] for x in KD.waehlbar(kat, "x", "Fuse 3-pole")][:1] == ["Z9"])
ok("search words", [x["typ"] for x in KD.waehlbar(kat, "Circuit breaker 3-pole", "", "acme 9a")] == [] and [x["typ"] for x in KD.waehlbar(kat, "Circuit breaker 3-pole", "", "contactor")] == ["LC1D09"])
ok("no symbol name: only general parts", [x["typ"] for x in KD.waehlbar(kat)] == ["LC1D09", "Plain"])

m = ElektroMaske(0, 0, {"IND": "Q1", "MAN": "", "TYP": ""}, rolle="haupt")
ok("apply to mask", KD.anwenden(m, e[0]) and m.werte["TYP"] == "C16" and m.werte["MAN"] == "ACME")
m2 = ElektroMaske(0, 0, {"IND": "Q1", "MAN": "keep", "TYP": ""}, rolle="haupt")
KD.anwenden(m2, {"typ": "T1", "hersteller": ""})
ok("empty manufacturer keeps MAN", m2.werte["MAN"] == "keep" and m2.werte["TYP"] == "T1")
ok("apply to nothing", KD.anwenden(object(), e[0]) is False)
b = BlockReferenz(0, 0, "X", [ElektroMaske(0, 0, {"IND": "Q1", "MAN": "", "TYP": ""}, rolle="haupt")])
b.attribute.update({"IND": "Q1", "TYP": "TYP", "MAN": "MAN"})
ok("apply to block", KD.anwenden(b, e[0]) and b.attribute["TYP"] == "C16" and b.attribute["MAN"] == "ACME" and b.geraet_maske().werte["TYP"] == "C16")
print("%d checks, %d failed" % tuple(n)); sys.exit(1 if n[1] else 0)
