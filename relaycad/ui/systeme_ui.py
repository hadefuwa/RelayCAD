# -*- coding: utf-8 -*-
"""
relaycad/ui/systeme_ui.py - Project > Systems and Project > Configurations (BSD-3-Clause).
Systems: save sheets as a reusable system with parameters, insert one. Configurations: options, which sheet belongs to
which option, named sets of options, and the active one (print and export leave out the sheets of options that are off).
The logic is in relaycad/model/systeme.py and relaycad/model/konfiguration.py.
"""
import json
import os
import tkinter as tk
from tkinter import ttk, simpledialog

from relaycad.common.config import konfig_ordner
from relaycad.common.i18n import tr
from relaycad.model import konfiguration as K
from relaycad.model import systeme as S
from relaycad.ui import meldung as messagebox


class SystemeMixin:
    # ---- shared
    def _blatt_mit_daten_anlegen(self, name, daten):
        """Adds a sheet with the given content (.cadjson dict) after the last one and opens it."""
        p = self.projekt
        if not self._blatt_sichern():
            return False
        self._stacks_merken(p.blatt_pfad(p.aktiv))
        aktiv_blatt = p.blaetter[p.aktiv]
        b = p.blatt_hinzufuegen(name)
        self._json_atomar_schreiben(p.blatt_pfad(b), daten)
        p.aktiv = p.blaetter.index(aktiv_blatt)
        p.speichern()
        self._blatt_laden(p.blaetter.index(b))
        p.speichern()
        return True

    def _systemordner(self):
        return os.path.join(konfig_ordner(), S.ORDNER_NAME), os.path.join(self.projekt.ordner, S.ORDNER_NAME)

    # ---- systems
    def systeme_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        benutzer, proj = self._systemordner()
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.sys.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        baum = ttk.Treeview(f, columns=("name", "par", "bes"), show="headings", height=10, selectmode="browse")
        for c, w in (("name", 180), ("par", 180), ("bes", 240)):
            baum.heading(c, text=tr("dlg.sys.sp." + c))
            baum.column(c, width=w, anchor="w")
        baum.pack(fill="both", expand=True)
        liste = []

        def fuellen():
            liste[:] = S.auflisten(benutzer, proj)
            baum.delete(*baum.get_children())
            for s in liste:
                baum.insert("", "end", values=(s["name"], ", ".join(s["parameter"]), s["beschreibung"]))

        def waehl():
            sel = baum.selection()
            return liste[baum.index(sel[0])] if sel else None

        def speichern():
            if not self._blatt_sichern():
                return
            name = simpledialog.askstring(tr("dlg.sys.titel"), tr("dlg.sys.name"), parent=win)
            if not name or not name.strip():
                return
            beschr = simpledialog.askstring(tr("dlg.sys.titel"), tr("dlg.sys.beschreibung"), parent=win) or ""
            try:
                with open(p.blatt_pfad(p.aktiv), encoding="utf-8") as fh:
                    daten = json.load(fh)
                par = {n: "" for n in S.platzhalter(daten)}
                S.speichern(proj, name, [(p.blaetter[p.aktiv].name, daten)], par, beschr)
            except (OSError, ValueError, S.SystemFehler) as e:
                messagebox.showerror(tr("dlg.sys.titel"), str(e), parent=win)
                return
            fuellen()
            self.status.set(tr("msg.sys.gespeichert", name=name.strip()))

        def einfuegen():
            s = waehl()
            if s is None:
                return
            try:
                system = S.laden(s["pfad"])
            except S.SystemFehler as e:
                messagebox.showerror(tr("dlg.sys.titel"), str(e), parent=win)
                return
            werte = {}
            for n, vorgabe in system["parameter"].items():
                w = simpledialog.askstring(tr("dlg.sys.titel"), tr("dlg.sys.wert", name=n), initialvalue=vorgabe,
                                           parent=win)
                if w is None:
                    return
                werte[n] = w.strip()
            win.destroy()
            for name, daten in S.einfuegen(system, werte):
                self._blatt_mit_daten_anlegen(name, daten)
            self.status.set(tr("msg.sys.eingefuegt", name=system.get("name", "")))

        def loeschen():
            s = waehl()
            if s and messagebox.askyesno(tr("dlg.sys.titel"), tr("msg.sys.loeschen", name=s["name"]), parent=win):
                try:
                    S.loeschen(s["pfad"])
                except S.SystemFehler as e:
                    messagebox.showerror(tr("dlg.sys.titel"), str(e), parent=win)
                fuellen()

        bf = ttk.Frame(f)
        bf.pack(fill="x", pady=(8, 0))
        for key, cmd in (("speichern", speichern), ("einfuegen", einfuegen), ("loeschen", loeschen)):
            ttk.Button(bf, text=tr("dlg.sys." + key), command=cmd).pack(side="left", padx=(0, 4))
        ttk.Button(bf, text=tr("dlg.schliessen"), command=win.destroy).pack(side="right")
        fuellen()

    # ---- configurations
    def konfiguration_dialog(self):
        p = self.projekt
        if p is None:
            self.status.set(tr("msg.projekt.kein_projekt"))
            return
        k = K.lesen(p.daten)
        win = tk.Toplevel(self.root)
        win.title(tr("dlg.konf.titel"))
        win.transient(self.root)
        f = ttk.Frame(win, padding=10)
        f.pack(fill="both", expand=True)
        aktiv = tk.StringVar(value=k["aktiv"] or "-")
        zeile = ttk.Frame(f)
        zeile.pack(fill="x")
        ttk.Label(zeile, text=tr("dlg.konf.aktiv")).pack(side="left")
        cb = ttk.Combobox(zeile, textvariable=aktiv, state="readonly", width=24)
        cb.pack(side="left", padx=6)
        blaetter = ttk.Treeview(f, columns=("blatt", "option"), show="headings", height=9, selectmode="browse")
        blaetter.heading("blatt", text=tr("dlg.nav.sp.blatt"))
        blaetter.heading("option", text=tr("dlg.konf.option"))
        blaetter.column("blatt", width=240)
        blaetter.column("option", width=160)
        blaetter.pack(fill="both", expand=True, pady=6)
        info = tk.StringVar()
        ttk.Label(f, textvariable=info, wraplength=480).pack(anchor="w")

        def fuellen():
            cb["values"] = ["-"] + list(k["konfigurationen"])
            blaetter.delete(*blaetter.get_children())
            for i, b in enumerate(p.blaetter):
                blaetter.insert("", "end", iid=str(i), values=(p.nummer(i) + " " + b.name, k["blaetter"].get(b.datei, "")))
            zeilen = ["%s: %s" % (n, ", ".join(o) or "-") for n, o in k["konfigurationen"].items()]
            info.set(tr("dlg.konf.optionen") + " " + (", ".join(k["optionen"]) or "-") + "\n" + "\n".join(zeilen))

        def option_neu():
            n = simpledialog.askstring(tr("dlg.konf.titel"), tr("dlg.konf.option_name"), parent=win)
            if n and n.strip() and n.strip() not in k["optionen"]:
                k["optionen"].append(n.strip())
                fuellen()

        def option_weg():
            n = simpledialog.askstring(tr("dlg.konf.titel"), tr("dlg.konf.option_name"), parent=win)
            if n and n.strip() in k["optionen"]:
                K.option_entfernen(k, n.strip())
                fuellen()

        def blatt_option():
            sel = blaetter.selection()
            if not sel:
                return
            b = p.blaetter[int(sel[0])]
            n = simpledialog.askstring(tr("dlg.konf.titel"), tr("dlg.konf.option_blatt", optionen=", ".join(k["optionen"])),
                                       initialvalue=k["blaetter"].get(b.datei, ""), parent=win)
            if n is None:
                return
            n = n.strip()
            if not n:
                k["blaetter"].pop(b.datei, None)
            elif n in k["optionen"]:
                k["blaetter"][b.datei] = n
            fuellen()

        def konfig_setzen():
            n = simpledialog.askstring(tr("dlg.konf.titel"), tr("dlg.konf.konf_name"), parent=win)
            if not n or not n.strip():
                return
            o = simpledialog.askstring(tr("dlg.konf.titel"), tr("dlg.konf.konf_optionen", optionen=", ".join(k["optionen"])),
                                       initialvalue=", ".join(k["konfigurationen"].get(n.strip(), [])), parent=win)
            if o is None:
                return
            k["konfigurationen"][n.strip()] = [x.strip() for x in o.split(",") if x.strip() in k["optionen"]]
            fuellen()

        def konfig_weg():
            n = aktiv.get()
            k["konfigurationen"].pop(n, None)
            aktiv.set("-")
            fuellen()

        def ok():
            k["aktiv"] = "" if aktiv.get() == "-" else aktiv.get()
            K.schreiben(p.daten, k)
            p.speichern()
            win.destroy()
            n_aus = len(p.blaetter) - len(K.aktive_blaetter(K.lesen(p.daten), [b.datei for b in p.blaetter]))
            self.status.set(tr("msg.konf.gesetzt", aktiv=k["aktiv"] or "-", aus=n_aus))

        bf = ttk.Frame(f)
        bf.pack(fill="x", pady=(8, 0))
        for key, cmd in (("option_neu", option_neu), ("option_weg", option_weg), ("blatt_option", blatt_option),
                         ("konfig_neu", konfig_setzen), ("konfig_weg", konfig_weg)):
            ttk.Button(bf, text=tr("dlg.konf." + key), command=cmd).pack(side="left", padx=(0, 4))
        ttk.Button(bf, text=tr("dlg.vorplan.ok"), command=ok).pack(side="right")
        fuellen()

    def _konfig_filtern(self, infos, indizes):
        """(infos, indizes) of _zeichnungsblaetter_einlesen() reduced to the sheets of the active configuration; the
        sheet numbers (the indices) stay what they are."""
        if infos is None:
            return infos, indizes
        erlaubt = set(self._konfig_indizes(indizes))
        paare = [(b, i) for b, i in zip(infos, indizes) if i in erlaubt]
        return [b for b, _i in paare], [i for _b, i in paare]

    def _konfig_indizes(self, indizes):
        """`indizes` reduced to the sheets of the active configuration."""
        p = self.projekt
        k = K.lesen(p.daten)
        if not k["aktiv"]:
            return list(indizes)
        erlaubt = set(K.aktive_blaetter(k, [b.datei for b in p.blaetter]))
        return [i for i in indizes if i in erlaubt]
