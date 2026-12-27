# -*- coding: utf-8 -*-
"""
relaycad/ui/beispiele_ui.py - Project > Example projects (BSD-3-Clause). The examples ship with the program,
possibly in a folder the user may not write to, so opening one opens a copy in the Documents folder. A copy that
is already there is opened as it is: the user's changes stay.
"""
import glob
import os
import shutil
import sys

from relaycad.common.i18n import tr
from relaycad.ui import meldung as messagebox


def beispiel_ordner():
    wurzel = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))
    return os.path.join(wurzel, "examples", "projects")


def beispiele():
    """[(name, folder)] of the examples that came with the program, easiest first."""
    return [(os.path.basename(os.path.dirname(p)), os.path.dirname(p))
            for p in sorted(glob.glob(os.path.join(beispiel_ordner(), "*", "*.relayprj")))]


def kopieren(quelle, ziel_basis):
    """Copies the example folder below ziel_basis unless it is there already -> path of its project file."""
    ziel = os.path.join(ziel_basis, os.path.basename(quelle))
    if not glob.glob(os.path.join(ziel, "*.relayprj")):
        shutil.copytree(quelle, ziel, dirs_exist_ok=True)
    return sorted(glob.glob(os.path.join(ziel, "*.relayprj")))[0]


class BeispieleMixin:
    def beispiel_oeffnen(self, quelle):
        try:
            pfad = kopieren(quelle, os.path.join(os.path.expanduser("~"), "Documents", "RelayCAD examples"))
        except (OSError, IndexError) as ex:
            messagebox.showerror(tr("menu.projekt.beispiele"), str(ex), parent=self.root)
            return
        self.projekt_aus_datei_oeffnen(pfad)
        self._beispiel_geoeffnet = True            # the tutorial's step is done
