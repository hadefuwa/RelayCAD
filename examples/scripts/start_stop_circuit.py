"""Adds a sheet "Script demo" with a coil, its seal-in contact and a wire between them.

    python -m relaycad.script_api examples/scripts/start_stop_circuit.py
"""
rc.add_sheet(name="Script demo")
coil = rc.place_symbol(name="Coil", x=60, y=100, values={"IND": "K9"})
kontakt = rc.place_symbol(name="NO contact", x=60, y=140, values={"IND": "K9"})
unten = rc.pin(kontakt["index"], "14")       # lower end of the contact ...
oben = rc.pin(coil["index"], "A1")           # ... to the upper end of the coil
rc.draw_wire(points=[unten, oben])
rc.zoom_extents()
print("placed", coil["name"], "and", kontakt["name"])
