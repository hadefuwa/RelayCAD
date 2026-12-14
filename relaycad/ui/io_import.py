# -*- coding: utf-8 -*-
"""
relaycad/ui/io_import.py - Project > Import I/O list (BSD-3-Clause): reads a CSV or Excel I/O list, writes symbol and
comment into the PLC modules of the sheet, and offers to place new modules for the channels that have none.
The logic is in relaycad/electrical/io_liste.py.
"""
import os
from tkinter import filedialog

from relaycad.common.i18n import tr
from relaycad.electrical import io_liste as IO
from relaycad.ui import meldung as messagebox


class IoImportMixin:
    def _plc_block(self, name):
        from relaycad.automation import SYMBOL_DIR
        from relaycad.model.blocks import block_laden
        pfad = os.path.join(SYMBOL_DIR, "10 PLC", name + ".relayblock")
        if not os.path.isfile(pfad):
            return None
        d = block_laden(pfad, self._dict_zu_element)
        self.block_bibliothek.setze(d, persistieren=False)
        return d

    def io_liste_importieren(self):
        if self._ist_layout():
            self.status.set(tr("txt.0095"))
            return
        pf = filedialog.askopenfilename(
            parent=self.root, title=tr("dlg.io.titel"),
            filetypes=[(tr("dlg.io.dateien"), "*.csv *.txt *.tsv *.xlsx"), ("*", "*.*")])
        if not pf:
            return
        try:
            with open(pf, "rb") as fh:
                zeilen = IO.lesen(fh.read(), os.path.basename(pf))
        except (OSError, IO.IoFehler) as e:
            messagebox.showerror(tr("dlg.io.titel"), str(e), parent=self.root)
            return
        if not zeilen:
            messagebox.showinfo(tr("dlg.io.titel"), tr("msg.io.leer"), parent=self.root)
            return
        liste = self._ziel_liste()
        self._snapshot()
        res = IO.aktualisieren(liste, zeilen)
        neu = 0
        rest = res["ohne_modul"]
        if rest and messagebox.askyesno(tr("dlg.io.titel"), tr("msg.io.module_fragen", n=len(rest)), parent=self.root):
            plan = IO.module_planen(rest, start=self._naechste_io_nummer(liste))
            hoehe = 0.0
            for el in liste:
                try:
                    hoehe = max(hoehe, el.bbox()[3])
                except Exception:
                    pass
            oben = hoehe + 40.0 if liste else self._blatt_groesse()[1] - 60.0
            refs, fehler = IO.referenzen_bauen(plan, self._plc_block, 20.0, oben)
            for r in refs:
                r.layer = self._block_layer(r.elemente)
            liste.extend(refs)
            neu = len(refs)
            if fehler:
                messagebox.showwarning(tr("dlg.io.titel"), "\n".join(fehler), parent=self.root)
        self.redraw()
        self.status.set(tr("msg.io.fertig", geaendert=len(res["geaendert"]), gleich=res["gleich"], neu=neu))

    @staticmethod
    def _naechste_io_nummer(liste):
        """First free number for module names A1, A2, ... on this sheet."""
        belegt = set()
        for el in liste:
            a = getattr(el, "attribute", None)
            if a and a.get("SPS"):
                ind = str(a.get("IND", "")).lstrip("-")
                if ind[:1] == "A" and ind[1:].isdigit():
                    belegt.add(int(ind[1:]))
        return max(belegt, default=0) + 1
