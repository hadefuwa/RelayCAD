# -*- coding: utf-8 -*-
"""Finds symbols that probably exist in the library already (used by the import tools).

A candidate is compared with every .relayblock under symbols/ by file name (English), by block
name (German) and by pin names. The comparison is deliberately loose, because imported shapes are
drawn at another size; its job is to put a short list in front of a person, not to decide.

    likely   same pin names and a similar name, or an almost identical name
    maybe    a similar name, or the same pin names on a symbol with 3 or more pins
"""
import difflib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_WORDS = {"the", "of", "with", "and", "pole", "poles", "pol", "polig"}


def norm(name):
    s = re.sub(r"\.relayblock$", "", name or "", flags=re.I).lower()
    s = s.replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\b(\d+)\s*p\b", r"\1 pole", s)
    return " ".join(w for w in s.split() if w not in _WORDS)


def load_index(symbols_dir=None):
    """[(path relative to symbols/, norm English name, norm German name, set of pin names)]"""
    base = symbols_dir or os.path.join(ROOT, "symbols")
    out = []
    for d, _dirs, files in os.walk(base):
        for f in files:
            if not f.lower().endswith(".relayblock"):
                continue
            p = os.path.join(d, f)
            try:
                with open(p, encoding="utf-8") as fh:
                    blk = json.load(fh)["block"]
            except (OSError, ValueError, KeyError):
                continue
            pins = {str(e.get("inhalt") or e.get("wert") or "") for e in blk.get("elemente", [])
                    if e.get("typ") == "vpunkt"}
            out.append((os.path.relpath(p, base).replace("\\", "/"), norm(f), norm(blk.get("name", "")), pins))
    return out


def find_similar(index, names, pins):
    """names: English/German names of the candidate. Returns [(level, library path), ...]."""
    cands = [norm(n) for n in names if n]
    pins = {str(p) for p in pins}
    res = []
    for path, en, de, ipins in index:
        best = max((difflib.SequenceMatcher(None, c, t).ratio() for c in cands for t in (en, de) if t and c),
                   default=0.0)
        same_pins = bool(pins) and pins == ipins
        if best >= 0.9 or (same_pins and best >= 0.72):
            res.append(("likely", path, best))
        elif best >= 0.75 or (same_pins and len(pins) >= 3 and best >= 0.45):
            res.append(("maybe", path, best))
    res.sort(key=lambda r: (r[0] != "likely", -r[2]))
    return [(lv, p) for lv, p, _b in res[:4]]
