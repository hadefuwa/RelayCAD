# -*- coding: utf-8 -*-
"""
relaycad/ui/mehrpolig_ui.py - Project > Multi-line from single-line (BSD-3-Clause): the single-pole symbols of the
current sheet become the multi-pole power circuit on a new sheet. The logic is in relaycad/electrical/mehrpolig.py.
"""
from relaycad.common.i18n import tr
from relaycad.electrical import mehrpolig as MP
from relaycad.ui import meldung as messagebox


class MehrpoligMixin:
    def mehrpolig_erzeugen(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        if self._ist_layout():
            self.status.set(tr("txt.0095"))
            return
        from relaycad.automation import SYMBOL_DIR
        from relaycad.model.blocks import block_laden

        def lade(pfad):
            try:
                d = block_laden(pfad, self._dict_zu_element)
            except Exception:
                return None
            self.block_bibliothek.setze(d, persistieren=False)
            return d
        tab = MP.tabelle(SYMBOL_DIR)
        _b, hoch = self._blatt_groesse()
        neu, bericht = MP.multi_line_erzeugen(self._ziel_liste(), tab, lade, x0=30.0, y0=hoch - 30.0)
        if not bericht["devices"]:
            messagebox.showinfo(tr("dlg.mehr.titel"), tr("msg.mehr.keine"), parent=self.root)
            return
        if not self._blatt_sichern():
            return
        daten = self._leere_zeichnung_daten(einstellungen_uebernehmen=False)
        self._stacks_merken(p.blatt_pfad(p.aktiv))
        aktiv_blatt = p.blaetter[p.aktiv]
        b = p.blatt_hinzufuegen(tr("dlg.mehr.blatt"))
        self._json_atomar_schreiben(p.blatt_pfad(b), daten)
        p.aktiv = p.blaetter.index(aktiv_blatt)
        p.speichern()
        self._blatt_laden(p.blaetter.index(b))
        liste = self._ziel_liste()
        for el in neu:
            if isinstance(el, MP.BlockReferenz):
                el.layer = self._block_layer(el.elemente)
            else:
                el.layer = self._elektro_layer("E_LINES")
        liste.extend(neu)
        self._snapshot()
        self.redraw()
        p.speichern()
        self.status.set(tr("msg.mehr.fertig", feeders=bericht["feeders"], devices=bericht["devices"],
                           wires=bericht["wires"]))
        if bericht["skipped"]:
            messagebox.showwarning(tr("dlg.mehr.titel"), tr("msg.mehr.uebersprungen",
                                                           liste="\n".join(bericht["skipped"])), parent=self.root)
