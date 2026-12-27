"""End stops, end plates and partitions of terminal strips."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import stub                                                        # noqa: E402,F401
from relaycad.electrical import klemmenleiste as KL                 # noqa: E402
from relaycad.reports import seiten as S                            # noqa: E402

ok = 0
def check(b, text):
    global ok
    if not b:
        print("FEHLER:", text); sys.exit(1)
    ok += 1


z = KL.zubehoer([("-X1", [("PE", ""), ("L1", ""), ("N", ""), ("+24V", ""), ("0V", "")]), ("", [("1", "")])])
check(z["halter"] == ["-X1", "-X1"] and z["platte"] == ["-X1"] and z["trenn"] == ["-X1"], str(z))
z = KL.zubehoer([("-X2", [("1", "SAK 4"), ("2", "SAK 4"), ("3", "SAK 10"), ("", "RES")])])
check(len(z["platte"]) == 2 and not z["trenn"], "a second end plate where the type changes, none for reserves")

klemmen = KL.leiste_erzeugen(["L1", "N", "+24V"], "-X1", 0.0, 0.0)
blaetter = [(0, klemmen)]
netz = S.netz_aufbauen(blaetter)
ohne = S.listen_zeilen("stueckliste", blaetter, lambda i: i + 1, netz, projektdaten={})
mit = S.listen_zeilen("stueckliste", blaetter, lambda i: i + 1, netz, projektdaten={KL.ZUBEHOER: True})
check(len(mit) == len(ohne) + 3, "three accessory rows only when switched on: %d %d" % (len(ohne), len(mit)))
check([r["anzahl"] for r in mit[-3:]] == ["2", "1", "1"] and mit[-3]["kennzeichen"] == ["-X1"], str(mit[-3:]))
check(mit[-1]["pos"] == str(len(mit)), "positions run through")
print("test_klemmenzubehoer OK (%d Pruefungen)" % ok)
