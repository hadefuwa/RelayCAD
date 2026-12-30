# -*- coding: utf-8 -*-
"""
relaycad/ui/variantenfenster.py - Window "Manage variants" (Blocks menu): every block of the library
with its variants and previews, filtered to blocks without variants if wanted, and bulk rename, delete,
make default, copy to other blocks, export and import. The file work is in model/variantenverwaltung.py.
"""
import os
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog

from relaycad.common.i18n import tr
from relaycad.model import variantenverwaltung as V
from relaycad.model.blocks import anzeigename, block_laden, symbol_ordner, variantenanzeige, vorschau_geometrie
from relaycad.model.core import BlockDefinition, FARBEN
from relaycad.ui import meldung as messagebox
from relaycad.ui.dialogs import _modal, _zentrieren, zeichne_block_vorschau

VORSCHAU_SPALTEN = 4
VORSCHAU_MAX = 16                    # the hydraulic pump has 15
VORSCHAU_B, VORSCHAU_H = 124, 104
LISTE_MAX = 8                        # names listed in a message


def _aufzaehlen(namen):
    text = "\n".join("  " + n for n in namen[:LISTE_MAX])
    return text + ("\n  \u2026" if len(namen) > LISTE_MAX else "")


class VariantenFenster(tk.Toplevel):
    """Not modal, so the drawing and the tutorial stay usable."""

    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.eintraege = []
        self.sichtbar = []
        self._zeilen = {}            # tree item -> (entry, variant name or None)
        self._verlauf = []           # changes that can be undone
        self.title(tr("vv.titel"))
        self.geometry("1140x720")
        self.transient(app.root)
        self.configure(bg=FARBEN["bg_mittel"])
        self._bauen()
        self.bind("<Escape>", lambda e: self.destroy())
        self.neu_laden()
        _zentrieren(self, app.root)

    # -------------------------------------------------------- widgets
    def _bauen(self):
        f = ttk.Frame(self, padding=10)
        f.pack(fill=tk.BOTH, expand=True)
        f.columnconfigure(0, weight=1)
        f.rowconfigure(1, weight=1)

        kopf = ttk.Frame(f)
        kopf.grid(row=0, column=0, columnspan=2, sticky=tk.EW, pady=(0, 6))
        ttk.Label(kopf, text=tr("vv.ordner")).pack(side=tk.LEFT)
        self.wurzel_var = tk.StringVar(value=tr("vv.alle_ordner"))
        self.cb_wurzel = ttk.Combobox(kopf, textvariable=self.wurzel_var, state="readonly", width=22)
        self.cb_wurzel.pack(side=tk.LEFT, padx=(4, 12))
        self.cb_wurzel.bind("<<ComboboxSelected>>", lambda e: self.anzeigen())
        ttk.Label(kopf, text=tr("vv.suchen")).pack(side=tk.LEFT)
        self.suche_var = tk.StringVar()
        e = ttk.Entry(kopf, textvariable=self.suche_var, width=24)
        e.pack(side=tk.LEFT, padx=(4, 12))
        e.bind("<KeyRelease>", lambda ev: self.anzeigen())
        self.ohne_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(kopf, text=tr("vv.nur_ohne"), variable=self.ohne_var,
                        command=self.anzeigen).pack(side=tk.LEFT)
        self.zahlen = ttk.Label(kopf, text="", style="Hint.TLabel")
        self.zahlen.pack(side=tk.RIGHT)

        links = ttk.Frame(f)
        links.grid(row=1, column=0, sticky="nsew")
        links.columnconfigure(0, weight=1)
        links.rowconfigure(0, weight=1)
        self.baum = ttk.Treeview(links, columns=("anzahl", "ordner"), selectmode="extended", height=20)
        self.baum.heading("#0", text=tr("vv.spalte.name"))
        self.baum.heading("anzahl", text=tr("vv.spalte.anzahl"))
        self.baum.heading("ordner", text=tr("vv.spalte.ordner"))
        self.baum.column("#0", width=300)
        self.baum.column("anzahl", width=70, anchor=tk.CENTER, stretch=False)
        self.baum.column("ordner", width=190)
        self.baum.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(links, orient=tk.VERTICAL, command=self.baum.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self.baum.configure(yscrollcommand=sb.set)
        self.baum.bind("<<TreeviewSelect>>", lambda e: self._auswahl_geaendert())

        rechts = ttk.Frame(f, width=VORSCHAU_SPALTEN * (VORSCHAU_B + 8))
        rechts.grid(row=1, column=1, sticky="n", padx=(10, 0))
        self.kacheln = []
        for i in range(VORSCHAU_MAX):
            r, s = divmod(i, VORSCHAU_SPALTEN)
            c = tk.Canvas(rechts, width=VORSCHAU_B, height=VORSCHAU_H, highlightthickness=1,
                          bg=FARBEN["bg_dunkel"])
            t = ttk.Label(rechts, text="", style="Hint.TLabel", wraplength=VORSCHAU_B, justify=tk.CENTER)
            c.grid(row=2 * r, column=s, padx=3, pady=(3, 0))
            t.grid(row=2 * r + 1, column=s)
            self.kacheln.append((c, t))
        self.vorschau_hinweis = ttk.Label(rechts, text="", style="Hint.TLabel", justify=tk.LEFT,
                                          wraplength=VORSCHAU_SPALTEN * VORSCHAU_B)
        self.vorschau_hinweis.grid(row=20, column=0, columnspan=VORSCHAU_SPALTEN, sticky=tk.W, pady=(6, 0))

        unten = ttk.Frame(f)
        unten.grid(row=2, column=0, columnspan=2, sticky=tk.EW, pady=(8, 0))
        self.knoepfe = {}
        for schluessel, befehl in (("gleiche", self.gleiche_waehlen), ("umbenennen", self.umbenennen),
                                   ("standard", self.als_standard), ("kopieren", self.kopieren),
                                   ("loeschen", self.loeschen)):
            b = ttk.Button(unten, text=tr("vv." + schluessel), command=befehl)
            b.pack(side=tk.LEFT, padx=(0, 4))
            self.knoepfe[schluessel] = b
        ttk.Button(unten, text=tr("vv.schliessen"), command=self.destroy).pack(side=tk.RIGHT)
        for schluessel, befehl in (("rueckgaengig", self.rueckgaengig), ("exportieren", self.exportieren),
                                   ("importieren", self.importieren)):
            b = ttk.Button(unten, text=tr("vv." + schluessel), command=befehl)
            b.pack(side=tk.RIGHT, padx=(0, 4))
            self.knoepfe[schluessel] = b
        self.meldung = ttk.Label(f, text=tr("vv.hinweis"), style="Hint.TLabel", wraplength=1100,
                                 justify=tk.LEFT)
        self.meldung.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=(8, 0))

    # -------------------------------------------------------- list
    def neu_laden(self):
        self._wurzeln = [(n, p) for n, p in self.app._block_wurzeln() if os.path.isdir(p)]
        self.eintraege = V.scannen([p for _n, p in self._wurzeln])
        self.cb_wurzel.configure(values=[tr("vv.alle_ordner")] + [n for n, _p in self._wurzeln])
        self.anzeigen()

    def _anzeigetext(self, e):
        return " ".join([anzeigename(e.name), *(variantenanzeige(n) for n in e.namen)])

    def anzeigen(self):
        """Fills the tree from the filters; the selection stays."""
        vorher = {(e.pfad, n) for e, n in self._gewaehlt()}
        offen = {self._zeilen[i][0].pfad for i in self._zeilen
                 if self._zeilen[i][1] is None and self.baum.exists(i) and self.baum.item(i, "open")}
        wurzel = dict(self._wurzeln).get(self.wurzel_var.get())
        suche = self.suche_var.get()
        self.sichtbar = V.filtern(self.eintraege, wurzel, suche, self.ohne_var.get(), self._anzeigetext)
        self.sichtbar.sort(key=lambda e: anzeigename(e.name).lower())
        self.baum.delete(*self.baum.get_children())
        self._zeilen = {}
        namen = dict((p, n) for n, p in self._wurzeln)
        waehlen = []
        for nr, e in enumerate(self.sichtbar):
            b = "b%d" % nr
            vs = e.varianten
            mit = len(vs) > 1 or vs[0][0] != V.STANDARD
            ordner = namen.get(e.wurzel, "") + ("/" + e.ordner if e.ordner else "")
            aufklappen = e.pfad in offen or bool(suche.strip() and mit and any(
                w in (n + " " + variantenanzeige(n)).lower() for n, _e in vs for w in suche.lower().split()))
            self.baum.insert("", tk.END, iid=b, text=anzeigename(e.name), open=aufklappen,
                             values=(len(vs) if mit else "\u2013", ordner))
            self._zeilen[b] = (e, None)
            if (e.pfad, None) in vorher:
                waehlen.append(b)
            if mit:
                for i, (n, _els) in enumerate(vs):
                    v = "v%d_%d" % (nr, i)
                    text = variantenanzeige(n) + ("  (%s)" % tr("vv.ist_standard") if i == 0 else "")
                    self.baum.insert(b, tk.END, iid=v, text=text, values=("", ""))
                    self._zeilen[v] = (e, n)
                    if (e.pfad, n) in vorher:
                        waehlen.append(v)
        if waehlen:
            self.baum.selection_set(waehlen)
        self.zahlen.config(text=tr("vv.zahlen", n=len(self.sichtbar),
                                   ohne=sum(1 for e in self.sichtbar if e.ohne_varianten)))
        self._auswahl_geaendert()

    def _gewaehlt(self):
        """Selected rows as [(entry, variant name or None)]."""
        return [self._zeilen[i] for i in self.baum.selection() if i in self._zeilen]

    def _varianten_gewaehlt(self):
        """Selected variant rows [(path, variant)]."""
        return [(e.pfad, n) for e, n in self._gewaehlt() if n is not None]

    def _export_auswahl(self):
        """A block row stands for all of its variants."""
        erg = []
        for e, n in self._gewaehlt():
            erg += [(e.pfad, m) for m in ([n] if n is not None else e.namen)]
        return list(dict.fromkeys(erg))

    def _auswahl_geaendert(self):
        varianten = self._varianten_gewaehlt()
        zustand = {"gleiche": bool(varianten), "umbenennen": bool(varianten), "loeschen": bool(varianten),
                   "standard": bool(varianten) and len({p for p, _n in varianten}) == len(varianten),
                   "kopieren": bool(varianten), "exportieren": bool(self._gewaehlt()),
                   "rueckgaengig": bool(self._verlauf)}
        for schluessel, an in zustand.items():
            self.knoepfe[schluessel].state(["!disabled"] if an else ["disabled"])
        self._vorschau()

    # -------------------------------------------------------- previews
    def _vorschau(self):
        bilder = []                          # (entry, variant name)
        gewaehlt = self._gewaehlt()
        for e, n in gewaehlt:
            if n is not None:
                bilder.append((e, n))
            elif len(gewaehlt) == 1:
                bilder += [(e, m) for m in e.namen]
            else:
                bilder.append((e, e.namen[0]))
        definitionen = {}
        for i, (c, t) in enumerate(self.kacheln):
            geom, text = None, ""
            if i < len(bilder):
                e, n = bilder[i]
                try:
                    if e.pfad not in definitionen:
                        definitionen[e.pfad] = block_laden(e.pfad, self.app._dict_zu_element)
                    d = definitionen[e.pfad]
                    els = dict(d.variante_liste()).get(n, d.elemente)
                    geom = vorschau_geometrie(BlockDefinition(d.name, (0.0, 0.0), els))
                    text = variantenanzeige(n) if not e.ohne_varianten or n != V.STANDARD \
                        else anzeigename(e.name)
                    if len({x.pfad for x, _n in bilder}) > 1 and not e.ohne_varianten:
                        text = anzeigename(e.name) + ": " + text
                except Exception as ex:
                    print(f"[RelayCAD] {e.pfad}: {ex}")
                    text = anzeigename(e.name)
            zeichne_block_vorschau(c, geom, VORSCHAU_B, VORSCHAU_H, 8)
            if i >= len(bilder):                 # no frame without a drawing (the grid stays)
                c.configure(bg=FARBEN["bg_mittel"], highlightthickness=0)
            else:
                c.configure(highlightthickness=1)
            t.config(text=text)
        if not bilder:
            text = tr("vv.vorschau_leer")
        elif len(bilder) > VORSCHAU_MAX:
            text = tr("vv.vorschau_mehr", n=len(bilder) - VORSCHAU_MAX)
        else:
            text = ""
        self.vorschau_hinweis.config(text=text)

    # -------------------------------------------------------- helpers for the actions
    def _bibliothek_warnung(self, pfade):
        """Changes to the blocks shipped with the program do not survive an update."""
        wurzel = os.path.normcase(os.path.abspath(symbol_ordner())) + os.sep
        if any(os.path.normcase(os.path.abspath(p)).startswith(wurzel) for p in pfade):
            return "\n\n" + tr("vv.bibliothek_warnung")
        return ""

    def _frage(self, text):
        return messagebox.askyesno(tr("vv.titel"), text, default=messagebox.NO, parent=self)

    def _fertig(self, aenderung, schluessel="vv.geaendert"):
        """After an operation: keeps it for undo, updates the drawing's library and reports."""
        if aenderung.dateien:
            self._verlauf.append(aenderung)
        self._nachziehen(aenderung.pfade)
        self.neu_laden()
        text = tr(schluessel, n=aenderung.anzahl, dateien=len(aenderung.dateien))
        teile = [text]
        if aenderung.ausgelassen:
            teile.append(tr("vv.ausgelassen") + "\n" + _aufzaehlen(
                ["%s: %s (%s)" % (anzeigename(b), variantenanzeige(v), tr("vv.grund." + g))
                 for b, v, g in aenderung.ausgelassen]))
        if aenderung.fehler:
            teile.append(tr("vv.fehler") + "\n" + _aufzaehlen(
                ["%s: %s" % (os.path.basename(p), m) for p, m in aenderung.fehler]))
        self.meldung.config(text=text)
        if len(teile) > 1:
            messagebox.showinfo(tr("vv.titel"), "\n\n".join(teile), parent=self)

    def _nachziehen(self, pfade):
        """Changed block files -> the block library of the drawing and the docked block bar."""
        for pfad in pfade:
            try:
                d = block_laden(pfad, self.app._dict_zu_element)
            except Exception:
                continue
            if self.app.block_bibliothek.get(d.name) is not None:
                self.app.block_bibliothek.setze(d)
        leiste = getattr(self.app, "_blockleiste", None)
        if leiste is not None and pfade:
            try:
                leiste._liste_aktualisieren()
            except Exception as ex:
                print(f"[RelayCAD] Blockleiste: {ex}")

    def _ausfuehren(self, funktion, *args, **kw):
        try:
            return funktion(*args, **kw)
        except V.VariantenFehler as ex:
            messagebox.showerror(tr("vv.titel"), tr("vv.fehler") + "\n" + str(ex), parent=self)
            return None

    # -------------------------------------------------------- actions
    def gleiche_waehlen(self):
        """Selects the variants of the same name in every listed block."""
        namen = {n for _p, n in self._varianten_gewaehlt()}
        iids = [i for i, (_e, n) in self._zeilen.items() if n in namen]
        for i in iids:
            self.baum.item(self.baum.parent(i), open=True)
        self.baum.selection_set(iids)
        self._auswahl_geaendert()
        self.meldung.config(text=tr("vv.gleiche_gewaehlt", n=len(iids)))

    def umbenennen(self):
        auswahl = self._varianten_gewaehlt()
        if not auswahl:
            return
        neu = simpledialog.askstring(tr("vv.titel"), tr("vv.neuer_name"), initialvalue=auswahl[0][1],
                                     parent=self)
        if not neu or not neu.strip():
            return
        pfade = {p for p, _n in auswahl}
        if not self._frage(tr("vv.frage.umbenennen", n=len(auswahl), dateien=len(pfade), name=neu.strip())
                           + self._bibliothek_warnung(pfade)):
            return
        a = self._ausfuehren(V.umbenennen, auswahl, neu)
        if a:
            self._fertig(a)

    def loeschen(self):
        auswahl = self._varianten_gewaehlt()
        if not auswahl:
            return
        pfade = {p for p, _n in auswahl}
        if not self._frage(tr("vv.frage.loeschen", n=len(auswahl), dateien=len(pfade))
                           + self._bibliothek_warnung(pfade)):
            return
        self._fertig(V.loeschen(auswahl), "vv.geloescht")

    def als_standard(self):
        auswahl = self._varianten_gewaehlt()
        if not auswahl:
            return
        pfade = {p for p, _n in auswahl}
        if not self._frage(tr("vv.frage.standard", dateien=len(pfade)) + self._bibliothek_warnung(pfade)):
            return
        self._fertig(V.als_standard(auswahl))

    def kopieren(self):
        quellen = self._varianten_gewaehlt()
        if not quellen:
            return
        quell_pfade = {p for p, _n in quellen}
        ziele = ZielDialog(self, [e for e in self.eintraege if e.pfad not in quell_pfade],
                           dict((p, n) for n, p in self._wurzeln)).result
        if ziele:
            self.kopieren_nach(quellen, ziele)

    def kopieren_nach(self, quellen, ziele):
        plan = self._ausfuehren(V.kopier_plan, quellen, ziele)
        if plan is None:
            return
        text = tr("vv.frage.kopieren", n=plan["neu"], dateien=len(ziele))
        if plan["vorhanden"]:
            text += "\n\n" + tr("vv.kopieren.vorhanden", n=plan["vorhanden"])
        if plan["anschluesse"]:
            text += "\n\n" + tr("vv.kopieren.anschluesse") + "\n" \
                + _aufzaehlen([anzeigename(n) for n in plan["anschluesse"]])
        if not self._frage(text + self._bibliothek_warnung(ziele)):
            return
        a = self._ausfuehren(V.kopieren, quellen, ziele)
        if a:
            self._fertig(a, "vv.kopiert")

    def exportieren(self):
        auswahl = self._export_auswahl()
        if not auswahl:
            return
        pfad = filedialog.asksaveasfilename(
            parent=self, title=tr("vv.exportieren"), defaultextension=V.PAKET_ENDUNG,
            filetypes=[(tr("vv.dateityp"), "*" + V.PAKET_ENDUNG)])
        if not pfad:
            return
        n = self._ausfuehren(V.exportieren, pfad, self.eintraege, auswahl)
        if n is not None:
            self.meldung.config(text=tr("vv.exportiert", n=n, pfad=pfad))

    def importieren(self):
        pfad = filedialog.askopenfilename(
            parent=self, title=tr("vv.importieren"),
            filetypes=[(tr("vv.dateityp"), "*" + V.PAKET_ENDUNG + " *.relayblock *.katieblock")])
        if pfad:
            self.importieren_datei(pfad)

    def importieren_datei(self, pfad):
        inhalt = self._ausfuehren(V.paket_lesen, pfad)
        if inhalt is None:
            return
        # only drawings the program can read
        inhalt = [(name, datei, [(n, els) for n, els in vs if self._lesbar(els)])
                  for name, datei, vs in inhalt]
        plan = V.import_plan([t for t in inhalt if t[2]], self.eintraege)
        ordner = self.app._block_speicherordner()
        wahl = ImportDialog(self, plan, ordner,
                            self._bibliothek_warnung([e.pfad for e, _n, _els in plan.neu + plan.konflikt])).result
        if wahl is None:
            return
        konflikte, anlegen = wahl
        a = V.importieren(plan, konflikte, ordner if anlegen else None)
        self._fertig(a, "vv.importiert")

    def _lesbar(self, elemente):
        try:
            return any(self.app._dict_zu_element(dict(d)) is not None for d in elemente)
        except Exception:
            return False

    def rueckgaengig(self):
        if not self._verlauf:
            return
        a = self._verlauf[-1]
        if not self._frage(tr("vv.frage.rueckgaengig", dateien=len(a.dateien))):
            return
        self._verlauf.pop()
        fehler = a.rueckgaengig()
        self._nachziehen(a.pfade)
        self.neu_laden()
        self.meldung.config(text=tr("vv.zurueckgenommen"))
        if fehler:
            messagebox.showwarning(tr("vv.titel"), tr("vv.rueckgaengig_fehler") + "\n" + _aufzaehlen(
                [os.path.basename(p) for p, _m in fehler]), parent=self)


class ZielDialog(tk.Toplevel):
    """Blocks to copy variants to. result: [paths] or None."""

    def __init__(self, parent, eintraege, wurzelnamen):
        super().__init__(parent)
        self.result = None
        self._alle = sorted(eintraege, key=lambda e: anzeigename(e.name).lower())
        self._wurzelnamen = wurzelnamen
        self._gewaehlt = set()               # stays while the list is filtered
        self._zeigt = []
        self.title(tr("vv.ziele.titel"))
        self.transient(parent)
        _modal(self)
        self.configure(bg=FARBEN["bg_mittel"])
        f = ttk.Frame(self, padding=10)
        f.pack(fill=tk.BOTH, expand=True)
        ttk.Label(f, text=tr("vv.ziele.hinweis"), style="Hint.TLabel", wraplength=420,
                  justify=tk.LEFT).pack(anchor=tk.W)
        self.suche_var = tk.StringVar()
        e = ttk.Entry(f, textvariable=self.suche_var)
        e.pack(fill=tk.X, pady=6)
        e.bind("<KeyRelease>", lambda ev: self._fuellen())
        self.liste = tk.Listbox(f, selectmode=tk.MULTIPLE, width=62, height=18, exportselection=False,
                                bg=FARBEN["bg_dunkel"], fg=FARBEN["text"],
                                selectbackground=FARBEN["cyan"], selectforeground=FARBEN["bg_dunkel"])
        self.liste.pack(fill=tk.BOTH, expand=True)
        self.liste.bind("<<ListboxSelect>>", lambda ev: self._merken())
        bf = ttk.Frame(f)
        bf.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(bf, text=tr("vv.abbrechen"), command=self.destroy).pack(side=tk.RIGHT)
        ttk.Button(bf, text=tr("vv.weiter"), command=self._ok).pack(side=tk.RIGHT, padx=4)
        self._fuellen()
        self.bind("<Escape>", lambda ev: self.destroy())
        e.focus_set()
        _zentrieren(self, parent)
        self.wait_window(self)

    def _fuellen(self):
        self._zeigt = V.filtern(self._alle, suche=self.suche_var.get(),
                                anzeige=lambda e: anzeigename(e.name))
        self.liste.delete(0, tk.END)
        for i, e in enumerate(self._zeigt):
            ordner = self._wurzelnamen.get(e.wurzel, "") + ("/" + e.ordner if e.ordner else "")
            self.liste.insert(tk.END, "%s   \u2013 %s" % (anzeigename(e.name), ordner))
            if e.pfad in self._gewaehlt:
                self.liste.selection_set(i)

    def _merken(self):
        an = set(self.liste.curselection())
        for i, e in enumerate(self._zeigt):
            (self._gewaehlt.add if i in an else self._gewaehlt.discard)(e.pfad)

    def _ok(self):
        self.result = [e.pfad for e in self._alle if e.pfad in self._gewaehlt]
        self.destroy()


class ImportDialog(tk.Toplevel):
    """What an import will do, before it does it. result: (conflict rule, create unknown blocks) or None."""

    def __init__(self, parent, plan, ordner, warnung):
        super().__init__(parent)
        self.result = None
        self.title(tr("vv.imp.los"))
        self.transient(parent)
        _modal(self)
        self.configure(bg=FARBEN["bg_mittel"])
        f = ttk.Frame(self, padding=14)
        f.pack(fill=tk.BOTH, expand=True)

        def text(t, **kw):
            ttk.Label(f, text=t, wraplength=440, justify=tk.LEFT).pack(anchor=tk.W, **kw)

        text(tr("vv.imp.neu", n=len(plan.neu)))
        text(tr("vv.imp.gleich", n=len(plan.gleich)))
        self.konflikt_var = tk.StringVar(value=V.UEBERSPRINGEN)
        if plan.konflikt:
            text(tr("vv.imp.konflikt", n=len(plan.konflikt)) + "\n" + _aufzaehlen(
                ["%s: %s" % (anzeigename(e.name), variantenanzeige(n)) for e, n, _els in plan.konflikt]),
                pady=(8, 2))
            for wert, schluessel in ((V.UEBERSPRINGEN, "vv.imp.ueberspringen"), (V.BEIDE, "vv.imp.beide"),
                                     (V.ERSETZEN, "vv.imp.ersetzen")):
                ttk.Radiobutton(f, text=tr(schluessel), value=wert,
                                variable=self.konflikt_var).pack(anchor=tk.W, padx=(12, 0))
        self.anlegen_var = tk.BooleanVar(value=False)
        if plan.unbekannt:
            text(tr("vv.imp.unbekannt", n=len(plan.unbekannt)) + "\n"
                 + _aufzaehlen([n for n, _v in plan.unbekannt]), pady=(8, 2))
            ttk.Checkbutton(f, text=tr("vv.imp.anlegen"), variable=self.anlegen_var).pack(anchor=tk.W)
            text(ordner)
        if warnung:
            text(warnung.strip(), pady=(8, 0))
        bf = ttk.Frame(f)
        bf.pack(fill=tk.X, pady=(12, 0))
        ttk.Button(bf, text=tr("vv.abbrechen"), command=self.destroy).pack(side=tk.RIGHT)
        ttk.Button(bf, text=tr("vv.imp.los"), command=self._ok).pack(side=tk.RIGHT, padx=4)
        self.bind("<Escape>", lambda ev: self.destroy())
        _zentrieren(self, parent)
        self.wait_window(self)

    def _ok(self):
        self.result = (self.konflikt_var.get(), bool(self.anlegen_var.get()))
        self.destroy()
