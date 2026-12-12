"""tools/import_elmt.py: QElectroTech element -> RelayCAD block (synthetic element, no real files)."""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import import_elmt as I  # noqa: E402

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


NO_CONTACT = '''<definition height="50" hotspot_x="25" hotspot_y="25" type="element" version="0.200.1" width="30">
 <uuid uuid="{11111111-2222-3333-4444-555555555555}"/>
 <names><name lang="en">Test contact</name><name lang="de">Testkontakt</name></names>
 <kindInformations><kindInformation name="state">NO</kindInformation></kindInformations>
 <informations>Author: Test Author
License: CC-BY 3.0</informations>
 <description>
  <line x1="0" y1="-20" x2="0" y2="-10" style="line-style:normal;line-weight:normal;filling:none;color:black"/>
  <line x1="0" y1="10" x2="0" y2="20" style="line-style:dashed;line-weight:normal;filling:none;color:black"/>
  <rect x="-5" y="-5" width="10" height="10" style="line-style:normal;line-weight:normal;filling:none;color:black"/>
  <ellipse x="-5" y="-5" width="10" height="10" style="line-style:normal;line-weight:normal;filling:none;color:black"/>
  <arc x="-10" y="-10" width="20" height="20" start="0" angle="90" style="line-style:normal;line-weight:normal;filling:none;color:black"/>
  <polygon x1="0" y1="0" x2="10" y2="0" x3="10" y3="10" closed="true" style="line-style:normal;line-weight:normal;filling:black;color:black"/>
  <dynamic_text x="1" y="1"><text></text><info_name>label</info_name></dynamic_text>
  <terminal name="13" orientation="n" x="0" y="-20"/>
  <terminal name="14" orientation="s" x="0" y="20"/>
 </description>
</definition>'''
GRAPHIC = NO_CONTACT.replace('<terminal name="13" orientation="n" x="0" y="-20"/>', "").replace(
    '<terminal name="14" orientation="s" x="0" y="20"/>', "")

with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "src", "contacts")
    os.makedirs(src)
    open(os.path.join(src, "a.elmt"), "w", encoding="utf-8").write(NO_CONTACT)
    open(os.path.join(src, "g.elmt"), "w", encoding="utf-8").write(GRAPHIC)
    open(os.path.join(src, "bad.elmt"), "w", encoding="utf-8").write("<definition><oops")
    out = os.path.join(tmp, "out")
    rc = I.main([os.path.join(tmp, "src"), "--out", out, "--commit", "abc123"])
    check(rc == 0, "Lauf ohne Fehler")

    cred = json.load(open(os.path.join(out, "credits.json"), encoding="utf-8"))
    check(len(cred) == 1, "nur das Bauteil mit Anschluessen wird umgewandelt (Grafik und kaputte Datei uebersprungen)")
    c = cred[0]
    check(c["commit"] == "abc123" and "CC BY 3.0" in c["licence"], "Credits: Commit und Lizenz")
    check(c["author"] == "Author: Test Author" and c["source_file"].endswith("a.elmt"), "Credits: Autor und Quelldatei")
    check(c["element_uuid"] == "{11111111-2222-3333-4444-555555555555}", "Credits: UUID")
    check(os.path.exists(os.path.join(out, "preview.html")), "Vorschau geschrieben")

    f = os.path.join(out, "contacts", "Test contact.relayblock")
    check(os.path.exists(f), "Englischer Name wird Dateiname")
    el = json.load(open(f, encoding="utf-8"))["block"]["elemente"]
    typ = [e["typ"] for e in el]
    for t in ("linie", "rechteck", "kreis", "bogen", "schraffur", "vpunkt", "maske"):
        check(t in typ, "Element " + t + " vorhanden")
    pins = {e["inhalt"]: e for e in el if e["typ"] == "vpunkt"}
    check(set(pins) == {"13", "14"}, "beide Anschluesse")
    # scale 0.25 mm per unit, y flipped: (0,-20) -> (0,+5); the block is centred on the pins
    check(pins["13"]["y"] == 5.0 and pins["14"]["y"] == -5.0 and pins["13"]["x"] == 0.0,
          "Massstab 0,25 und y gespiegelt, Mittelpunkt bei 0")
    check(pins["13"]["richtungen"] == [90] and pins["14"]["richtungen"] == [270], "Anschlussrichtung n=90, s=270")
    check(all((abs(e["x"] / 2.5 - round(e["x"] / 2.5)) < 1e-6 and abs(e["y"] / 2.5 - round(e["y"] / 2.5)) < 1e-6)
              for e in pins.values()), "Anschluesse auf dem 2,5-mm-Raster")
    linien = [e for e in el if e["typ"] == "linie"]
    check(any(e["linientyp"].startswith("Strich") for e in linien), "gestrichelte Linie bleibt gestrichelt")
    kreis = [e for e in el if e["typ"] == "kreis"][0]
    check(kreis["r"] == 1.25, "Kreis: Radius 5 * 0,25")
    mask = [e for e in el if e["typ"] == "maske"][0]
    check(mask["rolle"] == "hilfs", "Kontakt (state NO) bekommt die Rolle Hilfsgeraet")

    # --allow-no-pins keeps the graphic, without a mask
    out2 = os.path.join(tmp, "out2")
    I.main([os.path.join(tmp, "src"), "--out", out2, "--allow-no-pins"])
    check(len(json.load(open(os.path.join(out2, "credits.json"), encoding="utf-8"))) == 2, "--allow-no-pins nimmt die Grafik mit")

print("test_import_elmt: %d Pruefungen bestanden" % ok)
