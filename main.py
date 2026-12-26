# -*- coding: utf-8 -*-
"""RelayCAD start point.

    python main.py [--bridge] [file]
    python main.py --cli check|export <project> ...   (relaycad/cli.py, no window)

--bridge switches on the local MCP drawing bridge (see mcp_server/). RELAYCAD_UI=tk starts the
plain Tk interface (no skin).
"""
import sys

if __name__ == "__main__" and sys.argv[1:2] == ["--cli"]:    # no window: check / export
    from relaycad.cli import main as cli
    sys.exit(cli(sys.argv[2:]))

from relaycad.ui.kt import oberflaeche_waehlen
oberflaeche_waehlen()            # Kivy (default) or Tk (RELAYCAD_UI=tk)

import relaycad_skin             # noqa: E402
relaycad_skin.anwenden()

from relaycad.ui.app import main  # noqa: E402

if __name__ == "__main__":
    main()
