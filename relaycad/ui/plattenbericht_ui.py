# -*- coding: utf-8 -*-
"""
relaycad/ui/plattenbericht_ui.py - Project > Panel report (BSD-3-Clause): duct fill, heat map and drill data of
the panel sheet. The logic is in relaycad/electrical/plattenbericht.py.
"""
import tkinter as tk
from tkinter import ttk, filedialog

from relaycad.common.i18n import tr
from relaycad.electrical import drahtliste as DR
from relaycad.electrical import fussabdruck as FP
from relaycad.electrical import kennzeichen as KZ
from relaycad.electrical import plattenbericht as PL
from relaycad.electrical.bauteile import zahl_mit_einheit
from relaycad.reports import seiten as SEI
from relaycad.reports.daten_listen import katalog_dict


class PlattenberichtMixin:
    def plattenbericht_daten(self):
        """(footprints, wires, {device: power loss in W or None}) of the project, or None."""
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return None
        if not self._blatt_sichern():
            return None
        infos, indizes = self._zeichnungsblaetter_einlesen()
        if infos is None:
            return None
        schema, teile = [], []
        for i, inf in zip(indizes, infos):
            if self._art_schluessel(p.blaetter[i].art) != "gestell":
                schema.append((i, inf.name, inf.elemente))
                continue
            for el in inf.elemente:
                dev = str(getattr(el, "attribute", {}).get(FP.DEV, "")).strip() if hasattr(el, "attribute") else ""
                if dev:
                    x1, y1, x2, y2 = el.bbox()
                    teile.append({"dev": dev.lstrip("-"), "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                                  "wo": KZ.struktur(el.attribute, self._kz_blatt(i))})
        if not teile:
            self.status.set(tr("msg.panel.keine_fussabdruecke"))
            return None
        bl = [(k, el) for k, (_i, _n, el) in enumerate(schema)]
        eo = {k: p.blaetter[i].einbauort for k, (i, _n, _e) in enumerate(schema)}
        fkt = {k: p.blaetter[i].funktion for k, (i, _n, _e) in enumerate(schema)}
        netz = SEI.netz_aufbauen(bl, eo, fkt)
        kurzname = {}
        for t in teile:                  # the name the wires use for this footprint
            namen = netz.namen.passend(t["dev"], t.pop("wo"))
            kurz, t["dev"] = t["dev"], KZ.kurz(namen[0]) if len(namen) == 1 else t["dev"]
            kurzname[t["dev"].lower()] = kurz.lower()
        mitten = {t["dev"].lower(): ((t["x1"] + t["x2"]) / 2.0, (t["y1"] + t["y2"]) / 2.0) for t in teile}
        drahte = DR.drahtliste(SEI.DL.verbindungsliste(netz, bl, lambda k: k + 1, eo, fkt), mitten)
        katalog = katalog_dict(p.daten.get("bauteile", []))
        verlust = {}
        for g in FP.geraete_erfassen(schema):
            e = katalog.get(str(g.get("typ", "")).strip().upper(), {})
            verlust[g["ind"].lstrip("-").lower()] = zahl_mit_einheit(e.get("verlust"))
        verlust = {name: verlust.get(kurz) for name, kurz in kurzname.items()}
        return teile, drahte, verlust

    def plattenbericht_dialog(self):
        daten = self.plattenbericht_daten()
        if daten is None:
            return
        teile, drahte, verlust = daten
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.pber.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        nb = ttk.Notebook(f)
        nb.pack(fill="both", expand=True)

        t1 = ttk.Frame(nb, padding=6)
        nb.add(t1, text=tr("dlg.pber.kanal"))
        cols = ("kanal", "adern", "flaeche", "anteil")
        baum = ttk.Treeview(t1, columns=cols, show="headings", height=8)
        for c, w in zip(cols, (140, 80, 120, 140)):
            baum.heading(c, text=tr("dlg.pber.sp." + c))
            baum.column(c, width=w, anchor="w")
        baum.pack(fill="both", expand=True)
        for z in PL.kanalfuellung(teile, drahte):
            name = tr("dlg.pber.seite") if z["kanal"] == 0 else str(z["kanal"])
            voll = "  " + tr("dlg.pber.zuvoll") if z["zu_voll"] else ""
            baum.insert("", "end", values=(name, z["adern"], z["flaeche"], "%d %%%s" % (round(z["anteil"] * 100), voll)))

        t2 = ttk.Frame(nb, padding=6)
        nb.add(t2, text=tr("dlg.pber.waerme"))
        c = tk.Canvas(t2, width=540, height=360, bg="#ffffff", highlightthickness=0)
        c.pack()
        x0, x1 = min(t["x1"] for t in teile), max(t["x2"] for t in teile)
        y0, y1 = min(t["y1"] for t in teile), max(t["y2"] for t in teile)
        m = min(520.0 / max(1.0, x1 - x0), 340.0 / max(1.0, y1 - y0))
        werte = [verlust.get(t["dev"].lower()) for t in teile]
        groesste = max([w for w in werte if w is not None], default=0.0)
        for t, w in zip(teile, werte):
            ax, ay = 10 + (t["x1"] - x0) * m, 10 + (y1 - t["y2"]) * m
            bx, by = 10 + (t["x2"] - x0) * m, 10 + (y1 - t["y1"]) * m
            c.create_rectangle(ax, ay, bx, by, fill=PL.waermefarbe(w, groesste), outline="#000000")
            c.create_text((ax + bx) / 2, (ay + by) / 2, text=t["dev"] + ("\n%g W" % w if w is not None else ""),
                          fill="#000000", font=("Segoe UI", 8))

        ttk.Label(f, text=tr("dlg.pber.hinweis"), wraplength=540, justify="left").pack(anchor="w", pady=(6, 0))
        loecher = PL.bohrungen(teile)

        def speichern(endung, art, text):
            pf = filedialog.asksaveasfilename(parent=win, defaultextension=endung, filetypes=[(art, "*" + endung)])
            if pf:
                with open(pf, "w", encoding="utf-8", newline="") as fh:
                    fh.write(text)
                self.status.set(tr("msg.pber.gespeichert", n=len(loecher), pfad=pf))
        bf = ttk.Frame(f)
        bf.pack(fill="x", pady=(8, 0))
        ttk.Button(bf, text=tr("dlg.pber.csv"),
                   command=lambda: speichern(".csv", "CSV", PL.bohr_csv(loecher))).pack(side="left", padx=(0, 4))
        ttk.Button(bf, text=tr("dlg.pber.nc"),
                   command=lambda: speichern(".nc", "G-code", PL.gcode(loecher))).pack(side="left")
        ttk.Button(bf, text=tr("dlg.schliessen"), command=win.destroy).pack(side="right")
        self._plattenbericht_offen = True          # the tutorial's step is done
