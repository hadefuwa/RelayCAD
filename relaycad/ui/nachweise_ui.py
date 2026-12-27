# -*- coding: utf-8 -*-
"""
relaycad/ui/nachweise_ui.py - Project > Short circuit and selectivity, Project > Safety function (BSD-3-Clause).
The calculations are in relaycad/electrical/nachweise.py; the texts are built by functions that open no window.
"""
import tkinter as tk
from tkinter import ttk

from relaycad.common.i18n import tr
from relaycad.electrical import nachweise as NW


def _zahl(v):
    return float(str(v).strip().replace(",", "."))


def kurzschluss_text(w):
    """The answer for the values of the dialog ({field: text}); ValueError for unusable input."""
    r = NW.kurzschluss(_zahl(w["ik"]), _zahl(w["l"]), _zahl(w["a"]), _zahl(w["u"]), _zahl(w["in"]), w["kl"],
                       _zahl(w["icn"]))
    out = [tr("msg.kurz.strom", max="%.0f" % r["ik_max_ende_a"], min="%.0f" % r["ik_min_ende_a"]),
           tr("msg.kurz.schalt_ok" if r["schaltvermoegen_ok"] else "msg.kurz.schalt_nein"),
           tr("msg.kurz.ab_ok" if r["abschaltung_ok"] else "msg.kurz.ab_nein", a="%.0f" % r["ansprech_a"]),
           tr("msg.kurz.zeit", t="%.3g" % r["t_zulaessig_s"])]
    urteil, grenze = NW.selektivitaet(w["oart"], _zahl(w["oin"]), "schalter", _zahl(w["in"]), w["okl"])
    out.append(tr("msg.kurz.sel_" + urteil, a="%.0f" % (grenze or 0)))
    return "\n".join(out + ["", tr("msg.nachweis.hinweis")])


def sicherheit_text(w):
    """w: s, f, p (1/2), kat, mttfd (years), dc (percent), ccf (points)."""
    soll = NW.plr(int(w["s"]), int(w["f"]), int(w["p"]))
    ist, grund = NW.pl(w["kat"], _zahl(w["mttfd"]), _zahl(w["dc"]), _zahl(w["ccf"]))
    out = [tr("msg.sich.plr", pl=soll)]
    if ist is None:
        out.append(tr("msg.sich.grund_" + grund))
    else:
        out.append(tr("msg.sich.pl", pl=ist))
        out.append(tr("msg.sich.ok" if ist >= soll else "msg.sich.nein"))
    return "\n".join(out + ["", tr("msg.nachweis.hinweis")])


class NachweiseMixin:
    def _rechenfenster(self, titel, felder, rechnen):
        """felder: [(key, label key, default, choices or None)]; rechnen({key: text}) -> answer text."""
        win = tk.Toplevel(self.root)
        win.title(titel)
        win.transient(self.root)
        f = ttk.Frame(win, padding=12)
        f.pack(fill="both", expand=True)
        var = {}
        for z, (key, label, vorgabe, wahl) in enumerate(felder):
            ttk.Label(f, text=tr(label)).grid(row=z, column=0, sticky="w", pady=2)
            var[key] = tk.StringVar(value=vorgabe)
            if wahl:
                ttk.Combobox(f, textvariable=var[key], values=wahl, width=10, state="readonly").grid(row=z, column=1,
                                                                                                     padx=8)
            else:
                ttk.Entry(f, textvariable=var[key], width=12).grid(row=z, column=1, padx=8)
        erg = tk.StringVar()
        ttk.Label(f, textvariable=erg, wraplength=440, justify="left").grid(
            row=len(felder) + 1, column=0, columnspan=2, sticky="w", pady=(10, 0))

        def los(_e=None):
            try:
                erg.set(rechnen({k: v.get() for k, v in var.items()}))
                self._nachweis_gerechnet = titel
            except (ValueError, KeyError):
                erg.set(tr("msg.rechnen.eingabe"))
        ttk.Button(f, text=tr("dlg.rechnen.berechnen"), command=los).grid(row=len(felder), column=0, columnspan=2,
                                                                           pady=(8, 0))
        win.bind("<Return>", los)

    def kurzschluss_dialog(self):
        self._rechenfenster(tr("dlg.kurz.titel"), (
            ("ik", "dlg.kurz.ik", "6", None), ("u", "dlg.rechnen.spannung", "400", None),
            ("l", "dlg.rechnen.laenge", "20", None), ("a", "dlg.kurz.querschnitt", "2.5", None),
            ("in", "dlg.kurz.in", "16", None), ("kl", "dlg.kurz.kennlinie", "B", ("B", "C", "D")),
            ("icn", "dlg.kurz.icn", "10", None), ("oart", "dlg.kurz.oart", "schalter", ("schalter", "sicherung")),
            ("oin", "dlg.kurz.oin", "63", None), ("okl", "dlg.kurz.okl", "C", ("B", "C", "D"))), kurzschluss_text)

    def sicherheit_dialog(self):
        self._rechenfenster(tr("dlg.sich.titel"), (
            ("s", "dlg.sich.s", "2", ("1", "2")), ("f", "dlg.sich.f", "1", ("1", "2")),
            ("p", "dlg.sich.p", "1", ("1", "2")), ("kat", "dlg.sich.kat", "3", ("B", "1", "2", "3", "4")),
            ("mttfd", "dlg.sich.mttfd", "40", None), ("dc", "dlg.sich.dc", "90", None),
            ("ccf", "dlg.sich.ccf", "65", None)), sicherheit_text)
