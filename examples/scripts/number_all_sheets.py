"""Numbers the wires of every sheet of the open project, then saves it.

    python -m relaycad.script_api examples/scripts/number_all_sheets.py
"""
total = 0


def number(index, sheet):
    global total
    nets = rc.number_wires(start=1)["nets"]
    total += len(nets)
    print("sheet %s %s: %d wire numbers" % (sheet["number"], sheet["name"], len(nets)))


rc.fuer_jedes_blatt(number)
rc.save_project()
print("done: %d wire numbers in %d sheets" % (total, len(rc.blaetter())))
