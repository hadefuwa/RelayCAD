# -*- coding: utf-8 -*-
"""A block with variants and no attributes opens on double-click, also a copy placed before the variant."""
import os
import sys
import types

RAIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIN)
sys.path.insert(0, os.path.join(RAIN, "tests"))
import stub  # noqa: F401,E402
import relaycad.ui.app as A  # noqa: E402
from relaycad.model.core import BlockDefinition, BlockReferenz, Kreis, Linie  # noqa: E402

klasse = next(v for v in vars(A).values() if isinstance(v, type) and "_element_bearbeiten" in vars(v))
d = BlockDefinition("Pump", (0.0, 0.0), [Kreis(0.0, 0.0, 10.0)])
ref = BlockReferenz(0.0, 0.0, d.name, d.elemente)
d.variante_hinzufuegen("B", [Kreis(0.0, 0.0, 10.0), Linie(-12.0, -12.0, 12.0, 12.0)])

geoeffnet = []
app = types.SimpleNamespace(block_bibliothek={"Pump": d}, attribute_bearbeiten=geoeffnet.append)
app._varianten_abgleichen = lambda r: klasse._varianten_abgleichen(app, r)
klasse._element_bearbeiten(app, ref)
assert geoeffnet == [ref], "double-click opens the dialog"
assert ref.variantennamen() == ["A", "B"], "the earlier copy knows variant B"
print("OK")
