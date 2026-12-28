# -*- coding: utf-8 -*-
"""
relaycad/electrical/potentiale.py - supply potentials and the net rules of the project check (NO Tkinter).

D1 of docs/FEATURE_PLAN.md, first two rules (they need only the net):
  1. A net that joins two different supply potentials (L1 and N, +24V and 0V ...).
  2. An output driving an output: two source pins on one net.

A supply point is a cross-reference arrow whose text names a potential (L1, N, PE, +24V, 0V ...); the
potential reaches the whole net the arrow sits on. Which pins are outputs is decided by pin name for now
(PLC outputs Q0.0, sensor OUT); function definitions (plan item C3) will replace the name list.
Nets are per sheet: wires joined at their ends and through junctions (relaycad_skin.drahtnummern.netze).
"""
from relaycad.electrical import kennzeichen as KZ
import re

REGEL_KURZSCHLUSS = "kurzschluss"
REGEL_AUSGANG = "ausgang"
REGEL_SCHUTZ = "schutz"
REGEL_SPANNUNG = "spannung"
REGEL_SPULE = "spule"           # coil and contact pairing (needs the whole project: see spulen_befunde)
REGEL_OFFEN = "offen"           # unconnected pins and wire ends that only seem to be connected
ALLE_REGELN = (REGEL_KURZSCHLUSS, REGEL_AUSGANG, REGEL_SCHUTZ, REGEL_SPANNUNG, REGEL_SPULE, REGEL_OFFEN)
# severity of a rule's finding ("fehler" unless listed): a missing protective device is a warning, because the
# protection may sit on another sheet or in the supply
STUFE = {REGEL_SCHUTZ: "warnung", REGEL_SPANNUNG: "warnung", REGEL_SPULE: "warnung",
         REGEL_OFFEN: "warnung", "lose": "warnung"}

# potential names: mains phases, neutral, protective earth, DC rails
_POTENTIAL = re.compile(r"^(L[123]|N|PE|PEN|[+-]?\d+(\.\d+)?V(DC|AC)?|0V|L\+|L-|[+-]\d+V\d*)$", re.IGNORECASE)
# outputs by pin name: PLC outputs (Q0.0, Q1.7), sensor and module outputs (OUT, OUT1 ...)
_AUSGANG = re.compile(r"^(Q\d+\.\d+|OUT\d*)$", re.IGNORECASE)


def potential(text):
    """The supply potential a cross-reference text names (upper case, spaces removed), or None."""
    t = str(text or "").strip().replace(" ", "")
    return t.upper() if t and _POTENTIAL.match(t) else None


def ist_ausgang(pin_name):
    return bool(_AUSGANG.match(str(pin_name or "").strip()))


def netz_befunde(elemente, regeln=ALLE_REGELN, katalog=None, blatt=("", "")):
    """-> [(regel, params, (x, y))] for one sheet's elements. params feed the message text.
    blatt: (function, location) of the sheet. Where a device has one, params["_voll"] holds the values
    to show instead (full designations); the other params name the finding, e.g. to ignore it."""
    from relaycad_skin import drahtnummern
    out = []
    voll = lambda a: KZ.zusammen(*KZ.struktur(a, blatt), str(a.get("IND", "")).strip())
    for n in drahtnummern.netze(elemente, voll):
        seg = n["segmente"][0] if n["segmente"] else None
        pos = (seg.x1, seg.y1) if seg is not None else (0.0, 0.0)
        if REGEL_KURZSCHLUSS in regeln:
            pots = sorted({p for p in (potential(t) for t in n["pfeile"]) if p})
            if len(pots) > 1:
                out.append((REGEL_KURZSCHLUSS, {"a": pots[0], "b": pots[1], "alle": ", ".join(pots)}, pos))
        if REGEL_AUSGANG in regeln:
            quellen = [p for p in n["pins"] if ist_ausgang(p.rsplit(":", 1)[-1])]
            if len(quellen) > 1:
                lang = [p for p in n["pins_voll"] if ist_ausgang(p.rsplit(":", 1)[-1])]
                kw = {"pins": ", ".join(quellen)}
                if lang != quellen:
                    kw["_voll"] = {"pins": ", ".join(lang)}
                out.append((REGEL_AUSGANG, kw, pos))
    if REGEL_SCHUTZ in regeln:
        out.extend(schutz_befunde(elemente))
    if REGEL_SPANNUNG in regeln and katalog:
        out.extend(spannungs_befunde(elemente, katalog))
    if REGEL_OFFEN in regeln:
        out.extend(offen_befunde(elemente))
    return _mit_struktur(out, elemente, blatt)


def _mit_struktur(befunde, elemente, blatt):
    """Adds the full designation to findings that name one device by its tag."""
    lang = {}
    for el in elemente:
        werte = KZ.werte_von(el)
        tag = str((werte or {}).get("IND", "")).strip()
        if tag:
            voll = KZ.zusammen(*KZ.struktur(werte, blatt), tag)
            if voll != tag:
                lang.setdefault(tag, voll)
    for _regel, kw, _pos in befunde:
        if kw.get("ind") in lang:
            kw["_voll"] = {"ind": lang[kw["ind"]]}
    return befunde


def offen_befunde(elemente):
    """Rule 6: a device pin from which no wire leads to another pin, terminal or cross reference (one finding per
    device, naming its pins), and a wire end that lies on another wire without a junction: it looks connected and
    is not. Connections are those of the reports (reports.netz), so what is listed there is what counts here.
    A sheet without any wire is not a wired diagram and is left alone.
    -> [(REGEL_OFFEN, {"ind", "pins"}, (x, y)) or ("lose", {"x", "y"}, (x, y))]"""
    from relaycad.model.core import Leitung
    from relaycad.reports.netz import Netz, natuerlich
    leitungen = [l for l in elemente if isinstance(l, Leitung)]
    if not leitungen:
        return []
    netz = Netz()
    netz.blatt_hinzufuegen(0, elemente)         # one sheet: every cross reference stays an end point
    geraete = {}
    for n in netz.knoten:
        if n.art == "pin" and n.bes is not None and not netz.ziele(n):
            geraete.setdefault(id(n.bes), []).append(n)
    out = []
    for pins in geraete.values():
        namen = sorted({n.name or "?" for n in pins}, key=natuerlich)
        out.append((REGEL_OFFEN, {"ind": pins[0].kennz, "pins": ", ".join(namen)}, (pins[0].x, pins[0].y)))
    for n in netz.knoten:
        if n.art == "frei" and len(n.kanten) == 1 and any(_mitten_drauf(n.x, n.y, l) for l in leitungen):
            out.append(("lose", {"x": round(n.x, 1), "y": round(n.y, 1)}, (n.x, n.y)))
    return out


def _mitten_drauf(x, y, l, tol=0.4):
    """(x, y) lies on the wire l, away from both of its ends."""
    dx, dy = l.x2 - l.x1, l.y2 - l.y1
    laenge = (dx * dx + dy * dy) ** 0.5
    if laenge <= 2 * tol:
        return False
    t = ((x - l.x1) * dx + (y - l.y1) * dy) / laenge            # distance along the wire
    return tol < t < laenge - tol and abs((x - l.x1) * dy - (y - l.y1) * dx) / laenge <= tol


_NUM_POT = re.compile(r"^[+-]?(\d+(?:\.\d+)?)V(DC|AC)?$", re.IGNORECASE)
TOLERANZ = 0.10          # a rated voltage within 10 % of the supply counts as matching


def potential_spannung(pot):
    """'+24V' -> (24.0, 'DC'); '230VAC' -> (230.0, 'AC'); '24V' -> (24.0, ''); L1, N, PE, 0V -> None
    (mains phases carry no number: the supply voltage of the plant is not known to the program)."""
    m = _NUM_POT.match(str(pot or ""))
    if not m:
        return None
    u = float(m.group(1))
    if u <= 0:
        return None
    art = (m.group(2) or "").upper()
    if not art and str(pot).startswith(("+", "-")):
        art = "DC"
    return u, art


def spannungs_befunde(elemente, katalog):
    """Rule 3: a device whose rated voltage (parts catalogue, C1) differs from the voltage of a supply potential
    on its net, or whose rating says AC where the net is DC (or the other way round). `katalog` is
    {TYP.upper(): entry} (reports.daten_listen.katalog_dict). A device without type or rating is skipped.
    -> [(REGEL_SPANNUNG, {"ind", "typ", "nenn", "netz"}, (x, y))]"""
    from relaycad.electrical import bauteile
    from relaycad.model.core import BlockReferenz
    from relaycad_skin import drahtnummern
    geraete = {}
    for el in elemente:
        if isinstance(el, BlockReferenz):
            a = getattr(el, "attribute", {})
            ind = str(a.get("IND", "")).strip()
            typ = str(a.get("TYP", "")).strip()
            if ind and typ and typ.upper() in katalog:
                geraete.setdefault(ind, (el, typ, katalog[typ.upper()]))
    out, gemeldet = [], set()
    for n in drahtnummern.netze(elemente):
        pots = [(p, potential_spannung(p)) for p in sorted({p for p in (potential(t) for t in n["pfeile"]) if p})]
        pots = [(p, v) for p, v in pots if v]
        if not pots:
            continue
        for pin in n["pins"]:
            ind = pin.rsplit(":", 1)[0]
            if ind not in geraete or ind in gemeldet:
                continue
            el, typ, eintrag = geraete[ind]
            nenn = bauteile.zahl_mit_einheit(eintrag.get("spannung"))
            if nenn is None or nenn <= 0:
                continue
            text = str(eintrag.get("spannung", "")).upper()
            art_nenn = "DC" if "DC" in text or "=" in text else ("AC" if "AC" in text or "~" in text else "")
            for p, (u, art) in pots:
                falsch = abs(nenn - u) > TOLERANZ * u
                if art and art_nenn and art != art_nenn:
                    falsch = True
                if falsch:
                    gemeldet.add(ind)
                    out.append((REGEL_SPANNUNG, {"ind": ind, "typ": typ,
                                                 "nenn": str(eintrag.get("spannung", "")).strip(), "netz": p},
                                (el.x, el.y)))
                    break
    return out


def schutz_befunde(elemente, tabelle=None):
    """Rule 4: a motor, drive or load whose feeder holds no protective device. The feeder is followed from the
    consumer through the devices a current passes (contacts, switches, terminals, contactors, drives, supplies)
    until a protective device (breaker, fuse, overload relay ...) is found. A path that leaves the sheet through a
    cross reference counts as protected (the protection is out of sight); a consumer without any wire is left
    to the open-pin check. -> [(REGEL_SCHUTZ, {"ind", "name"}, (x, y))]"""
    from relaycad.electrical import funktionsklasse as F
    from relaycad.electrical.logic import verbindungspunkte
    from relaycad.model.core import BlockReferenz, Klemme
    from relaycad_skin import drahtnummern
    tabelle = F.bibliothek_klassen() if tabelle is None else tabelle
    R = lambda x, y: (round(x, 2), round(y, 2))
    netze = drahtnummern.netze(elemente)
    netz_von = {}
    for i, n in enumerate(netze):
        for s in n["segmente"]:
            netz_von[R(s.x1, s.y1)] = i
            netz_von[R(s.x2, s.y2)] = i
    fremd = {i for i, n in enumerate(netze) if any(potential(t) is None for t in n["pfeile"])}
    knoten = []           # (element, class, set of net indices)
    for el in elemente:
        if isinstance(el, BlockReferenz):
            nets = {netz_von[R(vp.x, vp.y)] for vp in verbindungspunkte([el]) if R(vp.x, vp.y) in netz_von}
            knoten.append((el, F.klasse_von_referenz(el, tabelle), nets))
        elif isinstance(el, Klemme):
            nets = {netz_von[p] for p in (R(*el.anschluss_oben()), R(*el.anschluss_unten())) if p in netz_von}
            knoten.append((el, F.KLEMME, nets))
    an_netz = {}
    for k, (_el, _c, nets) in enumerate(knoten):
        for i in nets:
            an_netz.setdefault(i, []).append(k)
    out = []
    for k0, (el, kl, nets) in enumerate(knoten):
        if kl not in F.VERBRAUCHER or not nets:
            continue
        besucht, offen, geschuetzt = {k0}, list(nets), False
        gesehen_netze = set()
        while offen and not geschuetzt:
            i = offen.pop()
            if i in gesehen_netze:
                continue
            gesehen_netze.add(i)
            if i in fremd:
                geschuetzt = True               # continues on another sheet: cannot judge
                break
            for k in an_netz.get(i, []):
                if k in besucht:
                    continue
                besucht.add(k)
                c = knoten[k][1]
                if c in F.SCHUTZGERAETE:
                    geschuetzt = True
                    break
                if c in F.DURCHLASS:
                    offen.extend(knoten[k][2])
        if not geschuetzt:
            ind = str(getattr(el, "attribute", {}).get("IND", "")).strip() if isinstance(el, BlockReferenz) else ""
            out.append((REGEL_SCHUTZ, {"ind": ind or getattr(el, "block_name", "?")}, (el.x, el.y)))
    return out


def _spule_kw(art, el, wo):
    ind = el.attribute.get("IND", "").strip()
    kw = {"art": art, "ind": ind}
    if any(wo):
        kw["_voll"] = {"ind": KZ.zusammen(*wo, ind)}
    return kw


def spulen_befunde(blaetter, einbauorte=None, tabelle=None, funktionen=None):
    """Rule 5: coils and contacts that do not pair up. A relay contact needs a driving device with the same
    identifier (coil, contactor, protective device, drive, PLC ... anything that is not itself a contact) with the same
    function and location; a relay coil (designation K..., not a contactor or a valve coil) needs at least one contact with its identifier.
    Elements without a numbered identifier are left to the open-pin and identifier checks. blaetter: [(index, name, elements)].
    -> [(blatt_index, blatt_name, REGEL_SPULE, {"art", "ind"}, (x, y))] with art 'kontakt' or 'spule'."""
    from relaycad.electrical import funktionsklasse as F
    from relaycad.model.core import BlockReferenz, ist_einpolig
    tabelle = F.bibliothek_klassen() if tabelle is None else tabelle
    kontakte, treiber, spulen = {}, set(), {}
    for idx, name, elemente in blaetter:
        blatt = (str((funktionen or {}).get(idx, "") or ""), str((einbauorte or {}).get(idx, "") or ""))
        for el in elemente:
            if not isinstance(el, BlockReferenz) or ist_einpolig(el):
                continue
            ind = str(el.attribute.get("IND", "")).strip()
            if not any(ch.isdigit() for ch in ind):       # empty or the placeholder "-K": not yet numbered
                continue
            key = (KZ.struktur(el.attribute, blatt), ind.upper())
            c = F.klasse_von_referenz(el, tabelle)
            if c == F.KONTAKT:
                kontakte.setdefault(key, []).append((idx, name, el))
            elif c in (F.KLEMME, F.SONSTIGE):
                continue
            else:
                treiber.add(key)
                if c == F.SPULE and ind.lstrip("-+=").upper().startswith("K"):      # relay coils only (valve and brake coils drive no contacts)
                    spulen.setdefault(key, []).append((idx, name, el))
    out = []
    for key, liste in kontakte.items():
        if key not in treiber:
            for idx, name, el in liste:
                out.append((idx, name, REGEL_SPULE, _spule_kw("kontakt", el, key[0]), (el.x, el.y)))
    for key, liste in spulen.items():
        if key not in kontakte:
            for idx, name, el in liste:
                out.append((idx, name, REGEL_SPULE, _spule_kw("spule", el, key[0]), (el.x, el.y)))
    return out
