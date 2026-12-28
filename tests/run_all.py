"""Runs all tests one after another:  python tests/run_all.py"""
import subprocess, sys, os
hier = os.path.dirname(os.path.abspath(__file__))
tests = ["test_logic", "test_app", "test_app2", "test_electrical_basics",
         "test_electrical_symbols", "test_electrical_devices", "test_titleblock",
         "test_grid", "test_autowire", "test_blockbrowser", "test_kabel", "test_reports", "test_symbols", "test_pruefung", "test_pdf_import", "test_suchen", "test_cad2d", "test_listen", "test_funktion", "test_aendern", "test_3d", "test_schriften", "test_hersteller", "test_farbschema", "test_wand", "test_einpolig", "test_tastenhilfe", "test_sprachen", "test_varianten", "test_pumpenvarianten", "test_wegeventilvarianten", "test_zylindervarianten", "test_druckstromvarianten", "test_variante_mcp", "test_normschrift", "test_raster","test_kanal","test_dwg_schreiben","test_kull","test_xref","test_sicherheit","test_klemme_kasten","test_titelblock_es","test_lizenzen","test_zoom_layout","test_sidebar_breite","test_menuleiste_canvas","test_sicherung","test_cursor_assoziation","test_ansicht_perf","test_reihenfolge","test_wand3d","test_leisten","test_relaycad_werkzeuge", "test_lektionen", "test_blockvarianten_doppelklick", "test_lektion_blattgroesse", "test_menuring", "test_streifen", "test_projektmenue", "test_offen", "test_beispiele", "test_nachweise", "test_plattenbericht", "test_checkliste", "test_bilder", "test_klemmenzubehoer", "test_imported_symbols", "test_makros", "test_potentiale", "test_pdf_lesezeichen", "test_bauteile", "test_kabel_waerme", "test_schnappschuss", "test_script_api", "test_vorplanung", "test_uebersetzung", "test_io_liste", "test_klemmenleiste", "test_funktionsklasse", "test_mehrpolig", "test_navigator", "test_konfiguration_systeme", "test_fussabdruck", "test_plattenbelegung", "test_drahtliste", "test_katalogdatei", "test_neutral", "test_sperren", "test_spannung", "test_spule_kontakt", "test_revisionsmarke", "test_symbolassistent", "test_stecker_teile", "test_sperren_liste", "test_bruecke", "test_nutzung", "test_anleitung", "test_ziehen", "test_verlegen", "test_batch1", "test_kennzeichen", "test_fork_hinweis", "test_brechen", "test_cad_layouts", "test_dachwand", "test_dateidialog", "test_dateidialog_system", "test_dateinamen", "test_etagenleiste", "test_gpu3d", "test_kabel_attr", "test_koerper_eingabe", "test_logo_dialog", "test_montage", "test_titelleiste_wahl", "test_wuerfel_ringe"]
fehler = 0
for t in tests:
    r = subprocess.run([sys.executable, os.path.join(hier, t + ".py")],
                       capture_output=True, text=True)
    zeile = (r.stdout.strip().splitlines() or ["(keine Ausgabe)"])[-1]
    print(("OK    " if r.returncode == 0 else "FEHLER"), t, "-", zeile)
    fehler += r.returncode != 0
sys.exit(1 if fehler else 0)
