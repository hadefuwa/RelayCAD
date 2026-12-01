# -*- coding: utf-8 -*-
"""RelayCAD start point.

    python main.py [--bridge] [file]

--bridge switches on the local MCP drawing bridge (see mcp_server/). RELAYCAD_UI=tk starts the
plain Tk interface (no skin).
"""
from relaycad.ui.kt import oberflaeche_waehlen
oberflaeche_waehlen()            # Kivy (default) or Tk (RELAYCAD_UI=tk)

import relaycad_skin             # noqa: E402
relaycad_skin.anwenden()

from relaycad.ui.app import main  # noqa: E402

if __name__ == "__main__":
    main()
