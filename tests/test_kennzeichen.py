import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub  # noqa: F401
import relaycad.common.i18n as I
import relaycad.model.core as core
from relaycad.model.project import Projekt
from relaycad.electrical import kennzeichen as KZ

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + str(m)
    ok += 1


# ---- compose and take apart
check(KZ.zusammen("A1", "CAB1", "-K1") == "=A1+CAB1-K1", "full form")
check(KZ.zusammen("=A1", "+CAB1", "K1") == "=A1+CAB1-K1", "typed signs and a tag without '-'")
check(KZ.zusammen("", "CAB1", "-K1") == "+CAB1-K1" and KZ.zusammen("A1", "", "-K1") == "=A1-K1", "one part only")
check(KZ.zusammen("", "", "K1") == "K1" and KZ.zusammen("", "", "-K1") == "-K1", "without parts the tag is unchanged")
for text, teile in (("=A1+CAB1-K1", ("A1", "CAB1", "-K1")), ("+UV-1-K1", ("", "UV-1", "-K1")),
                    ("=A1-K1", ("A1", "", "-K1")), ("+CAB1", ("", "CAB1", "")), ("=A1", ("A1", "", "")),
                    ("-K1", ("", "", "-K1")), ("K1", ("", "", "K1"))):
    check(KZ.zerlege(text) == teile, (text, KZ.zerlege(text)))
namen = [("B", "1", "-K1"), ("A", "2", "-K10"), ("A", "2", "-K2"), ("A", "1", "-K9")]
check(sorted(namen, key=lambda t: KZ.sortierschluessel(*t)) ==
      [("A", "1", "-K9"), ("A", "2", "-K2"), ("A", "2", "-K10"), ("B", "1", "-K1")], "natural order")
check(KZ.gleich(("A1", "C", "-K1"), ("=A1", "+C", "K1")), "same device")
check(not KZ.gleich(("", "CAB1", "-K1"), ("", "FIELD", "-K1")), "another location is another device")

# ---- devices: stored only when filled in, and a field can be cleared again
for art in (core.ElektroMaske, core.Klemme, core.Kabel):
    el = art(0, 0, {"IND": "-X1", "CAB": "-W1"})
    check(not set(KZ.SCHLUESSEL) & set(el.to_dict()["werte"]), art.__name__ + ": nothing extra when unused")
    el.setze_werte({KZ.ORT: "+FIELD", KZ.FUNKTION: ""})
    d = el.to_dict()
    check(d["werte"][KZ.ORT] == "FIELD" and KZ.FUNKTION not in d["werte"], art.__name__ + ": stored")
    d.pop("typ", None)
    check(art(**d).werte.get(KZ.ORT) == "FIELD", art.__name__ + ": survives save and load")
    el.setze_werte({KZ.ORT: ""})
    check(KZ.ORT not in el.werte, art.__name__ + ": cleared")

m = core.ElektroMaske(0, 0, {"IND": "-K1"})
check(KZ.teile(m, "A1", "CAB1") == ("A1", "CAB1", "-K1"), "sheet default")
m.setze_werte({KZ.ORT: "FIELD"})
check(KZ.teile(m, "A1", "CAB1") == ("A1", "FIELD", "-K1"), "device override")
ref = core.BlockReferenz(0, 0, "x", [], attribute={"IND": "-S1", KZ.FUNKTION: "B2"})
check(KZ.teile(ref, "A1", "CAB1") == ("B2", "CAB1", "-S1"), "block device")

# ---- sheets
with tempfile.TemporaryDirectory() as tmp:
    p = Projekt.erstellen("Anlage", tmp)
    b = p.blatt_hinzufuegen("Eins")
    with open(p.blatt_pfad(b), "w", encoding="utf-8") as f:
        f.write("{}")
    check("funktion" not in b.to_dict(), "sheet without function: file as before")
    b.funktion, b.einbauort = "A1", "CAB1"
    kopie = p.blatt_duplizieren(0)
    p.speichern()
    q = Projekt.laden(p.projektdatei)
    check([(x.funktion, x.einbauort) for x in q.blaetter] == [("A1", "CAB1")] * 2 and kopie.funktion == "A1",
          "function saved, loaded and copied with the sheet")

# ---- texts in all four languages
for sprache in ("de", "en", "es", "fr"):
    for key in ("dlg.blatt.funktion", "dlg.kz.funktion", "dlg.kz.ort", "dlg.kz.voll"):
        check(key in I.TEXTE[sprache], (sprache, key))

print(f"test_kennzeichen - OK ({ok} Pruefungen)")
