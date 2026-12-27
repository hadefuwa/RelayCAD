# -*- coding: utf-8 -*-
"""
relaycad/ui/streifen.py - the thin strip a collapsed side bar leaves behind (BSD-3-Clause).

Side bar and block browser are never removed from the window: collapsed, each is a narrow strip at
its own edge with one button that expands it again.
"""
import tkinter as tk
from tkinter import ttk

from relaycad.ui.widgets import Tooltip


class Streifen(ttk.Frame):
    def __init__(self, parent, pfeil, tipp, befehl):
        super().__init__(parent, padding=(2, 6))
        self.knopf = ttk.Button(self, text=pfeil, width=2, command=befehl)
        self.knopf.pack(side=tk.TOP)
        self.tipp = tipp
        Tooltip(self.knopf, tipp)
