# -*- coding: utf-8 -*-
"""
relaycad/ui/streifen.py - the thin strip a collapsed side bar leaves behind (BSD-3-Clause).

Side bar and block browser are never removed from the window: collapsed, each is a narrow strip at
its own edge with an arrow and, written upwards below it, what the arrow expands.
"""
import tkinter as tk
from tkinter import ttk

from relaycad.model.core import FARBEN
from relaycad.ui.widgets import Tooltip

BREITE_TEXT = 22


class Streifen(ttk.Frame):
    def __init__(self, parent, pfeil, text, befehl):
        super().__init__(parent, padding=(2, 6))
        self.knopf = ttk.Button(self, text=pfeil, width=2, command=befehl)
        self.knopf.pack(side=tk.TOP)
        self.schild = tk.Canvas(self, width=BREITE_TEXT, height=240, highlightthickness=0, cursor="hand2",
                                bg=FARBEN["bg_mittel"])
        self.schild.pack(side=tk.TOP, pady=(8, 0))
        self.schild.create_text(BREITE_TEXT // 2, 4, text=text, angle=90, anchor="e", fill=FARBEN["cyan"],
                                font=("Segoe UI", 9))
        self.schild.bind("<Button-1>", lambda e: befehl())
        Tooltip(self.knopf, text)
