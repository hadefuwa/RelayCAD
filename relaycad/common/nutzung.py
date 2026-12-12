# -*- coding: utf-8 -*-
"""
relaycad/common/nutzung.py - which blocks this user places (NO Tkinter).

Feeds the quick buttons of the block browser bar. The data stays on this computer, in the user's own
configuration file (key SCHLUESSEL): {block key: [times placed, time of the last placing]}. A block of the
shipped symbol library is stored relative to the library ("lib:01 Connections/Earth.relayblock"), so the
entries survive an update or a move of the program.
"""
import os

SCHLUESSEL = "block_nutzung"
BIBLIOTHEK = "lib:"
MODI = ("zuletzt", "haeufig")        # most recent / most used
HOECHSTENS = 200                     # older entries are dropped


def schluessel(pfad, bibliothek):
    """The stored key of the block file `pfad`; `bibliothek` is the folder of the symbol library."""
    p, b = os.path.abspath(pfad), os.path.abspath(bibliothek)
    if os.path.normcase(p).startswith(os.path.normcase(b) + os.sep):
        return BIBLIOTHEK + os.path.relpath(p, b).replace(os.sep, "/")
    return p


def pfad(key, bibliothek):
    if key.startswith(BIBLIOTHEK):
        return os.path.join(bibliothek, *key[len(BIBLIOTHEK):].split("/"))
    return key


def _eintraege(cfg):
    d = cfg.get(SCHLUESSEL)
    if not isinstance(d, dict):
        return {}
    return {k: v for k, v in d.items()
            if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v)}


def merken(cfg, key, zeit):
    """Counts one placing of `key` at time `zeit` in the configuration dict `cfg` (changed in place)."""
    d = _eintraege(cfg)
    d[key] = [d.get(key, [0, 0])[0] + 1, zeit]
    if len(d) > HOECHSTENS:
        d = dict(sorted(d.items(), key=lambda kv: kv[1][1], reverse=True)[:HOECHSTENS])
    cfg[SCHLUESSEL] = d
    return cfg


def liste(cfg, modus, bibliothek, anzahl=8):
    """Up to `anzahl` block files that still exist, the most recent or most used first."""
    if modus == "haeufig":
        def rang(kv):
            return kv[1][0], kv[1][1]
    else:
        def rang(kv):
            return kv[1][1]
    out = []
    for key, _wert in sorted(_eintraege(cfg).items(), key=rang, reverse=True):
        p = pfad(key, bibliothek)
        if os.path.isfile(p):
            out.append(p)
            if len(out) == anzahl:
                break
    return out
