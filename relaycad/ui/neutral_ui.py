# -*- coding: utf-8 -*-
"""
relaycad/ui/neutral_ui.py - Project > Export netlist (XML) and Project > Compare with netlist file (BSD-3-Clause).
The logic is in relaycad/fileio/neutral.py.
"""
import tkinter as tk
from tkinter import ttk, filedialog

from relaycad.common.i18n import tr
from relaycad.fileio import neutral as NE
from relaycad.ui import meldung as messagebox


def diff_text(v):
    """The differences of NE.vergleichen() as text in the interface language."""
    z = []
    for d in v["geraete_nur_a"]:
        z.append(tr("msg.neutral.nur_projekt", was=tr("msg.neutral.geraet") + " " + d))
    for d in v["geraete_nur_b"]:
        z.append(tr("msg.neutral.nur_datei", was=tr("msg.neutral.geraet") + " " + d))
    for d, (a, b) in sorted(v["pins"].items()):
        z.append(tr("msg.neutral.pins", geraet=d, a=", ".join(a) or "-", b=", ".join(b) or "-"))
    for s, (a, b) in sorted(v["klemmen"].items()):
        z.append(tr("msg.neutral.klemmen", leiste=s, a=", ".join(a) or "-", b=", ".join(b) or "-"))
    for n in v["netze_nur_a"]:
        z.append(tr("msg.neutral.nur_projekt", was=tr("msg.neutral.netz") + " " + " - ".join(n)))
    for n in v["netze_nur_b"]:
        z.append(tr("msg.neutral.nur_datei", was=tr("msg.neutral.netz") + " " + " - ".join(n)))
    return "\n".join(z) if z else tr("msg.neutral.gleich")


class NeutralMixin:
    def _neutral_blaetter(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return None
        if not self._blatt_sichern():
            return None
        infos, indizes = self._zeichnungsblaetter_einlesen()
        if infos is None:
            return None
        self._neutral_struktur = ({i: inf.einbauort for i, inf in zip(indizes, infos)},
                                  {i: inf.funktion for i, inf in zip(indizes, infos)})
        return [(i, inf.name, inf.elemente) for i, inf in zip(indizes, infos)
                if self._art_schluessel(p.blaetter[i].art) != "gestell"]

    def netzliste_exportieren(self):
        bl = self._neutral_blaetter()
        if bl is None:
            return
        pf = filedialog.asksaveasfilename(parent=self.root, defaultextension=".xml", initialfile=self.projekt.name + ".xml",
                                          filetypes=[("XML", "*.xml"), ("KiCad netlist", "*.net")])
        if not pf:
            return
        try:
            with open(pf, "w", encoding="utf-8", newline="\n") as fh:
                xml = NE.exportieren(bl, self.projekt.name, None, *self._neutral_struktur)
                fh.write(NE.kicad_netzliste(NE.lesen(xml)) if pf.lower().endswith(".net") else xml)
        except OSError as e:
            messagebox.showerror(tr("menu.projekt.netz_export"), str(e), parent=self.root)
            return
        self.status.set(tr("msg.neutral.exportiert", pfad=pf))

    def netzliste_vergleichen(self):
        bl = self._neutral_blaetter()
        if bl is None:
            return
        pf = filedialog.askopenfilename(parent=self.root, filetypes=[("XML", "*.xml"), ("*", "*.*")])
        if not pf:
            return
        try:
            with open(pf, "rb") as fh:
                datei = NE.lesen(fh.read())
        except (OSError, NE.NeutralFehler) as e:
            messagebox.showerror(tr("menu.projekt.netz_vergleich"), str(e), parent=self.root)
            return
        mein = NE.lesen(NE.exportieren(bl, self.projekt.name, None, *self._neutral_struktur))
        text = diff_text(NE.vergleichen(mein, datei))
        win = tk.Toplevel(self.root)
        win.title(tr("menu.projekt.netz_vergleich").rstrip(". "))
        win.transient(self.root)
        t = tk.Text(win, width=90, height=24, wrap="word")
        t.insert("1.0", text)
        t.configure(state="disabled")
        t.pack(fill="both", expand=True, padx=8, pady=8)
        ttk.Button(win, text=tr("dlg.schliessen"), command=win.destroy).pack(pady=(0, 8))
