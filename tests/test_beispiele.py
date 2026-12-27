"""The example projects load, pass the project check and are wired as intended."""
import glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("KCFG_GRAPHICS_WINDOW_STATE", "hidden")
from relaycad import cli                                            # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


# connections that must be on one net (a sample of the branches: the check alone does not see a loose one)
NETZE = {"1 Lamp circuit": [("-F1:2", "-S1:13"), ("-S1:14", "-H1:X1")],
         "2 Start stop with holding contact": [("-S0:22", "-K1:13"), ("-S1:14", "-K1:14"), ("-F1:2", "-K1:23"),
                                               ("-K1:24", "-H1:X1"), ("-H1:X2", "-K1:A2")],
         "3 Reversing contactors with interlock": [("-S0:22", "-K2:13"), ("-S1:14", "-K1:14"),
                                                   ("-S2:14", "-K2:14"), ("-K1:A2", "-K2:A2")]}
pfade = sorted(glob.glob(os.path.join(ROOT, "examples", "projects", "*", "*.relayprj")))
check(len(pfade) == len(NETZE), "three examples: %d" % len(pfade))
for pf in pfade:
    name = os.path.splitext(os.path.basename(pf))[0]
    app = cli.laden(pf)
    offen, _still = cli.pruefen(app)
    check(not offen, "%s: %s" % (name, offen))
    from relaycad.reports import seiten as SEI
    infos, _idx = cli._blaetter(app)
    bl = [(k, b.elemente) for k, b in enumerate(infos)]
    eltern = {}
    def wurzel(a):
        while eltern.setdefault(a, a) != a:
            a = eltern[a]
        return a
    for z in SEI.DL.verbindungsliste(SEI.netz_aufbauen(bl), bl, lambda k: k + 1):
        eltern[wurzel(z["von"])] = wurzel(z["nach"])
    for a, b in NETZE[name]:
        check(wurzel(a) == wurzel(b), "%s: %s and %s are not connected" % (name, a, b))
import tempfile                                                      # noqa: E402
from relaycad.ui import beispiele_ui as B                            # noqa: E402
liste = B.beispiele()
check([n for n, _o in liste] == sorted(NETZE), str(liste))
with tempfile.TemporaryDirectory() as tmp:
    pf = B.kopieren(liste[0][1], tmp)
    with open(pf, "a", encoding="utf-8") as f:
        f.write(" ")
    groesse = os.path.getsize(pf)
    check(B.kopieren(liste[0][1], tmp) == pf and os.path.getsize(pf) == groesse, "an existing copy is not replaced")
print("test_beispiele OK (%d Pruefungen)" % ok)
