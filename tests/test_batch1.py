"""SVG export, PLC tag files, label data, ignored check findings and the command line."""
import io, json, os, shutil, sys, tempfile, zipfile
import xml.dom.minidom
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["RELAYCAD_UI"] = "tk"          # the command line must not start Kivy under the stand-in
import stub  # noqa: F401
from relaycad.model.core import BlockReferenz, ElektroMaske, Kreis, Leitung, Querverweis, Text, Verbindungspunkt
from relaycad.model.project import Projekt
from relaycad.reports import sps_export, etiketten_export
from relaycad.electrical.pruefung import pruefe, teilen
from relaycad.common import i18n
from relaycad import cli

ok = 0
def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


tmp = tempfile.mkdtemp(prefix="relaycad_b1_")

# ---- PLC addresses and names
A = sps_export.adresse
check(A("I0.1", "BOOL") == ("I", "X", 0, 1) and A("%q1.7", "BOOL") == ("Q", "X", 1, 7), "Bit-Adressen")
check(A("E0.0", "BOOL")[0] == "I" and A("A4.0", "BOOL")[0] == "Q", "deutsche E/A")
check(A("IW64", "INT") == ("I", "W", 64, None) and A("I64", "INT") == ("I", "W", 64, None), "Analogwort")
check(A("13", "BOOL") is None and A("I0", "BOOL") is None and A("IW2.1", "INT") is None, "Unlesbares")
zeilen = [{"symbol": "Start Taster", "adresse": "I0.0", "datentyp": "BOOL", "kommentar": "=1+1 <S1>",
           "station": "PLC1", "baugruppe": "A1"},
          {"symbol": "start_taster", "adresse": "I0.1", "datentyp": "BOOL", "kommentar": "", "baugruppe": "A1"},
          {"symbol": "", "adresse": "IW64", "datentyp": "INT", "kommentar": "Füllstand", "baugruppe": "A2"},
          {"symbol": "1Pumpe Ö", "adresse": "kaputt", "datentyp": "BOOL", "kommentar": "", "baugruppe": "A1"}]
vs = sps_export.variablen(zeilen)
namen = [v["name"] for v in vs]
check(namen == ["Start_Taster", "start_taster_2", "A2_IW64", "T_1Pumpe_Oe"], "gueltige, eindeutige Namen: %s" % namen)
check("[kaputt]" in vs[3]["kommentar"], "unlesbare Adresse bleibt im Kommentar")

# ---- the four files
pfade = {f: os.path.join(tmp, f + sps_export.ENDUNG[f]) for f in sps_export.FORMATE}
for f, p in pfade.items():
    check(sps_export.exportieren(f, p, zeilen) == (4, 1), f + ": vier Variablen, eine ohne Adresse")
with zipfile.ZipFile(pfade["tia"]) as z:
    inhalt = b"".join(z.read(n) for n in z.namelist()).decode("utf-8")
    check("PLC Tags" in inhalt and "%I0.0" in inhalt and "%IW64" in inhalt and "Logical Address" in inhalt, "TIA-Tabelle")
studio = open(pfade["studio"], encoding="cp1252").read()
check(studio.startswith('remark,"CSV-Import-Export"') and "TYPE,SCOPE,NAME,DESCRIPTION,DATATYPE" in studio
      and 'TAG,,Start_Taster' in studio and ",'=1+1" not in studio.split("\n")[0], "Studio-5000-CSV")
check("=1+1 <S1> (I0.0)" in studio, "Adresse in der Beschreibung")
for f in ("twincat", "codesys"):
    xml.dom.minidom.parse(pfade[f])
    check(True, f + ": gueltiges XML")
tc = open(pfade["twincat"], encoding="utf-8").read()
check("Start_Taster AT %IX0.0 : BOOL;" in tc and "A2_IW64 AT %IW64 : INT; // Füllstand" in tc, "TwinCAT-Deklaration")
cs = open(pfade["codesys"], encoding="utf-8").read()
check('name="Start_Taster" address="%IX0.0"' in cs and "&lt;S1&gt;" in cs and "<INT/>" in cs, "PLCopen-XML")


# ---- a small project: a coil, a contact without one, a PLC input module, two wired devices
def geraet(x, y, ind, pins, extra=None):
    kinder = [Kreis(0.0, 0.0, 2.0), ElektroMaske(0.0, 0.0, {})]
    kinder += [Verbindungspunkt(0.0, dy, None, 2.5, 0.0, "Arial", tag="VP%d" % (i + 1), wert=n)
               for i, (n, dy) in enumerate(pins)]
    b = BlockReferenz(x, y, ind or "X", kinder)
    b.attribute["IND"] = ind
    b.attribute.update(extra or {})
    return b


p = Projekt.erstellen("Probe", tmp)
p.blatt_hinzufuegen()
elemente = [geraet(40, 100, "K1", [("A1", 10), ("A2", -10)]), geraet(40, 50, "S1", [("13", 10), ("14", -10)]),
            Leitung(40, 90, 40, 60), Querverweis(80, 100, "L1", art="ankommend"),
            geraet(120, 80, "A1", [("I0.0", 10), ("I0.1", -10)], {"SPS": "DI", "VP1_SYM": "Start", "VP1_KOM": "Ein"}),
            Text(10, 10, "Probe <&>", 3.0)]
with open(p.blatt_pfad(0), "w", encoding="utf-8") as f:
    json.dump({"elemente": [e.to_dict() for e in elemente], "layers": [], "layouts": [], "blattansicht": True,
               "einheit": "mm"}, f, ensure_ascii=False)
p.speichern()
projekt = p.projektdatei

# ---- ignoring findings
blatt = [(0, "Blatt", elemente)]
befunde = pruefe(blatt)
qv = next(b for b in befunde if "L1" in b.text)
check(qv.schluessel.startswith("pr.qv_ohne_gegenstueck|"), "Befund hat einen sprachfreien Schluessel")
datei = lambda i: "Blatt_001.cadjson"
offen, still = teilen(befunde, [["Blatt_001.cadjson", qv.schluessel]], datei)
check(still == [qv] and len(offen) == len(befunde) - 1, "ignorierter Befund ist nicht mehr offen")
check(teilen(befunde, [["Blatt_002.cadjson", qv.schluessel], "kaputt", None], datei)[1] == [], "anderes Blatt / Unsinn")

# ---- labels
lab = etiketten_export.etiketten([(0, elemente)], lambda i: 1)
check({z["text"] for z in lab["geraete"]} >= {"K1", "S1", "A1"}, "Geraeteschilder")
check(len(lab["adern"]) == 2 and lab["adern"][0]["text"] == lab["adern"][1]["ziel"], "zwei Aderenden je Verbindung")
titel = {a: a for a in etiketten_export.ARTEN}
spalten = {"text": "Label", "ziel": "Target", "einbauort": "Location"}
dateien = etiketten_export.schreiben(os.path.join(tmp, "l.csv"), lab, titel, spalten)
check(sorted(os.path.basename(d) for d in dateien) == ["l_adern.csv", "l_geraete.csv"], "eine CSV je Art, leere fehlen")
check(etiketten_export.schreiben(os.path.join(tmp, "l.xlsx"), lab, titel, spalten) == [os.path.join(tmp, "l.xlsx")], "eine Excel-Mappe")
check(etiketten_export.schreiben(os.path.join(tmp, "n.xlsx"), {a: [] for a in titel}, titel, spalten) == [], "nichts, keine Datei")


# ---- command line
def lauf(*argv):
    alt, sys.stdout = sys.stdout, io.StringIO()
    try:
        code = cli.main(list(argv))
        return code, sys.stdout.getvalue()
    finally:
        sys.stdout = alt


vorher = open(projekt, encoding="utf-8").read()
code, text = lauf("check", projekt, "--report", os.path.join(tmp, "bericht.txt"))
check(code == 1 and "L1" in text and "L1" in open(os.path.join(tmp, "bericht.txt"), encoding="utf-8").read(), "check: Fehler -> 1, Bericht geschrieben: %s" % text)
aus = os.path.join(tmp, "aus")
for fmt in cli.FORMATE:
    code, text = lauf("export", projekt, "--format", fmt, "--out", aus)
    dateien = [z for z in text.splitlines() if os.path.isfile(z)]
    check(code == 0 and dateien and all(os.path.getsize(d) for d in dateien), "export %s: %s" % (fmt, text))
svg = xml.dom.minidom.parse(os.path.join(aus, "Probe_001.svg")).documentElement
check(svg.getAttribute("width").endswith("mm") and svg.getElementsByTagName("polyline")
      and any(t.firstChild.data == "Probe <&>" for t in svg.getElementsByTagName("text")), "SVG mit Linien und Text")
check("Start" in open(os.path.join(aus, "Probe_codesys.xml"), encoding="utf-8").read(), "SPS-Variable aus dem Projekt")
check(open(projekt, encoding="utf-8").read() == vorher, "die Befehlszeile aendert das Projekt nicht")
check(lauf("check", os.path.join(tmp, "fehlt.relayprj"))[0] == 2, "fehlendes Projekt -> 2")

# ---- all new texts exist in all four languages
for key in ("dlg.pr.ignorieren", "pr.stufe.ignoriert", "menu.projekt.sps_export", "menu.projekt.sps_tia",
            "menu.projekt.sps_studio", "menu.projekt.sps_twincat", "menu.projekt.sps_codesys",
            "menu.projekt.etiketten", "msg.sps.keine", "msg.sps.fertig", "msg.etik.fertig", "etik.adern",
            "etik.sp.einbauort", "txt.svg", "msg.svg.fertig"):
    check(all(key in i18n.TEXTE[s] for s in ("de", "en", "es", "fr")), "Text in allen vier Sprachen: " + key)

shutil.rmtree(tmp, ignore_errors=True)
print("OK     test_batch1 - OK (%d Pruefungen)" % ok)
