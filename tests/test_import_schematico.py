"""tools/import_schematico.py: Schematico TypeScript symbol table -> RelayCAD blocks (synthetic file)."""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import import_schematico as S  # noqa: E402

ok = 0


def check(c, m):
    global ok
    assert c, "FEHLER: " + m
    ok += 1


TS = r'''// comment with { braces } and 'quotes'
import type { SymbolDefinition } from './types';
export const TEST_SYMBOLS: SymbolDefinition[] = [
  {
    id: 'contact_no',
    name: 'Schließer (Hilfskontakt)',
    category: 'relays',
    standard: 'DIN EN 60617',
    defaultBmkPrefix: '-K',
    width: 24,
    height: 48,
    pins: [
      { id: '13', name: '13', x: 12, y: 0, direction: 'top' },
      { id: '14', name: '14', x: 12, y: 48, direction: 'bottom' }
    ],
    svgContent: `
      <line x1="12" y1="0" x2="12" y2="14" stroke="currentColor" stroke-width="2" stroke-dasharray="4 2"/>
      <rect x="4" y="14" width="16" height="8" fill="none" stroke="currentColor" stroke-width="2"/>
      <circle cx="12" cy="30" r="2" fill="currentColor"/>
      <path d="M 4 40 A 8 8 0 0 1 20 40" fill="none" stroke="currentColor" stroke-width="2"/>
      <text x="14" y="10" font-size="8" text-anchor="start" fill="currentColor">K</text>
      <line x1="12" y1="34" x2="12" y2="48" stroke="currentColor" stroke-width="2"/>
    `,
    description: 'x'
  },
  {
    id: 'inst_socket',
    name: 'Steckdose',
    category: 'installation',
    standard: 'DIN EN 60617-11',
    defaultBmkPrefix: '-X',
    insertionPoint: { x: 16, y: 0 },
    pins: [],
    svgContent: `<line x1="16" y1="0" x2="16" y2="12" stroke="currentColor"/>`,
    description: 'x'
  },
  {
    id: 'corner_x',
    name: 'Ecke',
    category: 'connections',
    standard: 'x',
    defaultBmkPrefix: '',
    pins: [ { id: '1', name: '1', x: 0, y: 0, direction: 'top' } ],
    svgContent: `<line x1="0" y1="0" x2="8" y2="8" stroke="currentColor"/>`
  },
  {
    id: 'computed',
    name: 'x', category: 'supply', standard: 'x', defaultBmkPrefix: '-R',
    pins: [ { id: '1', name: '1', x: 0, y: 0, direction: 'top' } ],
    svgContent: `<line x1="0" y1="0" x2="${n}" y2="8"/>`
  }
];
'''

with tempfile.TemporaryDirectory() as tmp:
    f = os.path.join(tmp, "Test.ts")
    open(f, "w", encoding="utf-8").write(TS)
    out = os.path.join(tmp, "out")
    check(S.main([f, "--out", out, "--commit", "abc1234"]) == 0, "Lauf ohne Fehler")
    cred = json.load(open(os.path.join(out, "credits.json"), encoding="utf-8"))
    ids = [c["source_id"] for c in cred]
    check(ids == ["contact_no", "inst_socket"], "connections-Kategorie und berechnetes SVG werden uebersprungen: %s" % ids)
    c0 = cred[0]
    check(c0["licence"] == "MIT" and c0["commit"] == "abc1234" and "Schematico contributors" in c0["author"],
          "Credits: MIT, Commit, Urheber")
    f0 = os.path.join(out, "relays", "Contact no.relayblock")
    check(os.path.exists(f0), "Dateiname aus der Id (englisch)")
    blk = json.load(open(f0, encoding="utf-8"))["block"]
    check(blk["name"] == "Schließer (Hilfskontakt)", "Blockname bleibt deutsch")
    el = blk["elemente"]
    pins = {e["inhalt"]: e for e in el if e["typ"] == "vpunkt"}
    # 48 units = 15 mm; pins at y=0 and y=48 -> +7.5 and -7.5 around the centre
    check(pins["13"]["y"] == 7.5 and pins["14"]["y"] == -7.5, "Massstab 2,5 mm je 8 Einheiten, y gespiegelt, Mitte bei 0")
    check(all(abs(v / 2.5 - round(v / 2.5)) < 1e-6 for p in pins.values() for v in (p["x"], p["y"])),
          "Anschluesse liegen auf dem 2,5-mm-Raster (Ursprung an einem Pin)")
    check(pins["13"]["richtungen"] == [90] and pins["14"]["richtungen"] == [270], "Richtung top=90, bottom=270")
    typ = [e["typ"] for e in el]
    for t in ("linie", "rechteck", "schraffur", "bogen", "text", "maske"):
        check(t in typ, "Element " + t)
    check(any(e["typ"] == "linie" and e["linientyp"].startswith("Strich") for e in el), "stroke-dasharray -> gestrichelt")
    mask = [e for e in el if e["typ"] == "maske"][0]
    check(mask["werte"]["IND"] == "-K" and mask["rolle"] == "hilfs", "Maske: Praefix als IND, Kontakt = Hilfsgeraet")
    bog = [e for e in el if e["typ"] == "bogen"][0]
    check(abs(bog["r"] - 2.5) < 1e-6, "Halbkreis-Bogen r = 8 * 0,3125")
    # an installation symbol without pins gets one at its insertion point
    inst = json.load(open(os.path.join(out, "installation", "Installation socket.relayblock"), encoding="utf-8"))["block"]["elemente"]
    p = [e for e in inst if e["typ"] == "vpunkt"]
    check(len(p) == 1 and p[0]["richtungen"] == [90], "Installationssymbol: ein Anschluss am Einfuegepunkt")
    check(any("pin added" in n for n in cred[1]["notes"]), "Hinweis in den Credits, dass der Pin ergaenzt wurde")

# the arc maths: a quarter circle, clockwise on screen, ends where the SVG says
import math  # noqa: E402
g = S._arc_center((0, 0), (10, 10), 10, 10, 0, 0, 1)
check(g is not None and abs(g[2] - 10) < 1e-6, "Bogenmitte: Radius")
print("test_import_schematico: %d Pruefungen bestanden" % ok)
