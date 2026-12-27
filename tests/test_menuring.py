"""The tour frames the menu entry its step text names."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from relaycad_skin.menuring import zeile_finden

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1

ansicht = ["Page (model)", "Layout", "Page view", "", "Zoom extents (G, middle double-click)",
           "Drawings side by side", "Drawings: equal widths", "Block browser bar"]
check(zeile_finden(ansicht, "Choose View > Drawings side by side.") == 5, "entry after >")
check(zeile_finden(ansicht, "Click View, then Block browser bar, then Dock right.") == 7, "cascade")
check(zeile_finden(["Dock left", "Dock right"], "Click View, then Block browser bar, then Dock right.") == 1, "sub menu")
check(zeile_finden(ansicht, "Choose View > Zoom extents to see all.") == 4, "without the shortcut")
check(zeile_finden(ansicht, "The layout is a page. Choose View > Page view.") == 2, "path beats prose")
check(zeile_finden(["New", "New sheet"], "Choose Project > New sheet.") == 1, "longer label")
check(zeile_finden(["Export lists..."], "Choose Project > Export lists, then tick them.") == 0, "without dots")
check(zeile_finden(ansicht, "Draw a wire.") is None, "nothing named")
print("test_menuring OK (%d Pruefungen)" % ok)
