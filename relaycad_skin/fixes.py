"""Behaviour fixes for upstream KatieCAD, applied like the skin (no edits under katiecad/).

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


def anwenden(app_modul):
    layout_zoom_ohne_viewport(app_modul.CadApp)
