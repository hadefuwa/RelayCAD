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
        hoehe = 0.0
        for el in liste:
            try:
                hoehe = min(hoehe, el.bbox()[1])
            except Exception:
                pass
        refs, fehlt = FP.platzieren(abgl["neu"], self._footprint_block, 0.0, hoehe - 20.0 if liste else 0.0)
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
