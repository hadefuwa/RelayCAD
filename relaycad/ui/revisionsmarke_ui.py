# -*- coding: utf-8 -*-
"""
relaycad/ui/revisionsmarke_ui.py - Project > Revision marker around the selection (BSD-3-Clause).
The cloud and triangle are built in relaycad/electrical/revisionsmarke.py.
"""
from relaycad.common.i18n import tr
from relaycad.electrical import revisionsmarke as RM


class RevisionsmarkeMixin:
    def revisionsmarke_setzen(self):
        """Draws a revision cloud around the selected elements and a triangle with the last revision index."""
        if self._ist_layout():
            self.status.set(tr("txt.0095"))
            return
        sel = [e for e in getattr(self, "auswahl", []) if hasattr(e, "bbox")]
        if not sel:
            self.status.set(tr("msg.revmarke.auswahl"))
            return
        boxen = [e.bbox() for e in sel]
        bbox = (min(b[0] for b in boxen), min(b[1] for b in boxen), max(b[2] for b in boxen), max(b[3] for b in boxen))
        daten = self.projekt.daten if self.projekt is not None else {}
        buchstabe = RM.letzte_revision(daten)
        self._snapshot()
        neu = RM.marke_erzeugen(bbox, buchstabe, **self._layer_daten())
        self._ziel_liste().extend(neu)
        self.redraw()
        self.status.set(tr("msg.revmarke.fertig", rev=buchstabe or "-"))
