"""SPS-Symbole mit Aufbau-Varianten: Kanaele oben/unten, Versorgung wahlweise. Beim Umschalten behalten
die Anschluesse ihre Kennung, also Adressen, Symbolnamen und Kommentare."""
import json
import os

from variantenpruefung import check
import variantenpruefung as vp
import relaycad.common.i18n as i18n
from relaycad.model.blocks import block_laden, variantenanzeige
from relaycad.model.core import BlockReferenz, Verbindungspunkt
from relaycad.reports import daten_sps as SPS

# Datei: (Zahl der Varianten, Zahl der Kanaele)
BLOECKE = {"PLC DI 8": (18, 8), "PLC DI 16": (18, 16), "PLC DO 8": (18, 8), "PLC DO 16": (18, 16),
           "PLC AI4": (18, 4), "PLC AO 4": (18, 4), "PLC channel DI": (4, 1), "PLC channel DO": (4, 1),
           "PLC CPU": (6, 0)}

for datei, (anzahl, kanalzahl) in BLOECKE.items():
    pfad = os.path.join(vp.ROOT, "symbols", "10 PLC", datei + ".relayblock")
    d = block_laden(pfad, vp.holder._dict_zu_element)
    liste = d.variante_liste()
    namen = [n for n, _e in liste]
    check(len(namen) == anzahl and len(set(namen)) == anzahl, "%s: %d variants (got %d)" % (datei, anzahl, len(namen)))

    kennung, bilder = {}, set()
    for name, els in liste:
        pins = [e for e in els if isinstance(e, Verbindungspunkt)]
        check(len({p.tag for p in pins}) == len(pins), "%s / %s: unique tags" % (datei, name))
        for p in pins:
            check(kennung.setdefault(p.tag, p.wert) == p.wert, "%s / %s: tag %s means %s" % (datei, name, p.tag, p.wert))
            check(all(abs(v / 2.5 - round(v / 2.5)) < 1e-6 for v in (p.x, p.y)) or datei == "PLC CPU",
                  "%s / %s: pin on the grid" % (datei, name))
        enden = vp._linien_enden(els)
        check(all((round(p.x, 3), round(p.y, 3)) in enden for p in pins), "%s / %s: a line ends at every pin" % (datei, name))
        check(len({(p.x, p.y) for p in pins}) == len(pins), "%s / %s: pins apart" % (datei, name))
        bilder.add(json.dumps(sorted(json.dumps(e.to_dict(), sort_keys=True) for e in els)))
    check(len(bilder) == anzahl, datei + ": all variants look different")

    for sprache in ("de", "en", "es", "fr"):
        i18n.SPRACHE["aktuell"] = sprache
        for n in namen:
            check("var." + n in i18n.TEXTE[sprache], "%s: %s text for %s" % (datei, sprache, n))
        check(len({variantenanzeige(n) for n in namen}) == anzahl, "%s: %s shown names differ" % (datei, sprache))
    i18n.SPRACHE["aktuell"] = "en"

    ref = BlockReferenz(0, 0, d.name, d.elemente, varianten=d.varianten)
    if not kanalzahl:
        for i in range(1, anzahl):
            check(ref.setze_variante(i) and ref.geraet_maske() is not None, "%s: switch to %s" % (datei, namen[i]))
        continue
    erster = SPS.kanaele(ref)[0]
    ref.attribute[erster.tag] = "I9.7"
    ref.attribute[erster.tag + "_SYM"] = "Start"
    soll = [str(ref.attribute.get(p.tag, p.wert)) for p in SPS.kanaele(ref)]
    check(len(soll) == kanalzahl, "%s: %d channels" % (datei, kanalzahl))
    for i, n in enumerate(namen):
        if i:
            check(ref.setze_variante(i), "%s: switch to %s" % (datei, n))
        ist = [str(ref.attribute.get(p.tag, p.wert)) for p in SPS.kanaele(ref)]
        check(ist == soll, "%s / %s: addresses kept in order %s" % (datei, n, ist))
        check(ref.attribute[erster.tag + "_SYM"] == "Start", "%s / %s: symbol kept" % (datei, n))
        # supply pins show their own name, not the one of another variant
        for p in (e for e in ref.elemente if isinstance(e, Verbindungspunkt)):
            if p.tag != erster.tag:
                check(ref.attribute.get(p.tag, p.wert) == p.wert, "%s / %s: label of %s" % (datei, n, p.wert))

# a module placed before the block had variants picks them up (same pins as the first variant)
d = block_laden(os.path.join(vp.ROOT, "symbols", "10 PLC", "PLC DO 8.relayblock"), vp.holder._dict_zu_element)
alt = BlockReferenz(0, 0, d.name, d.elemente)
check(alt.varianten_abgleichen(d) and len(alt.varianten) == 18 and alt.variante == 0, "old instance gets the variants")

# supply on the channel side: offered for every supply option, top and bottom, all pins on one side
for datei in (d for d, (n, _k) in BLOECKE.items() if n == 18):
    d = block_laden(os.path.join(vp.ROOT, "symbols", "10 PLC", datei + ".relayblock"), vp.holder._dict_zu_element)
    liste = dict(d.variante_liste())
    for seite in ("oben", "unten"):
        for art in ("M", "L+ und M", "2× L+ und M", "L+"):
            els = liste["Kanäle %s, %s %s" % (seite, art, seite)]
            check(len({p.y for p in els if isinstance(p, Verbindungspunkt)}) == 1,
                  "%s: %s %s, all pins on one side" % (datei, seite, art))

# vendor modules (Siemens, Allen-Bradley): every variant keeps the same pins and channel addresses
dateien = []
for wurzel, _d, fs in os.walk(os.path.join(vp.ROOT, "symbols", "10 PLC")):
    if os.path.basename(wurzel) != "10 PLC":
        dateien += [os.path.join(wurzel, f) for f in fs if f.endswith(".relayblock")]
check(len(dateien) == 15, "15 vendor symbols (got %d)" % len(dateien))
for pfad in dateien:
    datei = os.path.basename(pfad)
    d = block_laden(pfad, vp.holder._dict_zu_element)
    soll = None
    for name, els in d.variante_liste():
        pins = [e for e in els if isinstance(e, Verbindungspunkt)]
        ist = {p.tag: p.wert for p in pins}
        soll = soll or ist
        check(ist == soll and len(ist) == len(pins), "%s / %s: same pins" % (datei, name))
        check(len({(p.x, p.y) for p in pins}) == len(pins), "%s / %s: pins apart" % (datei, name))
        enden = vp._linien_enden(els)
        check(all((round(p.x, 3), round(p.y, 3)) in enden for p in pins), "%s / %s: lines" % (datei, name))
        for sprache in ("de", "en", "es", "fr"):
            check("var." + name in i18n.TEXTE[sprache], "%s: %s text for %s" % (datei, sprache, name))
    ref = BlockReferenz(0, 0, d.name, d.elemente, varianten=d.varianten)
    kanaele = SPS.kanaele(ref)
    check(bool(SPS.sps_art(ref) or ref.attribut_definitionen()), datei + ": PLC module")
    if "supply" not in datei:
        check(all(p.tag + "_SYM" in {a.tag for a in ref.attribut_definitionen()} for p in kanaele), datei + ": channels")

print("test_spsvarianten: %d Pruefungen bestanden" % vp.ok)
