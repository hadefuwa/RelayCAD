# -*- coding: utf-8 -*-
"""
relaycad/ui/rechnen.py - Project > Heat load and Project > Cable sizing (BSD-3-Clause).

The calculations are in relaycad/electrical/waerme.py (D3) and kabel_rechnung.py (D2). The texts are built by
functions that open no window (waerme_text, kabel_text), so they can be tested without a display.
Both screens say they are a design aid, not a certified calculation.
"""
import tkinter as tk
from tkinter import ttk

from relaycad.common.i18n import tr
from relaycad.electrical import kabel_rechnung as KR
from relaycad.electrical import waerme as WM
from relaycad.model.schrank import SCHRAENKE
from relaycad.ui import meldung as messagebox


def _zahl(text, vorgabe=None):
    try:
        return float(str(text).strip().replace(",", "."))
    except ValueError:
        return vorgabe


def waerme_text(zeilen, t_innen=35.0, t_aussen=25.0, reserve=0.2):
    """The heat-load answer for a parts list (rows of daten_listen.stueckliste) as text."""
    summe, fehlt = WM.verlustsumme(zeilen)
    out = [tr("msg.rechnen.verlust", w="%.0f" % summe, dt="%.0f" % (t_innen - t_aussen), r="%.0f" % (reserve * 100))]
    if summe <= 0:
        out.append(tr("msg.rechnen.keine_werte"))
    else:
        k = WM.kleinster_schrank(SCHRAENKE, zeilen, t_innen=t_innen, t_aussen=t_aussen, reserve=reserve)
        if k is not None:
            out.append(tr("msg.rechnen.passt", b=k[1], h=k[0], t=k[2]))
        else:
            gross = max(SCHRAENKE, key=lambda s: s[0] * s[1] * s[2])
            erg = WM.schrank_pruefen(gross, zeilen, t_innen=t_innen, t_aussen=t_aussen, reserve=reserve)
            out.append(tr("msg.rechnen.kuehlung", b=gross[1], h=gross[0], t=gross[2], w="%.0f" % erg["fehlt"]))
    if fehlt:
        out.append(tr("msg.rechnen.ohne_wert", typen=", ".join(sorted(set(fehlt))[:12])))
    out.append("")
    out.append(tr("msg.rechnen.hinweis"))
    return "\n".join(out)


def kabel_text(i_betrieb, laenge_m, spannung_v, phasen=3, cosphi=0.85, verlegeart="C", temperatur=30.0, gruppe=1):
    """The cable-sizing answer as text."""
    r = KR.berechne(i_betrieb, laenge_m, spannung_v, phasen, cosphi, verlegeart, temperatur, gruppe)
    if r["querschnitt"] is None:
        return tr("msg.rechnen.kein_querschnitt", i="%.1f" % i_betrieb) + "\n\n" + tr("msg.rechnen.hinweis_kabel")
    grund = tr("msg.rechnen.grund_" + r["grund"])
    return (tr("msg.rechnen.querschnitt", q="%g" % r["querschnitt"], iz="%.1f" % r["strom_zul"], ib="%.1f" % i_betrieb)
            + "\n" + tr("msg.rechnen.dU", v="%.1f" % r["dU_v"], p="%.1f" % r["dU_prozent"], g="%g" % r["grenze"])
            + "\n" + tr("msg.rechnen.grund", grund=grund) + "\n\n" + tr("msg.rechnen.hinweis_kabel"))


class RechnenMixin:
    def waermelast_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        try:
            if not self._blatt_sichern():
                return
            infos, _idx = self._zeichnungsblaetter_einlesen()
            if infos is None:
                return
            from relaycad.reports import anwenden as _ANW      # noqa: F401  (keeps import order of app.py)
            from relaycad.reports import seiten as SEI
            bl = [(k, b.elemente) for k, b in enumerate(infos)]
            eo = {k: b.einbauort for k, b in enumerate(infos)}
            fkt = {k: b.funktion for k, b in enumerate(infos)}
            netz = SEI.netz_aufbauen(bl, eo, fkt)
            zeilen = SEI.DL.stueckliste(bl, lambda k: k + 1, netz, p.daten.get("bauteile", []), eo, None, fkt)
        except Exception as ex:
            messagebox.showerror(tr("dlg.rechnen.waerme"), str(ex), parent=self.root)
            return
        messagebox.showinfo(tr("dlg.rechnen.waerme"), waerme_text(zeilen), parent=self.root)

    def kabelberechnung_dialog(self):
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.rechnen.kabel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=12)
        f.pack(fill="both", expand=True)
        felder = (("i", "dlg.rechnen.strom", "10"), ("l", "dlg.rechnen.laenge", "20"),
                  ("u", "dlg.rechnen.spannung", "400"), ("c", "dlg.rechnen.cosphi", "0.85"),
                  ("t", "dlg.rechnen.temperatur", "30"), ("g", "dlg.rechnen.gruppe", "1"))
        var = {}
        for z, (k, schl, vor) in enumerate(felder):
            ttk.Label(f, text=tr(schl)).grid(row=z, column=0, sticky="w", pady=2)
            var[k] = tk.StringVar(value=vor)
            ttk.Entry(f, textvariable=var[k], width=10).grid(row=z, column=1, padx=8, pady=2)
        phasen = tk.StringVar(value="3")
        art = tk.StringVar(value="C")
        ttk.Label(f, text=tr("dlg.rechnen.phasen")).grid(row=len(felder), column=0, sticky="w", pady=2)
        ttk.Combobox(f, textvariable=phasen, values=("3", "1", "0"), width=8, state="readonly").grid(
            row=len(felder), column=1, padx=8)
        ttk.Label(f, text=tr("dlg.rechnen.verlegeart")).grid(row=len(felder) + 1, column=0, sticky="w", pady=2)
        ttk.Combobox(f, textvariable=art, values=("B1", "C", "E"), width=8, state="readonly").grid(
            row=len(felder) + 1, column=1, padx=8)
        erg = tk.StringVar(value="")
        ttk.Label(f, textvariable=erg, wraplength=420, justify="left").grid(
            row=len(felder) + 3, column=0, columnspan=2, sticky="w", pady=(10, 4))

        def rechnen(_e=None):
            i = _zahl(var["i"].get())
            l_ = _zahl(var["l"].get())
            u = _zahl(var["u"].get())
            if not i or i <= 0 or l_ is None or l_ < 0 or not u or u <= 0:
                erg.set(tr("msg.rechnen.eingabe"))
                return
            erg.set(kabel_text(i, l_, u, int(phasen.get()), _zahl(var["c"].get(), 0.85) or 0.85, art.get(),
                               _zahl(var["t"].get(), 30.0), int(_zahl(var["g"].get(), 1) or 1)))
        ttk.Button(f, text=tr("dlg.rechnen.berechnen"), command=rechnen).grid(
            row=len(felder) + 2, column=0, columnspan=2, pady=(8, 0))
        win.bind("<Return>", rechnen)
        rechnen()
