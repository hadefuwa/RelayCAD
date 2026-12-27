"""Behaviour fixes for upstream RelayCAD, applied like the skin (no edits under relaycad/).

Each fix wraps one upstream method and falls back to the original otherwise, so an
upstream fix of the same problem simply makes the wrapper a no-op.
"""


def _layout_ohne_viewport(app):
    return app._ist_layout() and app._aktiver_viewport is None


def layout_zoom_ohne_viewport(cls):
    """Layout bar Zoom + / - / Fit: upstream only acts on the active viewport and is a
    no-op otherwise (the buttons are meant to be disabled then, but the Kivy interface
    does not show them greyed out). Without an active viewport they now zoom the sheet,
    and Fit shows the whole sheet."""
    orig_fit = cls._vp_fit_aktueller
    orig_faktor = cls._vp_zoom_faktor
    orig_anzeige = cls._viewport_modus_anzeige_aktualisieren

    def _vp_fit_aktueller(self):
        if _layout_ohne_viewport(self):
            self.zoom_grenzen()
            return
        orig_fit(self)

    def _vp_zoom_faktor(self, faktor):
        if _layout_ohne_viewport(self):
            self._zoom(faktor)
            return
        orig_faktor(self, faktor)

    def _viewport_modus_anzeige_aktualisieren(self):
        orig_anzeige(self)
        if hasattr(self, "viewport_leiste") and _layout_ohne_viewport(self):
            for name in ("_vp_btn_plus", "_vp_btn_minus", "_vp_btn_fit"):
                w = getattr(self, name, None)
                if w is not None:
                    try:
                        w.configure(state="normal")
                    except Exception:
                        pass

    cls._vp_fit_aktueller = _vp_fit_aktueller
    cls._vp_zoom_faktor = _vp_zoom_faktor
    cls._viewport_modus_anzeige_aktualisieren = _viewport_modus_anzeige_aktualisieren


def _kontakte_aufteilen(art, pins, ort):
    """One mirror entry of a multi-pole device -> one entry per pole.

    Upstream types a device from ALL its pins at once, so a 3-pole main contact
    (1-2, 3-4, 5-6) turns into one 'changeover' (digits 1, 2, 4 present).
      - single-digit pins in odd/even pairs (1-2, 3-4, 5-6, 7-8): main contacts,
        each a make contact (IEC);
      - two-digit auxiliary pins (13-14, 21-22, 11-12-14): grouped by the
        ordinal (first) digit, each group typed by its function digits.
    Anything else is returned unchanged."""
    from relaycad.electrical.logic import kontakt_art
    ps = [str(p).strip() for p in pins if str(p).strip()]
    if len(ps) < 3 or not all(p.isdigit() for p in ps):
        return [(art, pins, ort)]
    if all(len(p) == 1 for p in ps):
        zahlen = sorted(int(p) for p in ps)
        paare = [(a, a + 1) for a in zahlen if a % 2 == 1 and a + 1 in zahlen]
        if 2 * len(paare) != len(zahlen):
            return [(art, pins, ort)]
        return [("schliesser", (str(a), str(b)), ort) for a, b in paare]
    if all(len(p) == 2 for p in ps):
        gruppen = {}
        for p in ps:
            gruppen.setdefault(p[0], []).append(p)
        if len(gruppen) < 2:
            return [(art, pins, ort)]
        return [(kontakt_art(g), tuple(sorted(g)), ort)
                for _k, g in sorted(gruppen.items())]
    return [(art, pins, ort)]


def kontaktspiegel_pro_pol(logic_modul, app_modul):
    """Contact mirror lists every pole of multi-pole contacts separately, typed
    correctly (see _kontakte_aufteilen)."""
    original = logic_modul.geraete_referenzen

    def geraete_referenzen(eigene, *a, **kw):
        erg = original(eigene, *a, **kw)
        for g in eigene:
            kont = getattr(g["obj"], "kontakte", None)
            if kont:
                neu = [e for k in kont for e in _kontakte_aufteilen(*k)]
                neu.sort(key=lambda k: (k[1], str(k[2])))
                g["obj"].kontakte = neu
        return erg

    logic_modul.geraete_referenzen = geraete_referenzen
    app_modul.geraete_referenzen = geraete_referenzen      # imported by name there


# Field names that library symbols carry as literal default values ("not filled in").
_PLATZHALTER_FELDER = ("MAN", "TYP", "PER")


def platzhalter_nicht_zeichnen(core_modul):
    """Device masks: the library symbols ship with the literal defaults MAN / TYP /
    PER, which upstream treats as "not filled in" in its lists but still draws.
    Draw them as empty fields instead (IND stays visible, so an untagged device
    still shows that it needs a tag). Values in the files are unchanged."""
    cls = core_modul.ElektroMaske
    original = cls.aufgeloest

    def aufgeloest(self, platzhalter=None):
        ersetzt = {t: v for t, v in self.werte.items()
                   if t in _PLATZHALTER_FELDER and str(v).strip() == t}
        if not ersetzt:
            return original(self, platzhalter)
        for t in ersetzt:
            self.werte[t] = ""
        try:
            return original(self, platzhalter)
        finally:
            self.werte.update(ersetzt)

    cls.aufgeloest = aufgeloest


def spule_ohne_kontaktspiegel(cls):
    """Newly inserted relay coils: no contact-mirror graphic under the coil, just the
    reference list (EPLAN style - contacts are separate symbols elsewhere, each
    referring back to the coil). The library symbols default to the mirror below;
    the insert dialog still offers it per device. Existing drawings are unchanged."""
    original = cls._attribute_abfragen

    def _attribute_abfragen(self, ref):
        m = ref.geraet_maske() if hasattr(ref, "geraet_maske") else None
        if m is not None and m.spiegel == "unten":
            m.spiegel = "liste"
        return original(self, ref)

    cls._attribute_abfragen = _attribute_abfragen


def pinbeschriftung_lesbar(core_modul):
    """Pin labels in rotated symbols: upstream keeps block texts upright, but pin labels
    follow the pin direction, so a symbol turned by 180 deg (e.g. a contact with its
    common on top) gets upside-down pin numbers. Between 90 and 270 deg the label is
    now written upright and right-aligned to the same point - same side of the pin,
    readable. Files are unchanged."""
    cls = core_modul.Verbindungspunkt
    original = cls.text_element

    def text_element(self):
        t = original(self)
        if t is not None and 90.0 + 1e-6 < t.winkel % 360.0 < 270.0 - 1e-6:
            t.winkel = (t.winkel + 180.0) % 360.0
            t.einfuegepunkt = "mitte_rechts"
        return t

    cls.text_element = text_element


def _ort_eplan(o):
    """Reference target as sheet-row-column, e.g. (4, "15/J") -> "4-J-15", (2, "") -> "2".
    Upstream writes "4/15/J". Sheet numbers lose leading zeros ("004" -> "4")."""
    if isinstance(o, (tuple, list)):
        blatt, feld = o[0], (o[1] if len(o) > 1 else "")
    else:
        blatt, feld = o, ""
    blatt = str(blatt)
    if blatt.isdigit():
        blatt = str(int(blatt))
    if not feld:
        return blatt
    spalte, _, zeile = str(feld).partition("/")
    return f"{blatt}-{zeile}-{spalte}" if zeile else f"{blatt}-{spalte}"


def referenzen_eplan_stil(core_modul):
    """References like EPLAN: "(4-J-15)" = sheet 4, row J, column 15 of the sheet's
    coordinate frame, without the word "Sheet". Applies to device/contact references,
    contact mirrors, cross-reference arrows and the generated lists."""
    from relaycad.common.i18n import tr
    core_modul.ort_text = _ort_eplan
    for name in ("daten", "daten_listen", "daten_sps"):
        try:
            mod = __import__(f"relaycad.reports.{name}", fromlist=["ort_text"])
            if hasattr(mod, "ort_text"):
                mod.ort_text = _ort_eplan
        except ImportError:
            pass

    def ohne_blattwort(s):
        return s.replace("(" + tr("qv.blatt") + " ", "(") if isinstance(s, str) else s

    qv = core_modul.Querverweis
    orig_ziel = qv.ziel_text
    qv.ziel_text = lambda self: ohne_blattwort(orig_ziel(self))

    for cls in (core_modul.ElektroMaske, core_modul.Kabel):
        original = cls.aufgeloest

        def aufgeloest(self, platzhalter=None, _o=original):
            out = _o(self, platzhalter)
            for t in out:
                if isinstance(getattr(t, "inhalt", None), str) and "(" in t.inhalt:
                    t.inhalt = ohne_blattwort(t.inhalt)
            return out

        cls.aufgeloest = aufgeloest


_DRAHT_TEXTE = {
    "menu.elektro.drahtnummern": {"en": "Number wires", "de": "Drahtnummern vergeben",
                                  "es": "Numerar cables", "fr": "Numéroter les fils"},
    "tb.wz.drahtnummern": {"en": "Number wires (keeps existing numbers)",
                           "de": "Drahtnummern vergeben (vorhandene bleiben)",
                           "es": "Numerar cables (mantiene los existentes)",
                           "fr": "Numéroter les fils (garde les numéros existants)"},
    "msg.drahtnummern": {"en": "Wire numbers: {n} nets numbered.",
                         "de": "Drahtnummern: {n} Netze nummeriert.",
                         "es": "Números de cable: {n} redes numeradas.",
                         "fr": "Numéros de fil : {n} réseaux numérotés."},
    "msg.drahtnummern.layout": {"en": "Wire numbers work in the model view.",
                                "de": "Drahtnummern gibt es in der Modell-Ansicht.",
                                "es": "Los números de cable funcionan en la vista de modelo.",
                                "fr": "Les numéros de fil fonctionnent dans la vue modèle."},
}


def drahtnummern_ui(app_modul):
    """Electrical > Number wires and a button on the Electrical toolbar
    (relaycad_skin.drahtnummern; re-running keeps the numbers already shown)."""
    from relaycad.common.i18n import TEXTE, tr
    from relaycad.ui import icons
    from relaycad_skin import drahtnummern
    for key, sprachen in _DRAHT_TEXTE.items():
        for code, tabelle in TEXTE.items():
            tabelle.setdefault(key, sprachen.get(code, sprachen["en"]))

    orig_icon = icons._zeichne

    def _zeichne(name, d, c, f):
        if name != "drahtnummern":
            return orig_icon(name, d, c, f)
        icons._l(d, [(28, 6), (28, 94)], icons.STRICH, c, f)          # the wire
        try:
            from PIL import ImageFont
            schrift = ImageFont.truetype("arialbd.ttf", max(8, int(40 * f)))
        except Exception:
            schrift = None
        d.text((40 * f, 50 * f), "12", fill=c, font=schrift, anchor="lm")

    icons._zeichne = _zeichne

    cls = app_modul.CadApp

    def drahtnummern_vergeben(self):
        if self._ist_layout():
            self.status.set(tr("msg.drahtnummern.layout"))
            return
        try:
            erg = drahtnummern.nummerieren(self)
        except ValueError as e:
            self.status.set(str(e))
            return
        self.status.set(tr("msg.drahtnummern", n=len(erg)))

    cls.drahtnummern_vergeben = drahtnummern_vergeben

    def drahtnummer_sperren(self, an):
        n = drahtnummern.sperren(self, self.auswahl, an)
        self.status.set(tr("msg.nummer.gesperrt" if an else "msg.nummer.entsperrt", n=n))

    cls.drahtnummer_sperren = drahtnummer_sperren

    orig_menu = cls._build_menu

    def _build_menu(self, *a, **kw):
        erg = orig_menu(self, *a, **kw)
        bar = getattr(self, "_menubar", None)
        if bar is not None:
            for i in range((bar.index("end") or 0) + 1):
                if bar.type(i) == "cascade" and bar.entrycget(i, "label") == tr("menu.elektro"):
                    m = bar.nametowidget(bar.entrycget(i, "menu"))
                    m.add_separator()
                    m.add_command(label=tr("menu.elektro.drahtnummern"),
                                  command=self.drahtnummern_vergeben)
                    break
        return erg

    cls._build_menu = _build_menu

    orig_tb = cls._build_toolbars

    def _build_toolbars(self, *a, **kw):
        erg = orig_tb(self, *a, **kw)
        tb = getattr(self, "tbE", None)
        if tb is not None:
            self._befehl_knopf(tb, "drahtnummern", app_modul.ICON_ROT,
                               self.drahtnummern_vergeben, textkey="tb.wz.drahtnummern")
        return erg

    cls._build_toolbars = _build_toolbars


PROJEKT_ENDUNG = ".relayprj"
ALTE_ENDUNG = ".katieprj"


def projekt_konvertieren(p):
    """Rename an open project's .katieprj file to .relayprj (same content)."""
    import os
    if getattr(p, "_endung", PROJEKT_ENDUNG) == PROJEKT_ENDUNG:
        return False
    alt = p.projektdatei
    p._endung = PROJEKT_ENDUNG
    neu = p.projektdatei
    if os.path.exists(neu):
        p._endung = ALTE_ENDUNG
        raise OSError(f"{neu} already exists")
    if os.path.exists(alt):
        os.replace(alt, neu)
    return True


def projektendung(app_modul):
    """RelayCAD projects use .relayprj. Older .katieprj projects still open (double click,
    open dialogs, MCP) and keep saving to their own file; renaming converts them."""
    import os
    from relaycad.model import project
    project.PROJEKT_ENDUNG = PROJEKT_ENDUNG           # new projects, renaming
    app_modul.PROJEKT_ENDUNG = PROJEKT_ENDUNG         # dialogs, "is this a project?"
    P = project.Projekt

    def projektdatei(self):
        return os.path.join(self.ordner, self.name + getattr(self, "_endung", PROJEKT_ENDUNG))

    P.projektdatei = property(projektdatei)

    orig_laden = P.laden.__func__

    def laden(cls, pfad):
        p = orig_laden(cls, pfad)
        endung = os.path.splitext(pfad)[1].lower()
        p._endung = endung if endung in (PROJEKT_ENDUNG, ALTE_ENDUNG) else PROJEKT_ENDUNG
        return p

    P.laden = classmethod(laden)

    orig_umbenennen = P.umbenennen

    def umbenennen(self, neuer_name):
        projekt_konvertieren(self)                     # a renamed project becomes .relayprj
        return orig_umbenennen(self, neuer_name)

    P.umbenennen = umbenennen

    # double click / command line: an old .katieprj is a project too
    cls = app_modul.CadApp
    orig_aussen = cls.datei_von_aussen_oeffnen

    def datei_von_aussen_oeffnen(self, pfad, blatt=None, nur_seiten=False):
        if str(pfad).lower().endswith(ALTE_ENDUNG) and os.path.isfile(pfad):
            pfad = os.path.abspath(str(pfad))
            if self._tabs_da() and not self._tab_unberuehrt():
                self.projekt_aus_datei_oeffnen(pfad, blatt, nur_seiten, neuer_tab=True)
            elif self._projekt_aenderungen_klaeren("wechseln"):
                self.projekt_aus_datei_oeffnen(pfad, blatt, nur_seiten)
            return
        return orig_aussen(self, pfad, blatt, nur_seiten)

    cls.datei_von_aussen_oeffnen = datei_von_aussen_oeffnen

    # open dialogs: list old projects next to new ones
    fd = app_modul.filedialog
    orig_ask = fd.askopenfilename

    def askopenfilename(*a, **kw):
        typen = kw.get("filetypes")
        if typen:
            kw["filetypes"] = [(t, m.replace("*" + PROJEKT_ENDUNG,
                                             f"*{PROJEKT_ENDUNG} *{ALTE_ENDUNG}"))
                               if isinstance(m, str) and ALTE_ENDUNG not in m else (t, m) for t, m in typen]
        return orig_ask(*a, **kw)

    fd.askopenfilename = askopenfilename


def anwenden(app_modul):
    from relaycad.electrical import logic
    from relaycad.model import core
    layout_zoom_ohne_viewport(app_modul.CadApp)
    kontaktspiegel_pro_pol(logic, app_modul)
    platzhalter_nicht_zeichnen(core)
    spule_ohne_kontaktspiegel(app_modul.CadApp)
    pinbeschriftung_lesbar(core)
    referenzen_eplan_stil(core)
    drahtnummern_ui(app_modul)
    projektendung(app_modul)
