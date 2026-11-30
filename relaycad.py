# -*- coding: utf-8 -*-
"""RelayCAD start point: KatieCAD with the RelayCAD skin (relaycad_skin/).

    python relaycad.py [--bridge] [file]

Upstream's main.py stays untouched and still starts plain KatieCAD.
"""
from katiecad.ui.kt import oberflaeche_waehlen
oberflaeche_waehlen()            # Kivy (default) or Tk (KATIECAD_UI=tk)

import relaycad_skin             # noqa: E402
relaycad_skin.anwenden()

from katiecad.ui.app import main  # noqa: E402

if __name__ == "__main__":
    main()
