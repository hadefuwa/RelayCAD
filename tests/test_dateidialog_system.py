"""Open / save use the dialogs of the system on Windows and Linux."""
import os, sys, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from relaycad.ui.kt import dlgmod as D

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1

rufe = []
def echt(name):
    def f(**kw):
        rufe.append((name, kw))
        return "x"
    return f

namen = ("askopenfilename", "askopenfilenames", "asksaveasfilename", "askdirectory")
D.ECHT["tkinter.filedialog"] = types.SimpleNamespace(**{n: echt(n) for n in namen})
D._wurzel = lambda: types.SimpleNamespace(lift=lambda: None, update=lambda: None)
D.T._base.ROOT[0] = None
if sys.platform != "darwin":
    for n in namen:
        check(getattr(D.filedialog, n)(parent=object(), title="t") == "x", n)
        check(rufe[-1][0] == n and rufe[-1][1]["title"] == "t", n + ": system dialog")
print("test_dateidialog_system OK (%d Pruefungen)" % ok)
