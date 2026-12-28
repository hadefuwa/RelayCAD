# -*- coding: utf-8 -*-
"""
relaycad/electrical/pruefung.py - Project checks (NO Tkinter).

pruefe(blaetter) -> list of Befund. `blaetter` is a list of
(sheet_index, sheet_name, [elements]).
"""

from collections import defaultdict

from relaycad.model.core import (Querverweis, BlockReferenz, ElektroMaske,
                                 Kabel, Klemme, Leitung, ist_einpolig)
from relaycad.common.i18n import tr
from relaycad.electrical.logic import REF_FELD, _pos, _nahe
from relaycad.reports.netz import leisten_ermitteln
from relaycad.electrical import kennzeichen as KZ
from relaycad.electrical import potentiale

FEHLER, WARNUNG, HINWEIS = "fehler", "warnung", "hinweis"
STUFEN = (FEHLER, WARNUNG, HINWEIS)


class Befund:
    __slots__ = ("stufe", "text", "blatt", "blatt_name", "x", "y", "schluessel")

    def __init__(self, stufe, text, blatt, blatt_name, x, y, schluessel=""):
        self.stufe, self.text = stufe, text
        self.blatt, self.blatt_name, self.x, self.y = blatt, blatt_name, x, y
        self.schluessel = schluessel or text      # names the finding in every language

    def __repr__(self):
        return f"Befund({self.stufe}, {self.text!r}, {self.blatt_name})"


def _schluessel(key, kw):
    """Language-free name of a finding (message key and its values, not the position)."""
    return key + "|" + "|".join("%s=%s" % (k, kw[k]) for k in sorted(kw))


def teilen(befunde, ignoriert, datei_von):
    """-> (open, ignored). ignoriert: the stored [sheet file, key] pairs; datei_von: sheet index -> file.
    A sheet is named by its file, so moving or renaming it keeps the finding ignored."""
    weg = {tuple(e) for e in ignoriert or [] if isinstance(e, (list, tuple)) and len(e) == 2}
    offen, still = [], []
    for b in befunde:
        (still if (datei_von(b.blatt), b.schluessel) in weg else offen).append(b)
    return offen, still


def _geraet_daten(el):
    """-> (tag, rolle, values) of a device element or None."""
    if isinstance(el, ElektroMaske):
        return el.werte.get(REF_FELD, "").strip(), el.rolle, el.werte
    if isinstance(el, BlockReferenz):
        m = el.geraet_maske()
        if m is not None:
            return str(el.attribute.get(REF_FELD, "")).strip(), m.rolle, el.attribute
    return None


def pruefe(blaetter, einbauorte=None, netz_regeln=potentiale.ALLE_REGELN, vorplanung=None, katalog=None,
           funktionen=None):
    """blaetter: [(index, name, elements)]; einbauorte: {index: location}; funktionen: {index: function}.
    The same identifier at different locations or with different functions is no duplicate; a device
    may set its own (electrical/kennzeichen.py).
    netz_regeln: which net rules run (potentiale.ALLE_REGELN; () switches them off).
    katalog: {TYP.upper(): entry} for the voltage rule (reports.daten_listen.katalog_dict).
    vorplanung: the pre-planning list (electrical/vorplanung.py); planned but undrawn devices are reported."""
    res = []
    blatt_von = lambda b: (str((funktionen or {}).get(b[0], "") or ""),
                           str((einbauorte or {}).get(b[0], "") or ""))
    st = lambda werte, b: KZ.struktur(werte, blatt_von(b))

    def add(stufe, key, blatt, el, wo=("", ""), feld="per", **kw):
        # the message shows the full designation; the ignore key keeps the values as before
        x, y = _pos(el)
        anzeige = dict(kw, **{feld: KZ.zusammen(*wo, kw[feld])}) if kw.get(feld) else kw
        res.append(Befund(stufe, tr(key, **anzeige), blatt[0], blatt[1], x, y, _schluessel(key, kw)))

    haupt = defaultdict(list)       # per -> [(sheet, el)]
    hilfs = []
    kabel = defaultdict(list)
    klemmen = defaultdict(list)
    qvs = defaultdict(list)
    for b in blaetter:
        _i, _n, elemente = b
        leisten = leisten_ermitteln([e for e in elemente if isinstance(e, Klemme)
                                      and not ist_einpolig(e)])
        for el in elemente:
            if ist_einpolig(el):
                continue                 # second representation: no duplicate
            g = _geraet_daten(el)
            if g is not None:
                per, rolle, werte = g
                if rolle == "haupt":
                    if not per:
                        add(WARNUNG, "pr.haupt_ohne_ind", b, el)
                    else:
                        haupt[(st(werte, b), per)].append((b, el))
                elif rolle == "hilfs" and per:
                    hilfs.append((st(werte, b), per, b, el))
            elif isinstance(el, Kabel):
                c = el.werte.get("CAB", "").strip()
                if c:
                    kabel[(st(el.werte, b), c)].append((b, el))
            elif isinstance(el, Klemme):
                ind = leisten.get(id(el), "") or el.werte.get("IND", "").strip()
                num = el.werte.get("NUM", "").strip()
                if ind or num:
                    klemmen[(st(el.werte, b), ind, num, getattr(el, "ebene", 1))].append((b, el))
                _klemme_offen(el, elemente, b, res, ind, st(el.werte, b))
            elif isinstance(el, Querverweis) and el.text.strip() and not el.extern:
                qvs[el.text.strip()].append((b, el))

    for (wo, per), liste in haupt.items():
        if len(liste) > 1 and not _stecker_auf_mehreren_blaettern(liste):
            for b, el in liste:
                add(FEHLER, "pr.haupt_doppelt", b, el, wo, per=per, n=len(liste))
    for (wo, c), liste in kabel.items():
        if len(liste) > 1:
            for b, el in liste:
                add(FEHLER, "pr.kabel_doppelt", b, el, wo, per=c, n=len(liste))
    for wo, per, b, el in hilfs:
        if (wo, per) not in haupt:
            add(FEHLER, "pr.hilfs_ohne_haupt", b, el, wo, per=per)
    for (wo, ind, num, _ebene), liste in klemmen.items():
        if len(liste) > 1:
            for b, el in liste:
                add(FEHLER, "pr.klemme_doppelt", b, el, wo, "ind", ind=ind, num=num)
    for t, liste in qvs.items():
        n = len(liste)
        if n > 2:
            for b, el in liste:
                add(FEHLER, "pr.qv_mehrfach", b, el, text=t, n=n)
        elif n == 2:
            (b1, e1), (b2, e2) = liste
            if e1.art == e2.art:
                for b, el in liste:
                    add(WARNUNG, "pr.qv_gleiche_art", b, el, text=t,
                        art=tr("dlg.qv.art." + el.art))
        else:
            b, el = liste[0]
            if not el.extern:
                add(FEHLER, "pr.qv_ohne_gegenstueck", b, el, text=t)
    if netz_regeln:
        for b in blaetter:
            try:
                gefunden = potentiale.netz_befunde(b[2], netz_regeln, katalog, blatt_von(b))
            except ImportError:            # the skin (net builder) is not installed: skip the net rules
                break
            for regel, kw, (x, y) in gefunden:
                kw = dict(kw)
                anzeige = dict(kw, **kw.pop("_voll", {}))
                kw.pop("_voll", None)
                res.append(Befund(potentiale.STUFE.get(regel, FEHLER), tr("pr.netz." + regel, **anzeige), b[0], b[1], x, y,
                                  _schluessel("pr.netz." + regel, kw)))
    if potentiale.REGEL_SPULE in (netz_regeln or ()):
        try:
            for idx, name, regel, kw, (x, y) in potentiale.spulen_befunde(blaetter, einbauorte,
                                                                                 funktionen=funktionen):
                kw = dict(kw)
                voll = kw.pop("_voll", kw)
                res.append(Befund(potentiale.STUFE.get(regel, FEHLER), tr("pr.netz.spule." + kw["art"], ind=voll["ind"]),
                                  idx, name, x, y, _schluessel("pr.netz.spule", kw)))
        except ImportError:
            pass
    if vorplanung:
        from relaycad.electrical import vorplanung as VP
        erste = blaetter[0] if blaetter else (0, "", [])
        for art, was in VP.befunde_texte(vorplanung, blaetter):
            if art == "fehlt":
                res.append(Befund(WARNUNG, tr("pr.vorplan.fehlt", ind=was["ind"],
                                              typ=was["typ"] or was["funktion"] or "-"),
                                  erste[0], erste[1], 0.0, 0.0,
                                  _schluessel("pr.vorplan.fehlt", {"ind": was["ind"]})))
            else:
                res.append(Befund(HINWEIS, tr("pr.vorplan.ungeplant", ind=was), erste[0], erste[1], 0.0, 0.0,
                                  _schluessel("pr.vorplan.ungeplant", {"ind": was})))
    rang = {s: i for i, s in enumerate(STUFEN)}
    res.sort(key=lambda f: (rang[f.stufe], f.blatt, f.text))
    return res


def _pin_namen(ref):
    """The pin names a placed symbol shows (its VPn attribute values)."""
    from relaycad.electrical.logic import verbindungspunkte
    return {str(getattr(vp, "wert", "") or vp.tag).strip() for vp in verbindungspunkte([ref])}


def _stecker_auf_mehreren_blaettern(liste):
    """A plug connector may be drawn in parts, for example on two sheets, as long as every part shows other pins:
    the same designation then is no duplicate. liste = [(sheet, element)] with one designation."""
    from relaycad.reports.daten_listen import ist_stecker
    refs = [el for _b, el in liste]
    if not all(isinstance(el, BlockReferenz) for el in refs):
        return False
    a = refs[0].attribute
    if not ist_stecker(a.get("IND", ""), a.get("TYP", "")):
        return False
    gesehen = set()
    for el in refs:
        pins = _pin_namen(el)
        if not pins or pins & gesehen:
            return False
        gesehen |= pins
    return True


def _klemme_offen(k, elemente, b, res, ind=None, wo=("", "")):
    enden = []
    for l in elemente:
        if isinstance(l, Leitung):
            enden.append((l.x1, l.y1))
            enden.append((l.x2, l.y2))
    for name, p in (("oben", k.anschluss_oben()), ("unten", k.anschluss_unten())):
        if not any(_nahe(p, e) for e in enden):
            nm = ((k.werte.get("IND", "") if ind is None else ind) + ":"
                  + k.werte.get("NUM", "")).strip(":")
            strip = k.werte.get("IND", "") if ind is None else ind
            voll = KZ.zusammen(*wo, nm) if nm and strip else nm
            res.append(Befund(HINWEIS, tr("pr.klemme_offen", name=voll or "-",
                                          seite=tr("pr.seite." + name)),
                              b[0], b[1], k.x, k.y, _schluessel("pr.klemme_offen", {"name": nm, "seite": name})))


def bericht_text(befunde):
    """Plain-text report."""
    if not befunde:
        return tr("pr.ok")
    zeilen = []
    for f in befunde:
        zeilen.append(f"[{tr('pr.stufe.' + f.stufe)}] {f.blatt_name}: {f.text}")
    return "\n".join(zeilen)
