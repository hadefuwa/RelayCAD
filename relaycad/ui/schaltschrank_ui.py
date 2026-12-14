# -*- coding: utf-8 -*-
"""
relaycad/ui/schaltschrank_ui.py - Project > Generate panel layout (BSD-3-Clause): a footprint for every device of the
circuit diagram on a panel sheet, named like the device. The logic is in relaycad/electrical/fussabdruck.py.
"""
import os

from relaycad.common.i18n import tr
from relaycad.electrical import fussabdruck as FP
from relaycad.reports.daten_listen import katalog_dict
from relaycad.ui import meldung as messagebox


class SchaltschrankMixin:
    def _footprint_block(self, name):
        from relaycad.automation import SYMBOL_DIR
        from relaycad.electrical.vorplanung import symbol_pfad
        from relaycad.model.blocks import block_laden
        pfad = symbol_pfad(name, os.path.join(SYMBOL_DIR, "Panel layout"))
        if not pfad:
            return None
        try:
            d = block_laden(pfad, self._dict_zu_element)
        except Exception:
            return None
        self.block_bibliothek.setze(d, persistieren=False)
        return d

    def schaltschrank_layout_erzeugen(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        if not self._blatt_sichern():
            return
        infos, indizes = self._zeichnungsblaetter_einlesen()
        if infos is None:
            return
        schema = [(i, inf.name, inf.elemente) for i, inf in zip(indizes, infos)
                  if self._art_schluessel(p.blaetter[i].art) != "gestell"]
        geraete = FP.geraete_erfassen(schema)
        # the panel sheet: the first sheet of type panel layout, else a new one
        panel = next((i for i, b in enumerate(p.blaetter) if self._art_schluessel(b.art) == "gestell"), None)
        if panel is None:
            if not geraete:
                self.status.set(tr("msg.panel.keine"))
                return
            daten = self._leere_zeichnung_daten(einstellungen_uebernehmen=False)
            if not self._blatt_mit_daten_anlegen(tr("blatt.art.gestell"), daten):
                return
            panel = p.aktiv
            p.blaetter[panel].art = tr("blatt.art.gestell")
            self._blatt_art_anwenden(p.blaetter[panel].art)
            p.speichern()
        elif panel != p.aktiv and not self.blatt_wechseln(panel):
            return
        liste = self._ziel_liste()
        vorhanden = {str(el.attribute[FP.DEV]): el for el in liste
                     if hasattr(el, "attribute") and str(el.attribute.get(FP.DEV, "")).strip()}
        abgl = FP.abgleichen(geraete, katalog_dict(p.daten.get("bauteile", [])), {k: None for k in vorhanden})
        breit, hoch = self._blatt_groesse()
        hoehe = hoch
        for el in liste:
            try:
                hoehe = min(hoehe, el.bbox()[1])
            except Exception:
                pass
        refs, fehlt = FP.platzieren(abgl["neu"], self._footprint_block, 20.0, hoehe - 20.0,
                                     breite=breit - 40.0)
        if refs:
            self._snapshot()
            for r in refs:
                r.layer = self._block_layer(r.elemente)
            liste.extend(refs)
            self.redraw()
            p.speichern()
        self.status.set(tr("msg.panel.fertig", neu=len(refs), behalten=len(abgl["behalten"]),
                           entfernt=len(abgl["entfernt"]), ohne=len(abgl["ohne"])))
        zeilen = []
        if abgl["ohne"]:
            zeilen.append(tr("msg.panel.ohne", liste=", ".join(g["ind"] for g in abgl["ohne"])))
        if abgl["entfernt"]:
            zeilen.append(tr("msg.panel.entfernt", liste=", ".join(abgl["entfernt"])))
        if fehlt:
            zeilen.append(tr("msg.panel.fehlt", liste=", ".join(fehlt)))
        if zeilen:
            messagebox.showinfo(tr("menu.projekt.panel").rstrip(". "), "\n\n".join(zeilen), parent=self.root)

    def schaltschrank_anordnen(self):
        """Project > Arrange panel layout on plate: puts the footprints of the panel sheet rail by rail (E2)."""
        import tkinter as tk
        from tkinter import ttk
        from relaycad.electrical import plattenbelegung as PB
        from relaycad.model import schrank
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        panel = next((i for i, b in enumerate(p.blaetter) if self._art_schluessel(b.art) == "gestell"), None)
        if panel is None:
            self.status.set(tr("msg.panel.kein_blatt"))
            return
        if panel != p.aktiv and not self.blatt_wechseln(panel):
            return
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.platte.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        eintraege = ["%s - %s x %s" % (schrank.vorgabe_name(s), s[3], s[4]) for s in schrank.SCHRAENKE]
        wahl = tk.StringVar(value=eintraege[3])
        ttk.Label(f, text=tr("dlg.platte.schrank")).grid(row=0, column=0, sticky="w")
        ttk.Combobox(f, textvariable=wahl, values=eintraege, state="readonly", width=48).grid(row=0, column=1, pady=2)
        ttk.Label(f, text=tr("dlg.platte.hinweis"), wraplength=420).grid(row=1, column=0, columnspan=2, sticky="w", pady=6)

        def los():
            s = schrank.SCHRAENKE[eintraege.index(wahl.get())]
            win.destroy()
            self._platte_belegen(float(s[3]), float(s[4]))
        ttk.Button(f, text=tr("dlg.platte.anordnen"), command=los).grid(row=2, column=1, sticky="e")

    def _platte_belegen(self, pb, ph):
        from relaycad.electrical import plattenbelegung as PB
        liste = self._ziel_liste()
        refs = [el for el in liste if hasattr(el, "attribute") and str(el.attribute.get(FP.DEV, "")).strip()]
        if not refs:
            self.status.set(tr("msg.panel.keine_fussabdruecke"))
            return
        infos, indizes = self._zeichnungsblaetter_einlesen()
        gruppe = {}
        if infos is not None:
            schema = [(i, inf.name, inf.elemente) for i, inf in zip(indizes, infos)
                      if self._art_schluessel(self.projekt.blaetter[i].art) != "gestell"]
            for g in FP.geraete_erfassen(schema):
                gruppe[g["ind"].lower()] = g["blatt"]
        teile, nach = [], {}
        for k, r in enumerate(refs):
            x1, y1, x2, y2 = r.bbox()
            dev = str(r.attribute[FP.DEV]).lstrip("-")
            teile.append({"id": k, "b": x2 - x1, "h": y2 - y1, "gruppe": gruppe.get(dev.lower(), -1)})
            nach[k] = r
        erg = PB.anordnen(teile, pb, ph)
        self._snapshot()                                   # one undo step for the whole arrangement
        for k, (x, y) in erg["positionen"].items():
            r = nach[k]
            x1, y1, x2, y2 = r.bbox()
            r.x += x - x1
            r.y += (-y) - y2
        self.redraw()
        self.projekt.speichern()
        self.status.set(tr("msg.platte.fertig", n=len(erg["positionen"]), reihen=len(erg["reihen"]),
                           nicht=len(erg["nicht_platziert"]), frei=int(round(erg["frei"] * 100))))
        if erg["nicht_platziert"]:
            namen = ", ".join(str(nach[k].attribute[FP.DEV]) for k in erg["nicht_platziert"])
            messagebox.showwarning(tr("dlg.platte.titel"), tr("msg.platte.nicht", liste=namen), parent=self.root)
