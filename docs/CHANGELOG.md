# Änderungen

## 1.8.13 (RelayCAD)

- Wird die Farbe einer Leitung geändert, übernehmen alle verbundenen Leitungen und Verbindungspunkte sie. Lektion 4 zeigt es.
- Leitungen folgen beim Verschieben eines Symbols (Ziehen, Pfeiltasten, Schieben) und knicken rechtwinklig ab. Lektion 4 zeigt es.
- Behoben: Eine selbst gezeichnete Leitung lässt sich löschen. Sie bleibt gelöscht, bis eines ihrer beiden Symbole verschoben wird. Lektion 4 zeigt es.

## 1.8.12 (RelayCAD)

- Bearbeiten > Drehen ist jetzt ein Untermenü: 90°, 180°, ein eingetippter Winkel oder um einen gewählten Punkt. Ein einzelnes Symbol dreht sich an Ort und Stelle. Lektion 13 nutzt es.

## 1.8.11 (RelayCAD)

- Lektion 13 ist neu: Du verdrahtest zwei Taster, einen Endschalter, einen Wahlschalter und zwei Sensoren in eine SPS-Eingangskarte. Sie ersetzt die Zeichenformen, die Lektion 22 lehrt.
- SPS-Module: Jede Versorgung (M, L+ und M, 2× L+ und M, L+) gibt es jetzt auch auf der Kanalseite, oben oder unten.

## 1.8.10 (RelayCAD)

- SPS-Module haben einen neuen Aufbau: Kanäle unten und auch L+ und M unten. Lektion 12 nutzt ihn.
- Neu: **Blöcke > Varianten verwalten** listet alle Blöcke der Bibliothek mit ihren Varianten und Vorschaubildern und filtert auf Blöcke ohne Varianten. Gewählte Varianten lassen sich umbenennen, löschen, zum Standard machen oder in andere Blöcke kopieren, mit Rückgängig. Export schreibt ein Variantenpaket (`.relayvariants`); der Import zeigt vorher, was er tut, und ersetzt keine Variante, wenn du das nicht wählst. Lektion 11 zeigt es.

## 1.8.9 (RelayCAD)

- Behoben: Das Attributfenster zeigte bei SPS-Modulen interne Kürzel (VP1_SYM) und in allen Sprachen deutsche Feldnamen. In Lektion 12 beschreibst du dort einen Kanal.
- Symbolleiste: Größe und Attributnamen des gewählten Blocks stehen hinter dem Schalter Details, zuerst zugeklappt. Lektion 31 zeigt es.

## 1.8.8 (RelayCAD)

- Die SPS-Symbole haben Aufbau-Varianten: Kanäle oben oder unten, Versorgung M, L+ und M, je zwei, nur L+ oder keine (CPU: oben oder unten). Ein Doppelklick auf das Modul wählt; Adressen und Kommentare bleiben erhalten. Lektion 12 zeigt es.
- Neue SPS-Symbole: Siemens S7-1200 CPU 1214C (Versorgung, Eingänge, Ausgänge, Analog), Digitalmodule S7-1500 und ET 200SP, Allen-Bradley 1769-IQ16, IQ32, OB16, OB32 und OF4, jeweils mit Aufbau-Varianten.

## 1.8.7 (RelayCAD)
- Neu: Blätter haben neben dem Einbauort (+) eine Funktion (=); ein Gerät, eine Klemme oder ein Kabel kann beides selbst setzen. Die Gerätefenster zeigen das volle Kennzeichen wie =A1+CAB1-K1. Querverweise, „Alle Verwendungen“, Nummerierung, Einfügen und die Projektprüfung unterscheiden Geräte nach Funktion und Ort: K1 an zwei Orten sind zwei Geräte.
- Neu: Listen (Geräte, Klemmen, Kabel, Verbindungen, Stückliste, Stecker, SPS, Etiketten, Checkliste, Prüfprotokoll), Klemmen-, Kabel- und Steckerbild, Etiketten- und Netzlisten-Export, Drahtliste, Navigator und Geräteliste schreiben das volle Kennzeichen wie =A1+CAB1-K1, wo dasselbe kurze Kennzeichen an mehreren Orten vorkommt; die Projektprüfung zeigt es in ihren Meldungen. Geräte an verschiedenen Orten werden nicht mehr in eine Zeile zusammengefasst. Das gilt auch für Projekte, die bisher nur den Einbauort der Blätter nutzen. Lektion 7 zeigt es in der Geräteliste.
- Behoben: eine noch offene Protokolldatei wird vor dem Neuanlegen geschlossen (unter Windows ließ sie sich nicht umbenennen). Drei Tests, die unter Windows fehlschlugen, laufen durch.
- Neu: Variantenblöcke für Wegeventile 2/2 und 3/2 (je Grundstellung gesperrt oder offen), 4/2, 5/2, 4/3 und 5/3 (16 Fluid power), mit Varianten für die Betätigung (Magnet, Druckluft, hydraulisch, Taster, Hebel, Rolle, Pedal, Feder) und die Mittelstellungen.
- Neu: MCP-Werkzeug und Skriptbefehl `create_block_variant` speichert gezeichnete Elemente als benannte Variante eines Blocks, mit Anschlüssen und Betriebsmittelkennzeichen.
- Behoben: Ein Block mit nur einer Variante behält deren Namen, statt nach dem Hinzufügen der nächsten „A“ zu zeigen.
- Neu: Bibliothekssymbol „Hydropumpe“ (16 Fluid power) mit 15 Varianten: konstant und verstellbar, zwei Förderrichtungen, Leckölanschluss, druckgeregelt, Load-Sensing, Pumpe-Motor, mit Elektromotor, Handpumpe, Doppelpumpe und Verdichter. Doppelklick auf die Pumpe wählt aus; die Namen folgen der Oberflächensprache.
- Neu: Variantenblöcke für Zylinder einfachwirkend und doppeltwirkend (16 Fluid power): Federrückstellung oder ausfahrende Feder, Dämpfung, durchgehende Kolbenstange, Magnetkolben, Teleskop und weitere.
- Neu: Variantenblöcke für Druckbegrenzungs-, Druckminder-, Zuschalt- und Senkbremsventile, Drossel- und Stromregelventile, Rückschlagventile (auch entsperrbar) und Drosselrückschlagventile (16 Fluid power).
- Neu: Variantenblöcke für Hydro- und Druckluftmotoren (konstant oder verstellbar, eine oder zwei Drehrichtungen), Kompressor und Vakuumpumpe (16 Fluid power).
- Neu: Variantenblöcke für Filter (Ablassarten, Verschmutzungsanzeige), Druckspeicher (Gas, Feder, Gewicht), Kühler, Vorwärmer und Aufbereitungseinheit (16 Fluid power).
- Neu: Variantenblöcke für Befehlstaster und Befehlsschalter (Pilz, Schlüssel, Drehgriff und weitere), Sensoren PNP und NPN sowie Drehstrommotoren mit Bremse, Drehgeber und Fremdlüfter.

## 1.8.6 (RelayCAD)
- Geändert: das Menü Projekt ist in Untermenüs gegliedert (Blätter, Geräte und Klemmen, Schaltschrank, Berechnungen, Export und Vergleich, Projekteinstellungen).

## 1.8.5 (RelayCAD)
- Behoben: Tutorial 11 erklärt den Basispunkt und führt nach dem Kopieren zu deinem Blatt zurück, statt ein neues zu verlangen.
- Behoben: Ein mit Zurück erreichter Tutorial-Schritt bietet Weiter an.
- Geändert: kürzere Tutorial-Namen im Hilfe-Menü.

## 1.8.4 (RelayCAD)
- Geändert: Tutorial 11 lehrt Blockvarianten statt Blätter zu duplizieren, umzubenennen und zu löschen.
- Behoben: Ein Block mit Varianten, aber ohne Attribute öffnet sich beim Doppelklick, auch eine vor der Variante gesetzte Kopie.

## 1.8.3 (RelayCAD)
- Geändert: Das Info-Fenster sagt, dass RelayCAD ein Fork von KatieCAD (© Merecete) ist.
- Neu: SVG-Export für das offene Blatt (Datei > Exportieren) und für das ganze Projekt (eine Datei je Blatt).
- Neu: Projekt > SPS-Variablen exportieren schreibt Dateien für TIA Portal, Studio 5000, TwinCAT und CODESYS.
- Neu: Projekt > Etiketten exportieren: je Etikett eine Zeile für Geräte, Klemmen, Kabel und Aderenden (Excel oder CSV).
- Neu: Befunde der Projektprüfung lassen sich ignorieren und zurückholen; die Projektdatei merkt es sich.
- Neu: Befehlszeile ohne Fenster zum Prüfen und Exportieren (python main.py --cli, installiert RelayCAD.exe --cli).
- Behoben: Mehrpolig aus Einpolig, das Schaltschranklayout und der EA-Listenimport setzen ihre Symbole auf das Blatt, nicht darunter oder daneben.
- Behoben: Das Fenster zum Kabelquerschnitt nannte die Norm der Verlustleistungsrechnung.

Übernommen aus KatieCAD 1.2.4 bis 1.2.6 (© Merecete); die Dateiformate von RelayCAD bleiben, die Blattdateien werden nicht von selbst umbenannt:
- Neu: DXF/DWG als echte Dateiformate (öffnen, speichern, Layouts und 3D-Körper), Schaltschrank-Leiste mit Kabelkanal, Firmenlogo im Schriftfeld, 15 weitere Symbole.
- Neu: Projekt > Listen exportieren (Excel, OpenDocument, CSV) ersetzt die getrennten Befehle für CSV und Excel.
- Geändert: 3D schneller (Grafikkarte), Würfel mit zwei Ringen, Zoom in 3D; Stutzen und Brechen verbessert; viele Fehlerbehebungen.
- Behoben: Die Lektionen setzten Geräte über das Blatt hinaus, wenn sie auf einem größeren Blatt gestartet wurden als dem, auf dem gezeichnet wird.
- Neu: Die Tutorials umranden auch den Menüeintrag selbst, sobald das Menü offen ist, nicht nur die Menüüberschrift.
- Behoben: verstümmelter Satz auf der ersten Karte von Lektion 10.
- Geändert: Seitenleiste und Block-Browser werden nicht mehr ausgeblendet, sondern zu einem schmalen Streifen am Rand eingeklappt, mit einem Pfeil zum Ausklappen.
- Neu: Endwinkel, Abschluss- und Trennplatten der Klemmenleisten können in der Stückliste mitgezählt werden (Projekt > Klemmenleiste aus Vorlage).
- Neu: Klemmenbild, Kabelbild und Steckerbild als gezeichnete Dokumentationsblätter.
- Neu: Verdrahtungs-Checkliste für die Werkstatt als Dokumentationsblatt und Tabellenexport.
- Neu: Schaltschrankbericht mit Kanalfüllung, Wärmebild, Bohrliste und NC-Programm (Projekt > Schaltschrankbericht).
- Neu: Bemessungshilfen für Kurzschluss/Selektivität und Sicherheitsfunktionen (ISO 13849) sowie ein Prüfprotokoll nach IEC 60364-6 in der Dokumentation.
- Neu: drei Beispielprojekte mit steigendem Schwierigkeitsgrad unter examples/projects.
- Neu: die Projektprüfung meldet nicht verbundene Anschlüsse und Leitungsenden, die eine Leitung nur berühren.

## 1.8.2 (RelayCAD)
- Neu: Hilfe > Benutzerhandbuch öffnet das Handbuch (Englisch) in einem eigenen Fenster mit Kapiteln und Suche; es führt jetzt auch die neueren Projektfunktionen auf.
- Entfernt: das Symbol Pilot lamp, fast ein Duplikat von Indicator Lamp. Zeichnungen, die es schon enthalten, behalten es.

## 1.8.1 (RelayCAD)
- Neu: Wo sich Leitungen ohne Verbindung kreuzen, wird ein kleiner Sprung gezeichnet (standardmäßig an, Menü Elektro).
- Neu: Leitungsnummern sitzen mittig in der Linie, die dort unterbrochen ist, und weichen Kreuzungen und Sprüngen entlang der Leitung aus.
- Neu: Leitungsnummern per Rechtsklick sperren und entsperren; gesperrte Nummern bleiben beim Neunummerieren und werden nicht neu vergeben.
- Behoben: Eine Leitung, die im Mittelpunkt einer Verbindung endet, ist angeschlossen, auch bei den Leitungsnummern.
- Behoben: Höhe und Winkel in den Eigenschaften sind übersetzt; eine geänderte Anzeigeeinstellung wird sofort neu gezeichnet.
- Geändert: Das Tutorial erklärt die Zahlen unter einer Spule; der Kontaktspiegel ist als Option beschrieben.
- Neu: Die Blockbrowser-Leiste hat über dem Suchfeld eine Reihe Schnellwahltasten mit den acht zuletzt oder am häufigsten platzierten Symbolen (nur auf diesem Rechner gespeichert).
- Behoben: Die Kabeltabelle für Verlegeart E enthielt die Werte für zwei belastete Leiter und bewertete Drehstromkabel 5 bis 9 % zu hoch. Mit Verlegeart E in 1.8.0 berechnete Querschnitte erneut prüfen.
- Behoben: Auch vor 1.8.0 gesetzte Sammelschienenabgänge sind ein Netz, ohne neu gesetzt zu werden.
- Behoben: Das Skriptmodul und seine Beispiele sind beim installierten Programm dabei; Lektion 45 nennt den richtigen Befehl.
- Behoben: Die beiden Skriptbeispiele zu Lektion 45 brachen mit einem Fehler ab (falsches Element nach automatischer Verdrahtung; Blatt ohne Leitungen).

## 1.8.0 (RelayCAD)
- Behoben: Die SPS-Baugruppen der Bibliothek haben ihre SPS-Attribute; SPS-Liste und E/A-Import finden sie.
- Behoben: Die drei Anschlüsse des Sammelschienenabgangs sind ein Netz. Ein bereits gezeichneter Abgang muss neu gesetzt werden.
- Behoben: Tutorial-Markierungen nahe am Fensterrand werden gezeichnet und die Karte wird platziert; der Symbolassistent zeigt die Rolle in der Oberflächensprache.
- Neu: 30 selbst gezeichnete Symbole (Phase A1 bis A3, tools/make_symbols_a.py, additiv: überschreibt nie eine vorhandene Datei): Wechsler 2-polig, Lastschalter 1- und 3-polig, Schlüssel-, Fuß- und Zugschalter (Schließer und Öffner), Füllstands- und Strömungswächter, Kompaktleistungsschalter 3- und 4-polig, Leitungsschutzschalter thermisch-magnetisch, Brandschutzschalter, Sicherungslasttrennschalter 3- und 4-polig, Hilfskontakte des Motorschutzschalters, Relaisspule, Stromstoß- und bistabiles Relais, Halbleiterrelais, Hubmagnet, Bremsspule, Schütz mit Hilfsschalterblock und Steckrelais mit Sockel. Jedes wird von tests/test_imported_symbols.py in einen Stromkreis gesetzt und durchverfolgt.
- Neu: **Makros (B1, Fenstermakro).** Bearbeiten > Als Makro speichern ... speichert die Auswahl als Datei, Bearbeiten > Makro einfügen ... setzt sie wie Einfügen ein; Geräte werden umnummeriert (K1 -> K2). Ordner für den Benutzer und für das Projekt. Seitenmakros, Varianten und Makroprojekte folgen.
- Neu: **Projektprüfung für Netze (D1, erste zwei Regeln).** Ein Netz, das verschiedene Potentiale verbindet (L1 und N, +24V und 0V; Potentiale sind Querverweis-Pfeile mit Potentialnamen), und mehrere Ausgänge (SPS-Ausgänge Q0.0, Sensor-Ausgang OUT) an einem Netz werden als Fehler gemeldet. Die Regeln lassen sich in pruefe(netz_regeln=...) abschalten; ein Schalter im Prüfdialog und Spannungswerte je Gerät folgen mit C1 und C3.
- Neu: **PDF mit Lesezeichen und Querverweis-Links (B10).** Das Projekt-PDF hat ein Lesezeichen je Blatt, und jeder Querverweis-Pfeil springt per Klick auf das Blatt mit dem Gegenstück. 
- Neu: **Nennwerte im Bauteilkatalog (C1).** Der Katalog kennt je Typ Spannung, Strom, Leistung, Verlustleistung und Maße (Eingabe wie auf dem Bauteil: 0,75 kW, 500 mA). Die Stückliste zeigt Spannung, Strom und Leistung. Der Knopf "Standardteile ergänzen" fügt einen kleinen Katalog allgemeiner Teile hinzu (Schutzschalter, Schütze, Netzteil, SPS-Module, Motoren ...), damit die Berechnungen auf den Tutorial-Projekten laufen; vorhandene Einträge werden nie geändert. Die Werte sind typisch, kein Datenblatt.
- Neu: **Kabelquerschnitt und Spannungsfall (D2)** und **Verlustleistung und Schrankgröße (D3)**. Projekt > Kabelquerschnitt berechnen: aus Strom, Länge, Spannung, Verlegeart (B1, C, E), Umgebungstemperatur und Bündelung den kleinsten Querschnitt, der den Strom trägt und den Spannungsfall unter 5 % hält. Projekt > Verlustleistung und Schrank prüfen: summiert die Verlustleistung aus dem Bauteilkatalog (C1) und nennt den kleinsten Schrank der Liste, der ohne Kühlung auskommt (vereinfachtes Verfahren nach IEC/TR 60890). Beide sagen auf dem Bildschirm, dass sie eine Auslegungshilfe und keine zertifizierte Berechnung sind. **Die Tabellen in relaycad/electrical/kabel_tabellen.json sind nach den veröffentlichten Werten eingetragen und müssen vor dem Einsatz gegen die Norm geprüft werden.**
- Neu: **Schnappschüsse (C2, Versionsverwaltung).** Projekt > Schnappschüsse: den Stand des Projekts unter einem Namen sichern (mit Autor und Beschreibung), zwei Stände oder einen Stand und das Projekt jetzt Blatt für Blatt vergleichen (neue und entfernte Blätter; neue, entfernte und geänderte Elemente, Geräte werden über ihre Bezeichnung zugeordnet) und einen Stand zurückholen. Vor dem Zurückholen wird der jetzige Stand automatisch gesichert, das Zurückholen lässt sich also selbst rückgängig machen. Die Dateien liegen im Projektordner unter schnappschuesse/. Die Revisionsliste im Schriftfeld und Revisionswolken folgen.
- Neu: Skript-Schnittstelle für Stapelarbeiten: `python -m relaycad.script_api skript.py` steuert das offene Fenster über die Automatisierungs-Brücke (`rc.draw_line(...)`, `rc.fuer_jedes_blatt(...)`). Beispiele in `examples/scripts/`, Anleitung in `docs/SCRIPTING.md`.
- Neu: Vorplanung (Projekt > Vorplanung): Tabelle der geplanten Betriebsmittel mit Status offen/gezeichnet, CSV-Import und -Export, "Platzieren" startet das Einfügen des Symbols. Die Projektprüfung meldet geplante, aber nicht gezeichnete Betriebsmittel (Warnung) und gezeichnete, aber nicht geplante (Hinweis).
- Neu: Projekttexte übersetzen (Projekt > Texte übersetzen): alle freien Texte in einer Tabelle mit einer Spalte je Sprache, CSV-Import/-Export und eine PDF-Sprache fürs Projekt. Die Zeichnung bleibt unverändert; nur der Projekt-PDF-Druck verwendet die Übersetzung (Texte im Layout und Attribute noch nicht).
- Neu: I/O-Liste importieren (Projekt > I/O-Liste importieren): CSV oder Excel (.xlsx) mit Adresse, Symbol und Kommentar. Vorhandene SPS-Baugruppen des Blatts erhalten Symbol und Kommentar (nur geänderte Kanäle werden angefasst, ein zweiter Import ändert nichts), für Kanäle ohne Baugruppe legt RelayCAD passende Baugruppen aus der Bibliothek an. Die SPS-Liste liest die Werte.
- Neu: Klemmenleiste aus Vorlage (Projekt > Klemmenleiste aus Vorlage): eingebaute Vorlagen (Netz, 24 V, Motorabgang ...), eigene Vorlagen aus einer Auswahl, Reserveklemmen (Typ RES) und Nummerierung. Gestapelte Klemmen sind noch offen.
- Neu: Funktionsklassen für Symbole (Spule, Kontakt, Schalter, Schutzgerät, Motor, Last, Melder, Versorgung, Antrieb, SPS, Klemme, Steckverbinder, Sensor ...), aus dem Namen und der Bibliotheksgruppe abgeleitet; das Blattattribut FUNKTION überschreibt sie. Neue Netzregel in der Projektprüfung: Motor, Antrieb oder Last ohne Schutzeinrichtung im Abgang (Warnung; Wege über Querverweise werden nicht beurteilt).
- Neu: Die Netzregeln der Projektprüfung lassen sich im Prüfdialog einzeln ein- und ausschalten.
- Neu: Mehrpolig aus einpolig (Projekt > Mehrpolig aus einpolig erzeugen): aus den einpoligen Symbolen des Blatts (Leitungsschutz, Sicherung, Motorschutz, Motor ...) entsteht auf einem neuen Blatt der mehrpolige Leistungskreis je Abgang, mit denselben Betriebsmittelnamen und Werten, polweise verdrahtet. Abgänge mit unterschiedlicher Polzahl werden gemeldet und nicht verdrahtet.
- Neu: Projekt-Navigator (Projekt > Navigator): Betriebsmittel, Klemmen, Kabel und Stecker des ganzen Projekts in einer durchsuchbaren Liste; Doppelklick springt zum Symbol.
- Neu: Systeme und Konfigurationen (Projekt > Systeme, Projekt > Konfigurationen). Ein Blatt lässt sich als wiederverwendbares System mit Parametern speichern (Platzhalter wie {N} oder {POWER} in Texten und Gerätefeldern) und mit eigenen Werten wieder einfügen. Optionen, Blatt-Zuordnung und benannte Konfigurationen: Beim PDF-Druck des Projekts bleiben die Blätter ausgeschalteter Optionen weg. Die CSV- und Excel-Listenexporte folgen der aktiven Konfiguration ebenfalls; der DXF/DWG-Export des Projekts ebenfalls.
- Neu: Schaltschrank-Layout aus dem Schaltplan (Projekt > Schaltschrank-Layout erzeugen): für jedes Betriebsmittel (Schütz, Schutzschalter, Netzteil, Umrichter, SPS-Baugruppe, Klemmleiste ...) wird ein Fußabdruck auf einem Gestellblatt gesetzt, mit dem Gerätenamen im Feld DEV. Der Fußabdruck kommt aus der neuen Spalte "Fußabdruck" im Bauteilkatalog, sonst aus einer Standardzuordnung. Beim erneuten Aufruf kommen neue Geräte dazu, verschobene bleiben, entfernte werden gemeldet. Die Platzierung ist noch einfach (Reihen von links nach rechts); die automatische Anordnung auf der Montageplatte (E2) fehlt noch.
- Neu: Automatische Anordnung auf der Montageplatte (Projekt > Layout auf Montageplatte anordnen): Fußabdrücke Schiene für Schiene, 40 mm Kanal zwischen den Schienen, 20 Prozent jeder Schiene frei, Geräte eines Schaltplanblatts zusammen; was nicht passt, wird gemeldet. Ein Rückgängig-Schritt für die ganze Anordnung.
- Neu: Drahtliste mit Längen und Kabelbaum (Projekt > Drahtliste mit Längen): jeder Draht des Schaltplans mit Farbe (PE grün-gelb, N/0 V blau, +24 V rot, sonst schwarz), Querschnitt und geschätzter Länge aus den Fußabdrücken des Gestellblatts (Abstand der Gerätemitten plus 100 mm Reserve je Ende), dazu die Bündel je Gerätepaar; CSV-Export. Die Länge ist eine Schätzung, keine geführte Strecke in Kanälen.
- Neu: Herstellerkatalog (CSV oder JSON mit Typ, Hersteller, Bestellnummer, Beschreibung, Kennwerten, Fußabdruck und Symbol): Import im Bauteilkatalog ("Katalogdatei importieren"; vorhandene Teile bleiben unverändert) und Projekt > Katalogteil für Auswahl: ein passendes Teil wählen, Typ und Hersteller kommen in die Gerätemaske. Neue Spalten Fußabdruck und Symbol im Bauteilkatalog.
- Neu: Neutrale Netzliste (Projekt > Netzliste exportieren (XML), Projekt > Mit Netzliste vergleichen): Betriebsmittel mit Anschlüssen, Klemmleisten und Netze als dokumentiertes XML; der Vergleich zeigt, was zwischen Projekt und Datei abweicht (Geräte, Anschlüsse, Klemmen, Netze). Ein echtes Fremdformat mit Rundlauftest gegen eine Beispieldatei fehlt noch.
- Neu: Blattsperren für Teamarbeit (Projekt > Blattsperren): wer ein Blatt bearbeitet, sperrt es (Sperrdatei im Projektordner, Name, Rechner, Zeit; nach 12 Stunden gilt sie als veraltet). Dazu Projekt > Blatt mit Kopie vergleichen: zeigt, was eine andere Kopie des Blatts hinzugefügt, entfernt oder geändert hat. Die Sperren sind Hinweise, keine harte Sperre,; beim Öffnen eines von einem Kollegen gesperrten Blatts erscheint ein Hinweis in der Statuszeile; Echtzeit-Mehrbenutzerbearbeitung ist nicht enthalten.
- Neu: Projektprüfung Regel 3 (Spannung): warnt, wenn ein Gerät, dessen Bauteilkatalog-Eintrag eine Nennspannung hat, an einem Potential mit anderer Spannung hängt (z. B. 230-V-Spule an +24V, oder AC/DC vertauscht). Netzphasen L1/L2/L3 werden nicht beurteilt, weil die Anlagenspannung unbekannt ist.
- Neu: Projektprüfung Regel 5 (Spule und Kontakt): warnt bei einem Kontakt ohne Spule/Antriebsgerät gleicher Kennzeichnung (am selben Einbauort, auch über Blätter hinweg) und bei einer Relaisspule ohne Kontakt. Betriebsmittel ohne nummerierte Kennzeichnung (z. B. "-K") werden nicht beurteilt. Alle Netzregeln lassen sich im Prüfdialog einzeln schalten.
- Neu: Lektion 32 "Die Regelprüfung" (Hilfe > Tutorials > Daten und Prüfungen) zu den Netzregeln der Projektprüfung.
- Neu: Mehrstockklemmen: Projekt > Gewählte Klemmen stapeln macht gewählte Klemmen zu den Ebenen einer Klemme (gleiche Leiste und Nummer, Ebene E2, E3 ... im Kasten markiert). Die Projektprüfung meldet dieselbe Nummer auf verschiedenen Ebenen nicht als doppelt; die Klemmenliste führt die Ebene als "3 (E2)". Die Ebene wird in der Datei gespeichert.
- Neu: Revisionswolke: Projekt > Revisionswolke um die Auswahl zeichnet eine Wolke um die gewählten Elemente und ein Dreieck mit dem letzten Index der Revisionstabelle (Projekteigenschaften).
- Neu: **Fluidtechnik** (Ordner 16 Fluid power, 33 Symbole nach ISO 1219-1, nur IEC): Druckluft- und Hydraulikquellen, Filter, Druckregler, Wartungseinheit, Tank, Entlüftung, Verdichter, Hydropumpen, Hydro- und Druckluftmotor, Zylinder (einfach-, doppeltwirkend, gedämpft), Schwenkantrieb, 2/2-, 3/2-, 4/2-, 5/2- und 5/3-Wegeventile mit Magnet, Feder, Taster oder Rolle, Rückschlag-, Drossel-, Wechsel-, Zweidruck- und Druckbegrenzungsventil, Manometer. Die Funktionsklasse "fluid" nimmt sie aus den elektrischen Regeln der Projektprüfung heraus; Ventilspulen (Y...) gelten nicht mehr als Relaisspulen ohne Kontakt. Noch keine eigene Netzart.
- Neu: Lektion 33 "Ein Druckluft-Stromkreis" (Hilfe > Tutorials > Fluidtechnik).
- Neu: **Symbol-Assistent** (Blöcke > Symbol-Assistent): Anschlussnamen je Seite eingeben, der Assistent setzt die Anschlüsse aufs 2,5-mm-Raster (mit Anschlusslinie, nach außen gerichtet) und fügt die Geräte-Maske hinzu, entweder um eine gewählte Zeichnung oder als neues Rechteck-Gerät; danach läuft der normale Ablauf "Block/Gerät erzeugen". Dazu Lektion 34 "Ein eigenes Symbol mit dem Assistenten".
- Neu: Lektionen 35 bis 44 (Hilfe > Tutorials): E/A-Liste, einpolig zu mehrpolig, Vorplanung, Systeme und Konfigurationen, Kenndaten/Schnappschüsse/Revisionen, Kabel und Wärmelast, Klemmenleisten, Schaltschrank, Sprachen, Kataloge/Austausch/Teamarbeit. Sie führen durch die Menüs und erklären die Schritte; sie prüfen noch nicht, was du getan hast. Eine Lektion zum Skripting fehlt (siehe docs/SCRIPTING.md).
- Neu: Steckverbinder in Teilen: Ein Steckverbinder (X...) darf auf mehreren Blättern gezeichnet werden, solange jedes Teil andere Anschlüsse zeigt; die Projektprüfung meldet ihn dann nicht mehr als doppelt. Die Steckerübersicht fasst die Teile unter einer Kennzeichnung zusammen.
- Neu: Netzliste exportieren (Projekt-Menü) schreibt auf Wunsch (Dateityp .net) das KiCad-Netzlistenformat, ein offenes Textformat mit Geräten, Pins und Netzen.
- Neu: In der Blattliste zeigt ein Schloss, dass ein Kollege das Blatt gesperrt hat.
- Neu: Fluid-Netze: Eine Leitung, an der nur Fluidtechnik-Symbole hängen, ist ein Fluid-Netz (Luft- oder Ölleitung) und bekommt keine Drahtnummer. Das Inhaltsverzeichnis im Projekt-PDF ist anklickbar (jede Zeile springt auf ihr Blatt), und der DXF/DWG-Export des Projekts folgt der aktiven Konfiguration. Lektion 45 zu Skripten.
- Neu: Tutorial-Reihe 3 (neue Funktionen): Lektion 30 (die neuen Symbole) und Lektion 31 (Makros), Hilfe > Tutorials: neue Funktionen.

## 1.7.36 (RelayCAD)
- Neu: 42 Symbole aus der QElectroTech-Elementsammlung (CC BY 3.0) und Schematico (MIT), jedes in symbols/THIRD_PARTY_SYMBOLS.md genannt: Transistoren, Thyristor, Triac, MOSFET, IGBT, Fotodiode, Potentiometer, Heizelement, Strom- und Spannungswandler, DC-DC-Wandler, Wechselrichter, Energiezähler, Betriebsstunden-, Frequenz- und Leistungsmesser, 4-poliger Schutzschalter und Schalter, Sicherungs-Trennschalter, Generatoren, ein Motor mit 6 Klemmen, Thermostate, Thermoelement, Hupe, Klingel, Ventilantrieb, Meldeleuchte, Summer, Potentialausgleich, Schutzerde, Sammelschienenabgriff und Steckverbinder. Jedes wurde vor dem Aufnehmen in einen Stromkreis gezeichnet und durchverfolgt.

## 1.7.35 (RelayCAD)
- Neu: fünf Symbole im Ordner Kontakte: Schließer und Öffner mit Anzugs- und mit Abfallverzögerung sowie ein Taster mit einem Schließer und einem Öffner. Sie wurden aus der QElectroTech-Elementsammlung (CC BY 3.0) umgewandelt und in symbols/THIRD_PARTY_SYMBOLS.md genannt.
- Behoben: "Alle Verwendungen anzeigen..." hat jetzt spanische und französische Texte.
- Doku: Dokument zu den Recherchequellen und Importwerkzeuge für Symbole aus anderen Projekten (tools/import_elmt.py, tools/import_schematico.py).

## 1.7.34 (RelayCAD)
- Neu: eine zweite Tutorial-Reihe, die CAD-Werkzeuge (Lektionen 21 bis 29), für Funktionen, die im Programm waren, aber in keiner Lektion: Zeichen- und Bearbeitungswerkzeuge, Ebenen, Blöcke und Attribute, eigenes Symbol mit Anschlüssen und Gerätemaske, einpolige Darstellung, Funktionstexte, Klemmenbrücken und PE, Import und Export mit automatischem Speichern und Sicherung, Schriftkopf-Vorlagen, Installation und Grundriss und die Brücke zu KI-Assistenten. Hilfe > Tutorials: CAD-Werkzeuge.
- Doku: Der Funktionsplan beschreibt eine dritte Reihe für die noch zu bauenden Funktionen.

## 1.7.33 (RelayCAD)
- Geändert: Die Lektionen 8 bis 11 nutzen mehr vom Programm. Stern-Dreieck kopiert das Schütz mit Präzise kopieren, benennt die Kopien um, ändert die Zeit mit Suchen und Ersetzen und startet die Projektprüfung. Sanftstarter und Umrichter ändern ein Gerät in der Eigenschaftenpalette, nutzen Querverweise und nummerieren die Leitungen. Der Motorschutz fügt den Abgang aus Lektion 7 ein. Die SPS-Lektion verschiebt einen Adressblock mit Suchen und Ersetzen und nutzt die Projektprüfung.

## 1.7.32 (RelayCAD)
- Geändert: Lektion 3 lässt dich jetzt die Befehlszeile benutzen: eine Linie mit L und @50,0 tippen, ein Rechteck mit REC, mit U zurücknehmen und dann mit F1 die vollständige Befehlsliste öffnen.

## 1.7.31 (RelayCAD)
- Neu: **Lektion 17, der Schaltschrank in 3D** (Schrank aus dem Aufbau bemessen, mit dem Schrankwerkzeug bauen, Platte, Tiefe und Sockel in 3D prüfen) und **Lektion 18, Kanäle und Layoutblatt** (Kabelkanäle zeichnen und verbinden, die Platte im Maßstab 1:5 auf ein Layoutblatt setzen).
- Geändert: Die Reihe ist kürzer und straffer, 18 Lektionen (3 bis 20). Sanftstarter und Umrichter sind eine Lektion (9), digitale Ein- und Ausgänge eine (12), Klemmen und Kabel eine (15). Spätere Lektionen wurden neu nummeriert; die Stückliste ist jetzt Lektion 19 und der Projektabschluss Lektion 20.

## 1.7.30 (RelayCAD)
- Neu: **Lektion 20, Bauteile und Stückliste**: zwei gleiche Motoren teilen einen Typ, der Bauteilkatalog hält Hersteller und Bestellnummer einmal, die Stückliste zählt sie (Menge 2). Excel- und CSV-Export für den Einkauf.
- Geändert: Lektion 19 (Schrankaufbau) verknüpft die Grundrisse mit den Gerätenamen der Stromlaufpläne. Die Abschlusslektion ist jetzt Lektion 21.

## 1.7.29 (RelayCAD)
- Geändert: **Die Tutorial-Reihe ist ein durchgehendes Projekt.** Die Lektionen 4 bis 19 beginnen nicht mehr mit einer leeren Zeichnung: Jede ergänzt das Projekt aus Lektion 3 um ein Blatt (ein leeres Blatt wird weiterverwendet, sonst legst du eines mit + an).
- Geändert: **Lektion 6 heißt jetzt "Zweiter Motor"**: den Start/Stopp-Kreis auf ein neues Blatt kopieren, die Geräte nummerieren sich selbst um, einen Typ eintragen und ein Zeitrelais ergänzen, dessen Kontakt auf eine Spule auf einem anderen Blatt zeigt.
- Geändert: **Lektion 7** dupliziert das Schütz mit Strg+D, erklärt den Kontaktspiegel unter einer Spule (RelayCAD zeichnet ihn, nichts zu setzen oder zu löschen) und ergänzt Leitungsnummern und Projektprüfung.
- Geändert: Lektion 5 erklärt den Kontaktspiegel, sobald er zum ersten Mal erscheint.

## 1.7.28 (RelayCAD)
- Fix: Die Tutorial-Karte lässt sich bei geöffnetem Geräte-Dialog verschieben und hält Abstand zum Dialog.

## 1.7.27 (RelayCAD)
- Neu: Ein kleiner Knopf unten rechts klappt Status- und Ansichtsleiste ein und aus (wird gemerkt).

## 1.7.26 (RelayCAD)
- Fix: Die Tutorials 3 bis 20 setzen die Geräte auf Blättern über A4 weiter oben.

## 1.7.25 (RelayCAD)
- Fix: In der Befehlszeile ist `150,80` nach dem ersten Punkt eine Position (wurde als Länge 150,80 gelesen). Dezimalstellen mit Punkt.
- Fix: Tutorial 5 baut die Schaltung oben auf dem Blatt auf; die Hinweise beim Platzieren nennen die Felder wie der Dialog.

## 1.7.24 (RelayCAD)
- Neu: **Hilfe > Befehlszeile verwenden** öffnet eine kurze Anleitung; die Karte zur Befehlszeile in Tutorial 3 verweist auf F1.

## 1.7.23 (RelayCAD)
- Neu: Link zum GitHub-Projekt unten rechts im Fenster.

## 1.7.22 (RelayCAD)
- Fix: Der Attribut-Dialog eines Geräts zeigt volle Feldnamen (Gerätekennzeichen, Hersteller, Typ, Leistung) statt IND, MAN, TYP, PER.

## 1.7.21 (RelayCAD)
- Geändert: **die Tutorials folgen den Arbeitsbereich-Reitern.** Tutorial 1 erklärt die Reiterleiste (Menüs, Werkzeugleisten und Seitenleisten folgen dem Reiter) und bittet um den Reiter Schaltplan; Tutorial 2 und die Lektionen 3 bis 19 tun dasselbe, bevor sie das Menü Elektro, die Elektro-Werkzeuge oder die Symbolleiste nutzen. Der gelbe Ring findet den Auswahl-Pfeil in jedem Reiter, die Symbolleiste nur dort, wo sie angezeigt wird, und das Menü Einfügen, wenn der Rahmen-Knopf in keiner Werkzeugleiste liegt. Lektion 19 sagt, welcher Reiter das Menü 3D und das Kanal-Werkzeug enthält.

## 1.7.20 (RelayCAD)
- Neu: die Arbeitsbereich-Reiter steuern jetzt das ganze Fenster. **Menüs folgen dem Reiter**: Elektro nur im Reiter Elektro, 3D nur im Reiter 3D, die Bau-Einträge des Menüs Einfügen nur im Reiter Bau, Blöcke in 2D und Elektro; Datei, Projekt, Bearbeiten, Ansicht, Format, Einstellungen und Hilfe sind immer da. Der **Reiter 3D öffnet die 3D-Ansicht**, beim Verlassen kehrt das Blatt zurück (und das Umschalten der 3D-Ansicht von Hand wählt den Reiter). Die **Blockleiste** erscheint in 2D und Elektro und ist in Bau und 3D geschlossen; die gewählte Seite bleibt gemerkt.
- Geändert: die untere Statusleiste behält OSNAP, SNAP, ORTHO und RASTER. Punktraster, Linienstärken, Rasterweite und Fangweite sind ins Menü Format gewandert (EPLAN-Stil; Klassisch behält sie).
- Tutorial 3 entsprechend angepasst.

## 1.7.19 (RelayCAD)
- Neu: **Menü Format** (zwischen Elektro und 3D) in der Oberfläche im EPLAN-Stil. Ebenen, aktive Ebene, Linientyp, Linienstärke, Farbe, Einheit, Maßstab und Zoom sind aus den beiden Werkzeugzeilen dorthin gewandert, die Zeilen entfallen. Optionen des aktuellen Werkzeugs (Kreis, Text, Bemaßung ...) erscheinen weiter unter den Leisten. Die klassische Oberfläche behält ihre Zeilen.

## 1.7.18 (RelayCAD)
- Neu: **Arbeitsbereich-Reiter** über den Werkzeugleisten (EPLAN-Stil): *2D-Zeichnung*, *Schaltplan*, *Gebäude*, *3D* und *Alle*. Jeder Reiter zeigt nur seine eigene Leiste, der Bildschirm ist nicht mehr voller Schaltflächen. Der Auswahlpfeil ist auf jeder Leiste. Der Reiter wird gemerkt, die Wahl eines Werkzeugs im Menü oder in einem Tutorial wechselt zum passenden Reiter, *Alle* zeigt das alte Layout mit allen Leisten. Die klassische Oberfläche bleibt unverändert.

## 1.7.17 (RelayCAD)
- Neu: **Eingefügte und duplizierte Geräte werden automatisch nummeriert.** Wird ein Stromkreis mit Q1, K1 und M1 kopiert, heißt die Kopie Q2, K2 und M2 (nächste freie Nummer im ganzen Projekt). Kontakte folgen ihrer Spule. Ein einzelner Kontakt neben seiner Spule behält sein Kennzeichen, Kennzeichen ohne Nummer (-K) übernimmt weiterhin „Geräte automatisch nummerieren“. Die Statuszeile zeigt, was umnummeriert wurde.

## 1.7.16 (RelayCAD)
- Korrektur: **Das Werkzeug Freie Leitung setzt die Verbindung jetzt selbst**, wenn eine Leitung auf einer anderen Leitung endet (zum Beispiel ein Abgang von einer Sammelschiene): Die Sammelschiene wird dort geteilt und eine T-Verbindung mit Punkt gesetzt. Ein Punkt knapp neben der Leitung wird auf sie gelegt.
- Korrektur: **Die Pfeiltasten bewegten das gewählte Bauteil nicht**, wenn die Befehlszeile unten noch den Tastaturfokus hatte (passiert nach Zeichnen oder Einfügen). Sie bewegen es jetzt, solange in der Befehlszeile nichts getippt ist.

## 1.7.15 (RelayCAD)
- Neu: **Werkzeug Freie Leitung** (Elektro-Leiste und Menü). Zeichnet Leitungen von Hand, Punkt für Punkt, am Raster, ohne dass Anschlusspunkte nötig sind. Jeder Klick fügt eine gerade Leitung vom vorigen Punkt an; ESC beendet den Linienzug. Mit Ortho nur waagerecht/senkrecht.

## 1.7.14 (RelayCAD)
- Korrektur: **Leitungsecken waren bei kleinem Versatz zu groß.** Sind die Pins weniger als 5 mm versetzt, verwendet das Werkzeug Leitung jetzt kürzere Eckarme, sodass die Ecken nicht mehr über die Leitungen hinausragen.

## 1.7.13 (RelayCAD)
- Korrektur: **Das Werkzeug Leitung zeichnete noch eine Diagonale, wenn die Pins nur wenige mm versetzt waren** (zum Beispiel Pin 4 und N, 2 bis 3 mm auseinander). Jeder Versatz über 0,5 mm wird jetzt rechtwinklig verlegt; bei Versatz unter 5 mm überlappen sich die beiden Eckarme etwas. Pins innerhalb von 0,5 mm bekommen eine gerade Leitung.

## 1.7.12 (RelayCAD)
- Neu: **Objekte mit gedrückter Maustaste verschieben.** Auf ein Objekt drücken und ziehen: Ein nicht gewähltes Objekt bewegt sich allein, bei einem gewählten Objekt die ganze Auswahl. Es folgt dem Rasterfang und Ortho. Ein Klick ohne Ziehen wählt wie bisher aus oder ab; Ziehen aus dem leeren Bereich zieht weiter das Auswahlfenster auf, und Griffe bearbeiten weiter.
- Neu: **Pfeiltasten verschieben die Auswahl**: ein Fangschritt pro Druck (1 mm bei ausgeschaltetem Rasterfang), Umschalt = fünf Schritte, Strg = 1 mm. Nicht beim Tippen in einem Feld oder mit aktivem Zeichenwerkzeug. Jeder Druck ist ein Rückgängig-Schritt.
- Änderung: **Das Werkzeug Leitung verlegt Leitungen rechtwinklig.** Zwei Pins anklicken, und die Leitung wird waagerecht und senkrecht gezeichnet (runter, quer auf einer Rasterlinie, runter; bei wenig Platz als L; gerade, wenn die Pins fluchten) mit Eckverbindungen, sodass jedes Teilstück als verbunden zählt. Die Vorschau zeigt den Verlauf. In den Tutorials zählt eine verlegte Leitung als eine Leitung.

## 1.7.11 (RelayCAD)
- Neu: **Suchfeld im Blockbrowser** (angedockte Leiste und Dialog). „Sich“ eintippen listet alle Blöcke aus allen Ordnern, deren Name oder Ordner den Text enthält; ein Klick auf einen Ordner beendet die Suche.
- Korrektur: **Das Werkzeug Leitung hatte keinen Knopf und keinen Menüeintrag**, die Tutorials konnten es deshalb nicht zeigen. Es ist jetzt das zweite Symbol der Elektro-Leiste und unter Elektro > Leitung ziehen; der Tutorial-Ring hebt es hervor.
- Korrektur: **Doppelt aufgelistete Blöcke** (derselbe Block als .relayblock und .katieblock nach einem Update). Jeder Block erscheint nur einmal, und der Installer ersetzt die Symbolbibliothek jetzt vollständig.
- Die Dialoge für Geräte und Klemmen zeigen ausgeschriebene Feldnamen statt Abkürzungen (Gerätekennzeichen, Hersteller, Typ, Leistung ...).

## 1.7.10 (RelayCAD)
- Änderung: Die Dialoge für Geräte und Klemmen zeigen ausgeschriebene Feldnamen statt Abkürzungen: Gerätekennzeichen, Hersteller, Typ, Leistung, Klemmennummer, Kabelkennung (auch auf Englisch, Spanisch und Französisch). Gespeicherte Daten und Berichte bleiben unverändert. Die Tutorial-Texte passen dazu.

## 1.7.9 (RelayCAD)
- Korrektur: **Schriftkopf-Werte bleiben in ihrer Zelle.** Ein Wert wie das Datum wird jetzt auch in Vorlagen ohne senkrechte Linie zwischen zwei Feldern passend verkleinert (das nächste Feld in derselben Zeile beendet die Zelle), und die Breite wird mit der tatsächlich verwendeten Schrift gemessen.
- Der Bereich „Seite einrichten“ in den Blatteigenschaften ist aufgeräumter: ausgerichtete Zeilen, gleich breite Knöpfe, kein hellgrauer Rahmen.
- Korrektur: Tutorial 3, Schritt „Zweites Blatt hinzufügen“, ist jetzt erledigt, sobald das Projekt zwei Zeichnungsblätter hat, auch wenn das Blatt schon früher angelegt wurde.

## 1.7.8 (RelayCAD)
- Änderung (EPLAN-Stil): **Die Werkzeugleiste ist aufgeräumter.** Blattgröße, Blattansicht, Rahmen + Schriftkopf, Blatt leeren sowie Hintergrund- und Rasterfarbe sind in die Blatteigenschaften (F2, Bereich „Seite einrichten“) gewandert, weil man sie nur einmal pro Blatt einstellt. Ohne Projekt öffnet F2 nur das Einrichten der Seite. Der klassische Stil behält sie in der Werkzeugleiste.
- Tutorial 3 erklärt jetzt auch die Leisten unten (Koordinaten, OSNAP, SNAP, ORTHO, RASTER, PUNKTE, LWT, Raster- und Fangabstand, Befehlszeile).

## 1.7.7 (RelayCAD)
- Änderung: **Tutorial 3 überarbeitet.** Es erklärt jetzt den Bildschirm (Blattliste, Seite und Layout1), benennt und typisiert das erste Blatt, füllt die Anlagendaten, fügt Rahmen und Schriftkopf ein, legt ein zweites Blatt an, das sie erbt, setzt das Koordinatenraster auf das Schaltplanblatt und stellt den Geräte-Navigator vor. Jeder Schritt hat einen Überspringen-Knopf.
- Die Prüfung „leeres Blatt“ in Lektion 4 ignoriert ein kopiertes Koordinatenraster.

## 1.7.6 (RelayCAD)
- Neu: **Oberflächenstil** (Einstellungen > Oberflächenstil). Standard ist der **EPLAN-Stil**; **Klassisch** bringt jederzeit die ursprüngliche Oberfläche zurück, ohne Neustart. In keinem Stil wird etwas entfernt; der Stil bestimmt nur, was die Oberfläche zeigt.
- Neu (EPLAN-Stil): **Geräte-Navigator** unter der Blattliste. Er listet die Geräte des geöffneten Blatts (Kennzeichen und Typ, sortiert K1, K2, K10 ...); Doppelklick wählt ein Gerät aus und zentriert es in der Zeichnung.
- Neu (EPLAN-Stil): **Blattarten bewirken jetzt etwas.** „Gestellansicht“ in den Blatteigenschaften setzt Raster und Fang auf 10 mm; „Schaltplan“ und „Übersicht“ nutzen 5 mm. Ein neues Blatt übernimmt das Koordinatenraster nur von einem Schaltplanblatt (Rahmen und Schriftkopf immer).
- Der klassische Stil blendet die Spalte Art, die Ortskopfzeilen, den Geräte-Navigator und den Hinweis neben den Ansichtsknöpfen aus und nennt die Ansicht wieder „Modell“; neue Blätter beginnen leer wie zuvor.
- Makros: Ein eigenes Makro-Feature wurde nicht ergänzt. Die Blöcke von RelayCAD (Menü Blöcke: Block/Gerät als Datei speichern, wieder laden, Symbolordner) sind das, was EPLANs Fenstermakros am nächsten kommt.

## 1.7.5 (RelayCAD)
- Änderung: **Ein Blatt ist eine Seite, wie in EPLAN.** Der Ansichtsknopf „Modell“ heißt jetzt **Seite**, und der Hinweis sagt, dass Layout eine fortgeschrittene, optionale Druckseite ist. Es wurde nichts entfernt.
- Neu: **Ein neues Blatt beginnt mit Rahmen, Schriftkopf und Koordinatenraster des aktuellen Blatts** (nicht, wenn dieses ein Berichtsblatt ist).
- Neu: **Rahmen + Schriftkopf** lässt sich jetzt auch in der Seitenansicht einfügen (Einfügen-Menü und Knopf in der Seiten-Werkzeugleiste), nicht nur im Layout.
- Neu: Die Blattliste zeigt eine Kopfzeile, wo sich der **Einbauort** ändert, also eine Gruppierung nach Anlagenort. Die Blattreihenfolge bleibt unverändert.
- Tutorial 3 verwendet die neuen Namen.

## 1.7.4 (RelayCAD)
- Änderung: **Jedes Blatt ist eine Seite in der gewählten Größe.** Die Blattansicht ist jetzt für alle Blätter an, auch für ältere, die noch das endlose Raster zeigten; unter Ansicht lässt sie sich ausschalten (die Wahl wird je Blatt gemerkt). Liegen beim Öffnen eines älteren Blatts Objekte außerhalb der Seite, nennt die Statusleiste die Anzahl, denn diese werden nicht vollständig gedruckt.
- Neu: Die Blattliste hat eine Spalte **Art** mit der in den Blatteigenschaften gewählten Blattart (nur eine Beschriftung).
- Neu: Ein Hinweis neben den Knöpfen Modell / Layout1 sagt, was die beiden Ansichten sind.
- Änderung: Tutorial 3 beginnt mit „So ist RelayCAD aufgebaut“ (Projekt, Blätter, Modell, optionales Layout), erklärt das Koordinatenraster einfach und sagt, was die Blattart ist.
- Korrektur: „Projekt drucken“ überspringt leere Zeichnungsblätter wieder (und meldet sie), auch in der Blattansicht.

## 1.7.3 (RelayCAD)
- Neu: **Die Tutorial-Karte lässt sich verschieben.** Am Text ziehen, dann bleibt sie bis zum Ende der Tour dort. Bei geöffnetem Menü hält sie außerdem Abstand dazu.
- Korrektur: Die Tutorial-Schritte „Erstes Blatt benennen“ (Tutorial 2 und PLC-Serie) und „Anlagendaten eintragen“ gehen jetzt von selbst weiter, wenn das Blatt schon so heißt bzw. Anlage und Kunde schon eingetragen sind. Vorher wartete der Schritt auf eine Änderung, die nicht mehr möglich war.

## 1.7.2 (RelayCAD)
- Neu: **Zurück-Knopf in den Tutorials.** Jede Schrittkarte hat einen Zurück-Knopf zum vorherigen Schritt (der Schritt wartet dann auf Weiter, statt von selbst weiterzugehen).
- Korrektur: Die Tutorial-Karte verdeckt ein geöffnetes Menü nicht mehr. Sie rückt rechts neben das Menü, sodass die Einträge klickbar bleiben (z. B. Projekt > Projekteigenschaften).

## 1.7.1 (RelayCAD)
- Korrektur: **Schriftfeld-Texte passen in ihr Feld.** Ein langer Wert (Name, Titel, Blattname) wird automatisch verkleinert und läuft nicht mehr ins Nachbarfeld.

## 1.7.0 (RelayCAD)
- Neu: **Blattansicht.** Die Zeichenfläche zeigt jetzt das gewählte Blatt (A4, A3, A2, A1 oder A0) als weiße Seite in genau dieser Größe, mit Raster nur auf dem Blatt und dunkler Umgebung, statt eines endlosen Rasters. Die Größe wählst du neben "Blattansicht" in der Modell-Werkzeugleiste (Ansicht > Blattansicht schaltet sie ein und aus). Alles außerhalb des Blatts wird abgedunkelt gezeigt und **nicht gedruckt oder exportiert**: PDF, Drucken und Projekt drucken schneiden am Blattrand, DXF/DWG lassen aus, was ganz außerhalb liegt. Exporte behalten die gewählte Blattgröße (1:1, kein Einpassen mehr). Rahmen und Schriftkopf des Layouts erscheinen auf dem Blatt und werden mitgedruckt. Zoom Grenzen passt das Blatt ein. Neue Zeichnungen und neue Projektblätter starten in der Blattansicht; ältere Dateien öffnen wie bisher (unter Ansicht einschaltbar). Die Layout-Ansicht zeigt dasselbe weiße Blatt auf dunkler Umgebung.
- Änderung: Layouts mit Viewports werden wie bisher auf dem Papier aufgebaut; die Blattansicht gilt für Blätter ohne Viewports.
## 1.6.0 (RelayCAD)
- Neu: **Tutorials 3 bis 20, die SPS-Steuerungsserie** (Hilfe > Tutorials: SPS-Steuerungen, in sechs Spuren gegliedert). Jede Lektion ist eine geführte Tour im Programm mit gelbem Ring und Karte, und jeder Setz-Schritt hat einen Knopf "Für mich platzieren". *Grundlagen:* 3 Projektvorlage (Schriftkopf, Anlagendaten, Koordinatenraster, Kennzeichnungsschema), 4 die 24-V-DC-Versorgung. *Motorstromkreise:* 5 Start/Stopp mit Selbsthaltung, 6 Relaislogik und Zeitglieder, 7 Rechts-/Linkslauf, 8 Stern-Dreieck-Anlauf, 9 Sanftstarter, 10 Frequenzumrichter, 11 Motorschutz mit Thermistor-Relais. *SPS:* 12 Versorgung und E/A-Aufbau, 13 digitale Eingänge, 14 digitale Ausgänge, 15 analoge E/A. *Sicherheit:* 16 Not-Aus und Sicherheitsrelais. *Klemmen und Kabel:* 17 Klemmenverwaltung, 18 Kabel und Verbindungslisten. *Aufbau und Abschluss:* 19 Schrankaufbau, 20 Projekt abschließen (prüfen, nummerieren, dokumentieren, exportieren). Die Lektionen nutzen das Symbolpaket aus 1.5.0 und enden mit einem Knopf, der die nächste Lektion startet. Der Plan steht in docs/TUTORIAL_PLAN.md.
- Änderung: Tutorial 2 endet jetzt mit einem Knopf, der Tutorial 3 startet.

## 1.5.0 (RelayCAD)
- Neu: **Symbolpaket für SPS-Steuerungen** (33 Symbole) für 24-V-Schaltschränke. *13 Antriebe und Starter:* Frequenzumrichter und Sanftstarter (Leistungsteil und Steuerklemmen), Überlastrelais mit Kontakten. *14 Relais und Überwachung:* Thermistor-Motorschutzrelais (PTC), Sicherheitsrelais mit Kontakt. *15 Sensoren und Feldgeräte:* 3-Draht-Näherungs- und optische Sensoren, PTC-Kaltleiter, Positions- und Druckschalter, Wahlschalter 3-stufig, Messumformer 4-20 mA und 3-Leiter. *Schaltschrank-Layout:* Hutschiene und Frontansichten (LS-Schalter, Schütz, Relais, Netzteil, SPS-Baugruppe, Reihenklemme, Frequenzumrichter) in echten Millimetern.
- Änderung: Die MCP-Zeichenwerkzeuge (`list_symbols`, `place_symbol`) finden Symbole jetzt auch in verschachtelten Ordnern (Schaltschrank-Layout und Grundriss).

## 1.4.1 (RelayCAD)
- Fix: **„Projekt drucken“ / PDF gab leere Seiten für Zeichnungsblätter aus**, die im Modell gezeichnet waren, aber auf dem Papier nichts eingerichtet hatten (kein Rahmen, kein Ansichtsbereich). Ein Blatt mit leerem Layout druckt jetzt seine Zeichnung, passend auf die Seite; ein eingerichtetes Layout wird wie bisher gedruckt.
- Fix: mehr Deutsch bleibt Deutsch, mehr Englisch bleibt Englisch: Neue Blätter heißen „Blatt 1, Blatt 2 ...“ (Sheet, Hoja oder Feuille in den anderen Sprachen), Bibliothekssymbole zeigen in Dialogen und Meldungen den Namen in der Oberflächensprache, und die Statuszeile zeigt den Werkzeugnamen statt seines internen Schlüssels.
- Änderung: Die eingebauten **Linientypen und Ebenen** erscheinen in der Oberflächensprache (englisch z. B. „Continuous (thin)“ statt „Volllinie (schmal)“). In Deutsch bleibt alles wie bisher. Nur die Anzeige ändert sich: Zeichnungsdateien speichern weiter die deutschen Namen, Dateien bleiben also mit KatieCAD und älteren Zeichnungen kompatibel. Selbst vergebene Namen erscheinen unverändert.

## 1.4.0 (RelayCAD)
- Neu: **Tutorial 2: Blätter, Netzschienen und Stückliste** (Menü Hilfe). Eine zweite geführte Tour, aufgebaut wie die erste: Du legst ein Projekt an, benennst Blätter und fügst welche hinzu, führst das Drehstromnetz L1, L2, L3 oben über die Seite, trägst deinen eigenen Schutzschalter und Motor ein (Hersteller, Typ, Beschreibung), füllst den Bauteilkatalog und erzeugst Deckblatt, Inhaltsverzeichnis und eine Stückliste. Lektion 1 endet jetzt mit einem Knopf, der sie startet.
- Änderung: Die Einträge im Hilfemenü heißen jetzt „Tutorial 1: erster Stromlaufplan“ und „Tutorial 2: Blätter, Netzschienen und Stückliste“.
- Fix: Der MCP-Befehl zum Schließen von Dialogen schließt keine Tooltips und keine eigenen Fenster des Tutorials mehr.

## 1.3.0 (RelayCAD)
- Neu: **Tutorial: Erster Stromlaufplan** (Menü Hilfe): eine geführte Tour im Programm. Ein pulsierender gelber Ring zeigt, wo du klicken sollst, eine gelbe Karte sagt, was zu tun ist; du baust einen Motorstarter (Leitungsschutzschalter, Schütz, Motor) und siehst, wie sich die Leitungen von selbst zeichnen. Die Tour wartet auf dich, macht ein falsch platziertes Symbol rückgängig und lässt sich jederzeit beenden. Sie bietet sich außerdem einmal beim ersten Programmstart an.
- Neu: **MCP-Zeichenschnittstelle** (54 Werkzeuge): Zeichnen, Bibliothekssymbole und Leitungen setzen, Elemente bearbeiten und abfragen, Blätter und Projekte, Klemmen und Kabel, Querverweise, Leitungsnummern und Netze, PDF-Export, Menüs, Schaltflächen und Ansichten, Bildschirmfotos.
- Neu: Referenzen im EPLAN-Stil (Blatt-Zeile-Spalte), Leitungsnummerierung (Elektro > Leitungen nummerieren), Relaisspulen ohne Kontaktspiegel-Grafik, ein Kontaktspiegel, der jeden Pol einzeln aufführt, lesbare Anschlussbeschriftungen in gedrehten Symbolen.
- Änderung: **Durchgehend in RelayCAD umbenannt.** Programmpaket `relaycad`, Einstellungen in `RelayCAD` (die alten KatieCAD-Einstellungen werden beim ersten Start kopiert), Umgebungsvariablen `RELAYCAD_*` (die alten `KATIECAD_*` funktionieren weiter), MCP-Server `relaycad`. Blockdateien heißen jetzt `*.relayblock`, Projekte `*.relayprj`; `*.katieblock`- und `*.katieprj`-Dateien lassen sich weiterhin öffnen. Die Formatkennung in den Dateien ist unverändert, der Inhalt bleibt mit KatieCAD austauschbar.
- Fix: Die Zoom-Knöpfe + / - / Alles der Layout-Leiste funktionieren auch ohne aktiven Ansichtsbereich; zu große A3-Schriftfeldvorlagen (Englisch, Französisch).

Die folgenden Einträge sind die Änderungen von KatieCAD, auf dem RelayCAD basiert (BSD 3-Clause, © Merecete).

## 1.2.3
- Fix: **Tastenkürzel mit Strg (Strg+C, Strg+V, Strg+X u. a.) unter Windows:** Wenn das System für Strg+Buchstabe das Steuerzeichen statt des Buchstabens meldet, wurde das Kürzel nicht erkannt. Der Buchstabe wird jetzt aus der Taste selbst bestimmt. Mit der Umgebungsvariable `KATIECAD_TASTENLOG=1` schreibt das Programm jeden Tastendruck ins Terminal (zur Fehlersuche).
- Fix: **Eingabefenster in den Farben des Programms:** Die kleinen Abfragefenster (Skalierfaktor, Seitenzahl, Namen, Maße u. a.) waren weiß im Standard-Tk-Aussehen und englisch („Cancel“, „Illegal value“). Sie verwenden jetzt die Farben und Bedienelemente der übrigen Dialoge, deutsche/englische/spanische/französische Beschriftung und Fehlermeldungen.
- Neu: **Fenster über alle Monitore spannen unter Linux (X11):** Der Knopf mit den zwei Quadraten in der Titelleiste, bisher nur unter Windows, erscheint jetzt auch unter Linux mit dem X Window System (auch XWayland, z. B. mit `SDL_VIDEODRIVER=x11`), sobald mehr als ein Monitor erkannt wird (über `xrandr`). Unter macOS und unter reinem Wayland gibt es ihn weiterhin nicht, weil dort Programme ihre Fenster nicht selbst platzieren dürfen.

## 1.2.2
- Neu: **Bogen, Ellipse und Spline in 3D:** Die 2D-Werkzeuge Bogen, Ellipse und Spline stehen jetzt auch in der 3D-Ansicht zur Verfügung und zeichnen auf der Arbeitsebene bzw. der Körperfläche unter der Maus (mit Objektfang, Eingabezeile und Vorschau). *Bogen:* Startpunkt, Punkt auf dem Bogen, Endpunkt (also auch Halbkreise). *Ellipse:* Mittelpunkt, Ende der ersten Achse, Punkt für die zweite Halbachse; lässt sich wie Kreis und Rechteck hochziehen. *Spline:* beliebig viele Stützpunkte, Enter beendet. Bogen und Spline sind offen und können nicht hochgezogen werden.
- Fix: **macOS: 2D-Werkzeuge blieben nach dem Wechsel von 3D zurück ins 2D ausgegraut** (Elektro-Werkzeuge u. a.): Das Schließen der 3D-Ansicht läuft jetzt auch dann bis zum Ende, wenn dabei ein Fehler auftritt, und gibt die Werkzeuge in jedem Fall wieder frei.
- Neu: **Alle Layouts eines Blatts drucken und exportieren:** „Projekt drucken…“ (PDF/Druck) und „Projekt als DWG / DXF exportieren…“ nahmen bisher nur das zuletzt aktive Layout eines Blatts. Jetzt kommt jedes (nicht leere) Layout auf eine eigene Seite, mit gleicher Blattnummer hintereinander (z. B. Blatt 2 in A0, danach Blatt 2 in A1). Berichtsblätter und Blätter mit nur einem Layout bleiben unverändert.
- Fix: **macOS: Rechtsklick ohne Wirkung** (Zeichenfläche, 3D-Ansicht, Werkzeugleisten): Die Kivy-Oberfläche meldet die rechte Maustaste auf allen Systemen als Taste 3, der Code erwartete auf dem Mac aber die Nummerierung des echten Tk (Taste 2). Die Zuordnung gilt jetzt nur noch für das echte Tk (`KATIECAD_UI=tk`).
- Fix: **macOS: „Projekt öffnen“ beendete das Programm** und ein per Doppelklick übergebenes Projekt wurde nicht geöffnet. Die nativen Dateifenster (und die Farbauswahl) werden auf dem Mac jetzt über das System (osascript) geöffnet, weil Tk 9 im Kivy-Prozess abstürzt (`macOSVersion`); Dateien, die das System übergibt (Doppelklick, „Öffnen mit“), werden über das Drop-Ereignis angenommen.
- Fix: **Linux-Paket: leeres Fenster** (Issue #10): Kivys Ersatzschrift Roboto wurde im gepackten Programm im falschen Ordner gesucht, dadurch blieb das Fenster auf Systemen ohne passende Schrift (z. B. Manjaro) leer; die Schrift wird jetzt mitgepackt, in jedem Layout gefunden und zuletzt durch eine installierte Systemschrift ersetzt. Die Warnung „minimum_width / minimum_height müssen größer als 0 sein“ entfällt.

## 1.2.1
- Sicherheit/Stabilität: Treppen, Dächer und Etagen aus Dateien werden begrenzt (ungültige Zahlen/NaN, bis zu 200 Steigungen, Etagen 0–15, Dach höchstens 150 Punkte und 3 s Rechenzeit), damit manipulierte oder beschädigte Dateien das Programm nicht blockieren; externe Programme (Öffnen/Drucken) bekommen nur absolute Pfade.
- Neu: **Werkzeugleisten aus- und einblenden:** Rechtsklick auf eine Leiste › ausblenden; dasselbe Menü zeigt ausgeblendete Leisten zum Einblenden, „Alle einblenden“ und „Standardanordnung wiederherstellen“ (auch Ansicht › Werkzeugleisten, Haken „Anzeigen“). Sind alle Leisten aus, bleibt ein Knopf „Werkzeugleisten einblenden…“ stehen. Leisten lassen sich außerdem **links neben der Projekt-Seitenleiste** andocken. Wird gespeichert.
- Neu: **Dach** (Leiste „Bau“, Einfügen › Dach, Befehl `DACH`/`ROOF`; 2D und 3D): Umriss der Traufe anklicken (erster Punkt schließt), dazu Dachneigung, **spitzes Dach** (bis zum First) oder **Dachhöhe** (waagerecht abgeschnitten), Traufhöhe, Etage und **Giebelkanten** (Satteldach). Beliebige Umrisse (L, T, U) bekommen saubere Grate und Kehlen (gewichtetes Straight Skeleton). Im Plan: Umriss, Firste, Grate, Kehlen; in der Etagenansicht wird das Dach ausgeblendet.
- Neu: **Treppen: Geländer, Wangen, Bruchlinie und Deckendurchbruch.** Geländer (links/rechts/beidseitig, Höhe einstellbar, Handlauf + Pfosten, auch bei L, U und Wendel), Wangen als seitliche Holme, Bruchlinie im Plan (Zickzack bei 1 m Schnitthöhe, Stufen darüber gestrichelt) und ein **automatischer Durchbruch in der Decke** der gleichen Etage über der Treppe (ab 2 m Kopffreiheit; nur wenn die Öffnung vollständig in der Decke liegt; abschaltbar). Alte Treppen bekommen den Durchbruch, aber kein Geländer. In der Etagenansicht zeigt die Etage darüber den Durchbruch als Umriss im Boden und die Treppe von unten gestrichelt.
- Neu: **Ansicht › Etage…** (öffnet ein Auswahlfenster): „Gesamt“ zeigt alle Etagen, ein Eintrag „Etage n“ (das Fenster listet nur die vorhandenen Etagen; Etagen 0 bis 15 sind möglich) zeigt nur die Wände, Türen, Fenster und Treppen dieser Etage plus deren Boden; die Decke über der Etage wird ausgeblendet (Blick in den Innenraum); die anderen werden ausgeblendet (2D und 3D, auch bei Auswahl, Fang und Rahmenwahl) und neue Bauteile entstehen auf der gewählten Etage. Reine Ansicht, wird nicht gespeichert
- Neu: **Treppen** (Leiste „Bau“, Einfügen › Treppe, Befehl `TREPPE`/`STAIR`; 2D und 3D): gerade Treppe, zweiläufig mit Viertelpodest (L), zweiläufig mit Halbpodest (U) und Wendeltreppe. Im Dialog: Laufbreite, Geschosshöhe (bei Etagen automatisch bis zum nächsten Boden), Anzahl Steigungen (0 = automatisch, ca. 175 mm), Auftritt, Bauweise (massiv oder frei mit dünnen Stufen), Abbiegerichtung, Auge (U), Innenradius und Drehwinkel (Wendel), Etage. Setzen: Antrittspunkt klicken, dann die Laufrichtung. Im Plan Stufenlinien mit Lauflinie und Pfeil, in 3D als Körper; Doppelklick ändert alle Werte, Drehgriff dreht die Treppe. Die Statusleiste zeigt Steigung, Auftritt und Schrittmaß
- Neu: **Etagen für mehrstöckige Gebäude:** Wand, Tür, Fenster, Durchbruch und Boden/Decke haben ein Feld **Etage** (Zahl, 0 = Erdgeschoss). Etage 1 beginnt auf der Oberkante der **Decke über Etage 0**, Etage 2 auf der Decke über Etage 1 usw.; gibt es die Decke noch nicht, erscheint ein Hinweis. Die Decke wählt man ebenfalls mit der Etage („Decke über Etage n“), ihre Höhe zählt ab dem Boden dieser Etage. Die zuletzt gewählte Etage gilt für alle folgenden Bauteile (2D und 3D); Türen und Fenster gehören automatisch zur Etage ihrer Wand und schneiden nur deren Wände
- Neu: **Boden / Decke:** neues Werkzeug in der Leiste „Bau“ (Einfügen › Boden / Decke, Befehl `DECKE` / `BODEN`): erst Art (Boden oder Decke), **Dicke** und **Höhe** wählen (Boden: Höhe = Oberkante, die Platte liegt darunter; Decke: Höhe = Unterkante, die Platte liegt darüber), dann die Eckpunkte klicken wie beim Raum; ein Klick auf den ersten Punkt (oder Enter) erzeugt die Platte. In 2D gestrichelter Umriss auf der Ebene „Decken“, in 3D als Körper; funktioniert auch direkt in der 3D-Ansicht. Doppelklick ändert Art, Dicke und Höhe
- Neu: **Befehlszeile immer aktiv:** die Eingabezeile bekommt den Tastaturfokus automatisch zurück, solange kein Nebenfenster offen ist und kein anderes Eingabefeld benutzt wird; Entf, G und Strg+C/V/X/A/Z/Y wirken nicht auf die Zeichnung, solange Text in der Zeile steht
- Neu: **Bauwerkzeuge in 3D:** Wand, Tür, Fenster, Durchbruch, Wände verbinden und Raum (gleiche Symbole der Leiste „Bau“) funktionieren auch direkt in der 3D-Ansicht (Wand/Raum: Punkte auf dem Boden mit Objektfang/ORTHO/Eingabezeile; Tür/Fenster: auf die Wand klicken). Doppelklick öffnet dieselben Eigenschaften wie in 2D, Rechtsklickmenü mit Scharnier/Öffnungsrichtung, Z-Pfeil ändert die Höhe vom Boden
- Fix: **Wand in 3D aus einem Stück:** keine überflüssigen Trennlinien mehr an Türen und Fenstern
- Neu: **Wände, Türen und Fenster in 3D:** jede Wand hat eine **Wandhöhe** (Standard 2500 mm, im Wanddialog vor dem Zeichnen und per Doppelklick) und erscheint in der 3D-Ansicht als Körper (auch verdeckte Ansicht, Auswahl, Rahmenwahl, Fang). Türen und Fenster schneiden ihre Öffnung in die Wand; beim Fenster heißt „Brüstung“ jetzt **Höhe vom Boden**; Türblatt und Scheibe als dünne Platten. Alte Dateien: 2500 mm
- Fix: **Windows-Installer mit Willkommensseite:** der Installer zeigt jetzt wieder die Startseite „Willkommen zum KatieCAD Setup-Assistenten“ mit dem großen Banner links (Inno Setup blendet sie standardmäßig aus)
- Neu: **3D: Drehen wie in 2D:** im Rechtsklickmenü der Auswahl: **Drehen** = Basispunkt klicken (mit Objektfang), dann den Winkel mit der Maus bestimmen (Vorschau, ORTHO = 90°-Schritte) oder die Gradzahl in die Eingabezeile tippen; gedreht wird um die senkrechte Achse durch den Basispunkt. **3D drehen** öffnet wie bisher den Dialog (Achse X, Y oder Z)
- Neu: **PE / PEN Linientyp:** automatische Leitungen eines ganzen Netzes (über Verbindungen verbunden), in dem ein Anschlusspunkt, eine Klemme oder ein Querverweis mit „PE“ oder „PEN“ beschriftet ist, werden automatisch gezeichnet: PE als Strichlinie, PEN als Strichpunktlinie (PEN gewinnt gegen PE); ändert sich die Beschriftung, wird sie wieder durchgezogen
- Fix: **3D verdeckte Ansicht ohne Flackern:** beim Drehen, Verschieben und Zoomen bleibt die Ansicht im verdeckten Modus, wenn die Berechnung schnell genug ist (normale Modelle); nur bei sehr großen Modellen wird weiterhin kurz das Drahtmodell gezeigt
- Neu: **Speichern und Speichern unter:** *Datei › Speichern* (Strg+S) schreibt eine Zeichnung, die schon eine Datei hat, ohne Nachfrage in genau diese Datei; nur eine neue Zeichnung fragt nach dem Namen. Neu: *Datei › Speichern unter…* (Strg+Umschalt+S) fragt immer nach der Datei
- Neu: **Zeichenreihenfolge:** *Bearbeiten › Zeichenreihenfolge* und Rechtsklickmenü: gewählte Objekte in den Vordergrund / Hintergrund oder eine Ebene nach vorn / hinten (was über was liegt); auch im Layout, rückgängig machbar
- Fix: **Sprache umschalten:** ein gerade angezeigter Hilfetext (Tooltip) blieb nach dem Wechsel der Sprache als Kasten im alten Text stehen; Tooltips werden jetzt geschlossen, wenn ihr Knopf verschwindet
- Fix: **Linux: alles war fett gedruckt:** Schriften, die fontconfig mit dem Stil „Book“ (DejaVu Sans) oder „Roman“ meldet, wurden nicht als normaler Schnitt erkannt, sodass der fette Schnitt für allen normalen Text benutzt wurde
- Fix: **Linux: Schrift und Block-Browser:** die Oberflächenschrift ist unter Linux jetzt Noto Sans / Open Sans / Liberation Sans, wenn installiert (DejaVu Sans wirkte viel fetter und breiter als Segoe UI; mit `KATIECAD_SCHRIFT=<Name>` wählbar); der Knopf „Andocken“ im Block-Browser ist kürzer, damit er nicht mehr andere Knöpfe überdeckt

## 1.2.0
- Änderung: **macOS: „Über KatieCAD“ im Programmmenü** öffnet jetzt das KatieCAD-Infofenster statt des Standard-Fensters von macOS
- Fix: **Kivy-Logo statt KatieCAD-Logo** im macOS-Dock (und in der Fensterleiste): das KatieCAD-Symbol wird jetzt für das Kivy-Fenster gesetzt
- Neu: **Block-Browser-Leiste: Höhen einstellbar:** Ordnerliste und Vorschau lassen sich über zwei Trennleisten in der Höhe ziehen (die Blockliste behält immer Platz); die Höhen werden gemerkt
- Fix: **Fehlende Texte:** „Als Leiste andocken“ im Block-Browser und der Menüeintrag Ansicht > Block-Browser-Leiste (aus / links / rechts) hatten in allen vier Sprachen keinen Text und zeigten den Schlüssel (`dlg.bb.andocken`)
- Änderung: **Eigene Titelleiste auch auf dem Mac:** Das Hauptfenster hat dort wieder die eigene Titelleiste (Knöpfe links, Titel in der Mitte); lässt macOS das Ziehen nicht selbst zu, verschiebt KatieCAD das Fenster beim Ziehen der Leiste. Mit `KATIECAD_TITELLEISTE=system` gibt es weiter die des Systems
- Fix: **Schriften auf dem Mac:** KatieCAD findet jetzt die Systemschriften (macOS hat kein `fc-list`) und holt fehlende Zeichen wie `⋮⋮` aus Apple Symbols; das Schließen-„X“ der Dialoge wird als zwei Linien gezeichnet statt als Schriftzeichen (war ein Kästchen)
- Fix: **Kivy-Oberfläche auf dem Mac (Retina):** Auf Retina-Bildschirmen war alles halb so groß wie unter Tk, weil Kivy in echten Pixeln rechnet; KatieCAD schaltet dort jetzt den hochauflösenden Modus ab (`KATIECAD_RETINA=1` lässt ihn an), und das Fenster wird nie größer als der Bildschirm (sonst war die Menüleiste abgeschnitten)
- Neu: **Umgebungsvariable `KATIECAD_SKALIERUNG`:** vergrößert oder verkleinert die Schriftgrößen der Kivy-Oberfläche (z. B. `1.25`), falls sie auf einem Bildschirm zu klein wirkt
- Fix: **Kivy-Oberfläche auf dem Mac:** Die Menüleiste fehlte (Kivy hat keine macOS-Menüleiste, jetzt zeichnet KatieCAD seine eigene Leiste wie unter Windows und Linux); die Titelleiste ist auf dem Mac standardmäßig die des Systems (die eigene ließ sich dort nicht verschieben, `KATIECAD_TITELLEISTE=eigen` schaltet sie ein); die Darstellung wird nie kleiner als bei 96 dpi berechnet (macOS meldet 72 dpi, alles war zu klein)
- Änderung: **Kivy-Version eingegrenzt:** `requirements.txt` erlaubt nur noch Kivy 2.3 bis unter 3.0; startet KatieCAD mit einer Version außerhalb des getesteten Bereichs, steht eine Warnung im Logbuch (Rückfall mit `KATIECAD_UI=tk`)
- Neu: **Mehrere Zeichnungen als Tabs:** *Neu*, *Öffnen* und *Projekt öffnen* öffnen die Zeichnung in einem neuen Tab, statt die aktuelle zu ersetzen (eine leere, unbenutzte Zeichnung wird weiterverwendet). Projektseiten lassen sich per Rechtsklick in der Seitenleiste in eigenen Tabs öffnen. Jeder Tab hat seine eigene Zeichnung, Auswahl und Rückgängig-Liste; Tabs lassen sich per Ziehen umsortieren; wechseln per Klick oder Strg+Tab, Schließen per ✕, Mittelklick oder Strg+W (mit Rückfrage bei ungespeicherten Änderungen). Die Tab-Leiste erscheint, sobald mehr als eine Zeichnung offen ist
- Neu: **Block-Browser als Leiste:** Der Block-Browser lässt sich links oder rechts neben der Zeichenfläche andocken (*Ansicht › Block-Browser als Leiste* oder Knopf *Als Leiste andocken* im Block-Browser). Die Leiste bleibt beim Zeichnen offen; Doppelklick auf einen Block fügt ihn ein. Breite per Ziehen am Rand, Seite mit ⇄ wechseln; Seite und Breite werden gespeichert
- Neu: **Zeichnungen nebeneinander (Kacheln):** Rechtsklick auf die Tab-Leiste → *Alle nebeneinander anzeigen* zeigt bis zu vier offene Zeichnungen nebeneinander im Fenster, jede mit eigenem Zeichenbereich. Ein Klick in eine Kachel macht sie zur aktiven; die Trenner zwischen den Kacheln lassen sich ziehen, eine Kachel lässt sich an ihrem Kopf an eine andere Position ziehen. Die 3D-Ansicht öffnet sich nur in der aktiven Kachel; die anderen Kacheln bleiben in ihrer Ansicht, auch beim Wechsel zwischen den Kacheln. Ein- und ausschalten auch über *Ansicht › Zeichnungen nebeneinander*; *Als Tabs anzeigen* kehrt zur Tab-Ansicht zurück, *Gleiche Breiten* verteilt den Platz wieder gleichmäßig
- Neu: **Mehrere Fenster:** Im Projekt öffnet *In neuem Fenster öffnen* (Rechtsklick auf eine Seite) die Seite in einem eigenen Seitenfenster. Kopieren und Einfügen funktioniert zwischen allen Fenstern. Eine Seite ist immer nur in einem Fenster offen; Seiten anlegen, löschen, umbenennen und verschieben sowie Projekteinstellungen bleiben dem Hauptfenster des Projekts vorbehalten
- Neu: **Neue Oberfläche auf Basis von Kivy (OpenGL):** KatieCAD zeichnet seine Oberfläche jetzt über die Grafikkarte. Aussehen und Bedienung bleiben wie bisher (gleiches Farbschema, gleiche Dialoge, Schrift unter Windows weiterhin mit ClearType). Neu zeichnen ist in 2D etwa doppelt so schnell, in der 3D-Ansicht mehr als doppelt so schnell; jedes Bild wird dabei vollständig gezeichnet. Dialoge erscheinen innerhalb des Hauptfensters, Datei- und Farbdialoge bleiben die des Systems. Die bisherige Tk-Oberfläche lässt sich mit der Umgebungsvariable `KATIECAD_UI=tk` weiter nutzen; ohne Kivy startet KatieCAD automatisch mit ihr
- Neu: **Eigene Titelleiste des Hauptfensters:** im Stil der Dialoge und in den Farben des Farbschemas, auf allen Systemen gleich (auf dem Mac mit den Fensterknöpfen links). Verschieben, Größe ändern, Einrasten am Bildschirmrand und Doppelklick zum Maximieren funktionieren wie gewohnt. Bei mehreren Monitoren (Windows) dehnt ein zusätzlicher Knopf neben „Minimieren“ das Fenster mit einem Klick über alle Monitore aus, ein zweiter Klick stellt die vorherige Größe wieder her. Mit `KATIECAD_TITELLEISTE=system` bleibt die Titelleiste des Betriebssystems
- Änderung: **Schnelleres Zoomen und Verschieben:** Beim Zoomen/Verschieben werden Wände, Leitungen, Querverweise, Geräte und Schriftköpfe nicht mehr jedes Mal neu berechnet (die Zeichnung ändert sich dabei nicht), und viele Mausrad-/Mausbewegungs-Ereignisse werden zu einem Neuzeichnen zusammengefasst. Das doppelte Zeichnen des Rasters entfällt. Besonders bei großen Zeichnungen spürbar
- Neu: **Französische Oberfläche:** KatieCAD gibt es jetzt auch auf Französisch (Einstellungen › Sprache › Français): alle Menüs, Dialoge, Meldungen und Berichte, französische Schriftköpfe (A4, A3, A2–A0), eine französische Kurzanleitung (`docs/USER_GUIDE.fr.md`) und französische Texte im Windows-Installer. Die Übersetzung stammt von GeraldBro (Pull Request #7) und wurde auf den aktuellen Stand gebracht; Texte, die es dort noch nicht gab, wurden ergänzt. Datumsangaben erscheinen auf Französisch als TT/MM/JJJJ. Die Tastenhilfe bleibt vorerst englisch

## 1.1.8
- Neu: **Layer-Liste zeigt den Layer der Auswahl:** Klickt man ein Objekt an, steht sein Layer in der Layer-Liste der Werkzeugleiste (bei gemischter Auswahl *VERSCHIEDEN*); ohne Auswahl und beim Zeichnen steht dort wieder der eingestellte aktuelle Layer
- Fix: **Robusteres Laden und Speichern:** Zeichnungen werden jetzt auch beim Speichern als Einzeldatei atomar geschrieben (Absturz mitten im Speichern kann die Datei nicht mehr zerstören). Beim Öffnen werden beschädigte oder fremde Dateien vorab geprüft und mit einer Meldung abgelehnt, statt das Programm halb geladen zurückzulassen; beschädigte Einzelobjekte werden übersprungen. Die Wiederherstellung liest nur die neueste Autosicherung und legt eine unbrauchbare als `.defekt` beiseite
- Neu: **Layer einer Auswahl in einem Klick ändern:** Objekte markieren und in der Layer-Liste der Werkzeugleiste einen Layer wählen – alle markierten Objekte wechseln auf diesen Layer (rückgängig machbar); der aktuelle Layer für neue Objekte bleibt unverändert
- Fix: **CURSORSIZE:** Beide Arme des Fadenkreuzes sind jetzt gleich lang (bei Werten unter 100 war der horizontale länger als der vertikale)
- Neu: **Dateizuordnung:** `.cadjson` und `.katieprj` lassen sich per Doppelklick mit KatieCAD öffnen (Windows-Installer: Aufgabe „Dateizuordnung“, standardmäßig an; Linux: MIME-Typen + `MimeType` im Starter; macOS: Dokumenttypen in der App). Auch `katiecad Datei.cadjson` auf der Kommandozeile funktioniert; Projekte öffnen als Projekt
- Neu: **Befehl `CURSORSIZE` (auch `FADENKREUZ`):** Größe des Fadenkreuzes 1–100 % der Zeichenfläche, Standard 100 (über die ganze Fläche); der Wert wird gemerkt
- Änderung: **Manipulator besser sichtbar:** dickere Achsen (4 px) mit dunklem Rand, größere Pfeilspitzen und Mittelquadrat mit Kontur; Länge und Klickbereiche sind unverändert, das Zeichnen wird nicht stärker verdeckt
- Fix: **Farbe standardmäßig „Von Layer“:** Neue Objekte bekamen bisher eine feste eigene Farbe und reagierten deshalb nicht auf eine Layerfarb-Änderung. Jetzt folgen sie standardmäßig der Layerfarbe (bereits gezeichnete Objekte lassen sich über Eigenschaften › Farbe › „Von Layer“ umstellen)
- Neu: **Sicherungsdatei und Autospeichern:** Beim Speichern bleibt die vorherige Version als `<Datei>.bak` erhalten (Datei › Sicherungsdatei, standardmäßig an; gilt auch für Projektblätter). Datei › Automatisch speichern… sichert bei ungespeicherten Änderungen alle 10 Minuten (einstellbar, 0 = aus) in den Konfigurationsordner, ohne die Originaldatei anzufassen; nach einem Absturz wird die Sicherung beim nächsten Start zur Wiederherstellung angeboten. Beim Löschen eines Projekts werden die `.bak`-Dateien der Blätter mit entfernt
- Änderung: **Menüs öffnen schneller (Linux):** Jedes Menü besteht jetzt aus einer einzigen Zeichenfläche statt aus ca. 160 Einzel-Widgets (unter X11/XWayland ist jedes Widget ein eigenes Fenster, das war die Ursache der Verzögerung). Aussehen und Bedienung (Hover, Tastatur, Untermenüs) bleiben gleich. Untermenüs werden außerdem im Hintergrund vorbereitet, das Menü erscheint erst fertig aufgebaut
- Änderung: **Projekt-Seitenleiste breiter:** Die Seitenleiste ist standardmäßig breiter (320 statt 230 px; beim Start wurde sie bisher unbeabsichtigt auf das Minimum von 170 px begrenzt), sodass auch längere Blattnamen und Einbauorte lesbar sind. Sie lässt sich weiterhin per Ziehen schmaler oder breiter machen, die eigene Breite wird gemerkt
- Änderung: **Einbauort zentriert:** In der Blattliste der Seitenleiste stehen die Einbauorte wieder mittig in ihrer Spalte
- Änderung: **Eingabefeld länger:** Das Eingabefeld für Befehle und Werte ist von 28 auf 52 Zeichen verlängert
- Fix: **Zoom Grenzen im Layout:** Im Layout wird immer das Blatt mit einbezogen. Bisher sprang die Ansicht bei einem leeren Layout (nur das Blattformat eingestellt) auf einen festen Zoom um die Fenstermitte; jetzt füllt das Blatt das Fenster und liegt mittig. Liegen Elemente außerhalb des Blatts, werden sie mit eingerechnet

## 1.1.7
- Neu: **Hinweise zu Drittsoftware:** neue Datei `THIRD_PARTY_NOTICES.txt` mit den verwendeten Fremdkomponenten (ezdxf, ezdwg, Pillow, pypdf, Python, Tcl/Tk) und ihren Lizenzen. Das Lizenzfenster zeigt sie unter der KatieCAD-Lizenz an. Die Installer enthalten `LICENSE`, die Hinweise und einen Ordner `licenses/` mit den Original-Lizenztexten aller eingebauten Pakete (erzeugt von `tools/lizenzen_sammeln.py`)
- Neu: **Schriftköpfe auf Spanisch:** Feldnamen wie `DIBUJADO`, `REVISADO`, `NUMEROPLANO`, `PAGINA`, `FORMATO`, `TITULO1`–`3`, `ESTADO1`, `MODIFICACION1` (mit `_NOMBRE`/`_FECHA`) werden wie die deutschen und englischen Namen automatisch gefüllt. Dazu neue Vorlagen `title_block_A4_es`, `_A3_es` und `_A2-A0_es`
- Neu: **Klemmen als Rechteck:** Im Klemmendialog gibt es unter *Darstellung* neben dem **Kreis** jetzt das **Rechteck mit Nummer** (5 × 8 mm, NUM in der Mitte, Anschlüsse oben/unten). Nebeneinander gesetzte Klemmen liegen bündig und bilden eine Klemmleiste; beide Darstellungen lassen sich mischen, alte Zeichnungen bleiben unverändert
- Änderung: **Lizenz:** KatieCAD steht ab dieser Version unter der **BSD-3-Clause-Lizenz** statt unter der MIT-Lizenz (`LICENSE`, Lizenzfenster, Infocenter, Installer, Linux-Paket). Frühere Versionen bleiben unter MIT
- Neu: **Externe Referenzen (XREF):** Eine andere Zeichnung (`.cadjson`, auch `.dxf`/`.dwg`) lässt sich wie ein Block einfügen, ohne sie zu kopieren. Menü *Blöcke › Externe Referenzen (XREF)…* oder Befehl `XREF`: Fenster mit allen Referenzen (hinzufügen, ein-/ausschalten, aktualisieren, Pfad ändern, entfernen). Referenzen werden nur angezeigt und nicht bearbeitet, der Objektfang funktioniert, ausgeblendete Layer der Quelle bleiben draußen, Wände/Türen/Fenster/Räume/Maße erscheinen wie in der Quelle. Gespeichert wird nur der Pfad (relativ, wenn möglich); die Referenz aktualisiert sich bei Änderungen der Quelldatei. Befehle `XREF`, `XATTACH`
- Fix: **Sicherheit – Projektdateien:** Blattdateinamen in `projekt.json` werden geprüft; Namen mit Pfadanteilen (`..`, `/`, `\`) oder ohne `.cadjson` lehnt KatieCAD mit einer Fehlermeldung ab, damit eine manipulierte Projektdatei keine Dateien außerhalb des Projektordners lesen, überschreiben oder löschen kann
- Fix: **Sicherheit – XREF:** Referenzen auf Netzwerkpfade (`\\Server\Freigabe`, `//Server/…`) werden nicht geöffnet (Status „blockiert“), damit das Öffnen fremder Projekte keine Verbindung zu fremden Servern aufbaut. Zugeordnete Laufwerksbuchstaben funktionieren weiter
- Fix: **Sicherheit – CSV-Export:** Zellen, die mit `=`, `+`, `-` oder `@` beginnen, werden mit vorangestelltem Apostroph geschrieben, damit Excel sie nicht als Formel ausführt (reine Zahlen bleiben unverändert)
- Fix: **Sicherheit – Bilder:** Bilder mit mehr als 64 Millionen Pixeln (in Zeichnungsdateien eingebettet oder importiert) werden abgelehnt, damit eine manipulierte Datei nicht den ganzen Arbeitsspeicher belegt. Der Aufruf von LibreDWG (`dwg2dxf`) bekommt immer einen absoluten Dateipfad
- Fix: **Sicherheit – Überlastung:** Schraffuren mit unsinnig großen Mustern (Millionen Linien) und Schriftdateien mit überdimensionierter Zeichentabelle werden abgefangen statt das Programm einzufrieren
- Fix: **Sicherheit – Wand-Schraffur:** Wände mit riesigen Maßen und sehr engem Schraffurabstand werden nicht mehr in Millionen Linien zerlegt (gleiche Begrenzung wie bei Schraffuren)
- Änderung: **AppImage-Build:** `appimagetool` wird in einer festen Version (1.9.0) geladen und per SHA-256 geprüft statt als „continuous“-Build ungeprüft
- Änderung: **Mindestversionen** in `requirements.txt` für Pillow (10.3.0) und pypdf (5.0.0), wegen bekannter Sicherheitslücken in älteren Versionen

## 1.1.6
- Änderung: **DXF/DWG-Import mit leerem Modellbereich:** Liegt der Inhalt einer Datei nur in einem Layout (Papierbereich), wird das Layout mit dem meisten Inhalt importiert (Ansichtsfenster werden nicht übernommen). Gibt es dennoch nichts zu importieren, nennt die Meldung, wie viele Objekte Modellbereich und Layouts enthalten
- Änderung: **Schnelleres Zeichnen großer Zeichnungen:** Ab 800 Elementen werden einfache Elemente (Linien, Kreise, Bögen, Polylinien, Schraffuren, Texte), die komplett außerhalb des sichtbaren Bereichs liegen, sowie Linien, Kreise, Bögen und Polylinien kleiner als ein halber Pixel nicht mehr gezeichnet. Wände, Kabelkanäle, Geräte, Bemaßungen u. a. werden immer gezeichnet. Auf dem Testprojekt (12 539 Elemente) wurde das Zeichnen beim Hineinzoomen vorher langsamer, weil alle Elemente verarbeitet wurden
- Neu: **Zeichengeschwindigkeit anzeigen** (Einstellungen › Zeichengeschwindigkeit anzeigen): zeigt in der Statuszeile (und in der Konsole) nach jedem Neuzeichnen, wie lange Modellberechnung, Elemente und Raster brauchen sowie die Zahl der Elemente und Canvas-Objekte. Gedacht zum Finden von Bremsen bei großen Zeichnungen; wird nicht gespeichert
- Fix: **DXF-Import:** Beim Import einer DXF-Datei erschien die Fehlermeldung „cannot access local variable '_r2007'“ (Fehler im neuen R2007-Hinweis, nur DXF betroffen)
- Änderung: **Infocenter-Text** gekürzt und um den DWG-Export ergänzt
- Änderung: **Menüpunkt „Projekt drucken…“:** heißt jetzt so (vorher „Blätter drucken / als PDF…“), passend zu *Datei › Drucken*; der Zusatz „als PDF“ führte zu dem Eindruck, man könne nur PDFs drucken
- Neu: **Ein Import und ein Export im Datei-Menü:** *Import…* liest DWG, DXF, PDF und Bilder (Format nach Dateiendung), *Export…* schreibt DXF oder DWG (Dateityp im Speichern-Dialog). Die getrennten Einträge für DXF, DWG, PDF, Bild entfallen; PDF-/Bildausgabe bleibt unter *Drucken*. Beim Import von DWG/DXF: Ist bereits etwas gezeichnet (oder ein Projekt offen), fragt KatieCAD, ob die Datei als *neue Zeichnung* geöffnet oder in die *aktuelle Zeichnung eingefügt* wird; bei „neu“ wird die aktuelle Zeichnung wie bei *Datei › Neu* geschlossen (mit Nachfrage zum Speichern)
- Neu: **DWG-Export ohne Zusatzprogramm:** Export DWG (Format R2018, bei Bedarf R2000) nutzt den eingebauten Schreiber von `ezdwg` (MIT). Ellipsen, Splines und Bogenpolylinien werden als Linien/Bögen geschrieben, Schraffuren als Umriss, nicht darstellbare Elemente ausgelassen; nach dem Export meldet KatieCAD, was betroffen war. `ezdwg` mindestens 0.19.2 (requirements.txt), Testskript `tools/dwg_test.py`
- Neu: **Projekt als DWG / DXF exportieren** (Projekt-Menü): ein Menüpunkt (vorher „Projekt als eine DXF exportieren…“), Dateityp im Speichern-Dialog; alle Blätter werden nebeneinander in eine Datei geschrieben
- Änderung: **Export DXF / DWG nach Ansicht:** In einer Layout-Ansicht wird das aktive Layout als Blatt exportiert (wie beim Projekt-DXF), im Modellbereich der Modellbereich. Die Statuszeile nennt den exportierten Bereich
- Änderung: **ODA File Converter entfernt:** DWG-Import und -Export laufen ausschließlich über den eingebauten `ezdwg`; LibreDWG (`dwg2dxf`) wird beim Lesen nur als Ersatz genutzt, falls selbst installiert. Die Einstellung *DWG-Konverter* entfällt
- Neu: **Hinweis bei DWG-Dateien im Format R2007:** Wurden beim Import Elemente ausgelassen oder waren fehlerhaft, weist KatieCAD darauf hin, dass der eingebaute Leser dieses Format nur eingeschränkt liest (Speichern als DXF/neueres DWG ist genauer). Diagnose-Skript `tools/dwg_diagnose.py`
- Fix: **Zoom Grenzen nach DXF/DWG-Import:** Die Ansicht war auf mindestens 0,001 begrenzt, sodass sehr große Zeichnungen (z. B. Fahrzeuge oder Lagepläne in mm) nicht ins Fenster passten und man weit herauszoomen musste. Ausgeblendete Layer und ungültige Maße zählen nicht mehr zur Ausdehnung
- Fix: **Rasterfarbe:** Das Farbfeld neben „Raster:“ zeigte nach einer Änderung nicht die neue Farbe (Namenskonflikt mit dem Raster-Schalter der Statusleiste, dessen Farbe dabei verändert wurde)
- Fix: **Leere Auswahlfelder:** Die Listen neben „Hintergrund“ und „Raster“ blieben leer, solange man keine Vorgabe gewählt hatte. Sie zeigen jetzt immer einen Text: den Namen der passenden Vorgabe, sonst „Eigene Farbe“ (auch nach Wechsel zwischen Modell und Layout)
- Neu: **Rasterfarbe:** Die Farbe des Rasters im Modellbereich lässt sich ändern: in der Leiste neben „Hintergrund“ (Farbfeld und Auswahlliste mit Violett, Grau, Blau, Grün, Rot, Orange, Weiß, Schwarz und „Standard“) sowie unter *Einstellungen › Rasterfarbe…* bzw. *Rasterfarbe zurücksetzen (Standard)*. Punkte, kleine und große Linien werden aus der gewählten Farbe und dem Hintergrund gemischt, die Wahl wird im Programm gemerkt (nicht in der Zeichnung)
- Fix: **Schraffur bei Auswahl:** Bei ausgewählten Wänden und Kabelkanälen wurde die Schraffur in der Auswahlfarbe (blau) überdeckt; die Auswahlmarkierung umrandet jetzt nur noch den Körper, die Schraffur behält die Layerfarbe
- Neu: **Wanddurchbruch:** neues Werkzeug in der Leiste „Bau:“ (Einfügen › Wanddurchbruch, Befehl `DURCHBRUCH`). Funktioniert wie das Fenster, nur ohne Glasscheibe: Die Wand bekommt eine offene Lücke, gezeichnet werden nur die Laibungslinien. Breite, Höhe und Brüstung einstellbar (Doppelklick); Schraffur und Wandflächen sind in der Lücke ausgespart
- Neu: **Schraffur für Kabelkanäle:** wie bei der Wand (keine, schräg, Kreuz, Vollfläche; Linienabstand einstellbar, Standard 20 mm). Im Dialog vor dem Zeichnen und nachträglich per Doppelklick; gilt auch für Verbindungsstücke (Doppelklick). Nur in 2D, in 3D bleibt der Kanal ein Körper
- Neu: **Kabelkanal mit Ausrichtung:** Wie bei der Wand legt der Dialog fest, ob die gezeichnete Linie die Kanalmitte, die linke oder die rechte Kanalkante ist (2D und 3D)
- Fix: **Werkzeugleisten:** Beim Verändern des Fensters oder Umhängen einer Leiste sprangen alle Leisten zurück in die Ursprungsreihenfolge; die eingestellte Reihenfolge bleibt jetzt erhalten
- Fix: **Werkzeugleisten:** Eine Leiste lässt sich jetzt zuverlässig zwischen zwei andere ziehen; maßgeblich ist die Mausposition über der Zielleiste (linke Hälfte = davor, rechte = dahinter)
- Neu: **Kabelkanäle in 2D und 3D:** neue Werkzeuge *Kabelkanal* und *Kanäle verbinden* (Einfügen-Menü, Befehle `KANAL` / `KANALVERBINDEN`). Breite (in 3D auch Höhe) wählbar; in 2D flach im Modellbereich, in der 3D-Ansicht automatisch als Körper auf der Fläche. Zwischen zwei Kanälen erzeugt *Kanäle verbinden* das passende Verbindungsstück (Verbinder, Winkel oder T-Stück) als eigenes Bauteil. Ecken von Kanalketten stoßen bündig (Außenkante bis zur Außenecke). Eigene Ebene „CD“ in Rot
- Änderung: **Neue Werkzeugleiste „Bau:“:** Wand, Tür, Fenster, Wände verbinden und Raum wandern aus der Werkzeugleiste in die neue Leiste „Bau:“ (zusammen mit den Kabelkanal-Werkzeugen); Position und Reihenfolge einstellbar unter Ansicht › Werkzeugleisten
- Neu: **Dokumentation mit eigener Schriftart:** Im Dialog *Projekt › Dokumentation erzeugen / aktualisieren…* gibt es unter der Schriftkopf-Vorlage das neue Feld **Schriftart der Dokumente** (Standard Arial; auch „ISO“ oder jede andere Schrift der Schriftliste). Sie gilt für Deckblatt, Inhaltsverzeichnis und alle Listen und wird im Projekt gespeichert; die Texte des Schriftkopfs behalten ihre eigene Schrift
- Neu: **DXF-Export der ISO-Schrift:** neue Einstellung *Einstellungen › DXF-Export der ISO-Schrift*: **Als Text** (DXF-Text mit Schriftstil „ISO“, bleibt editierbar; Schriftdatei `isocp.shx`) oder **Als Linien** (jeder Strich eine Polylinie, sieht überall gleich aus). Gilt für den DXF-Export der Zeichnung und des Projekts
- Fix: **Raster im Modellbereich:** Die kräftigeren Hauptlinien lagen je nach Zoom und Verschiebung mal auf jeder fünften Linie, mal fehlten sie (Rundungsfehler beim Erkennen der Hauptlinie). Jetzt zählt das Raster ab dem Nullpunkt ganzzahlig: jedes Hauptkästchen besteht immer aus 5 × 5 kleinen Kästchen, bei jedem Zoom; die Linien liegen auf ganzen Bildpunkten und sind überall gleich dick
- Neu: **Normschrift:** neue eingebaute Strichschrift „ISO“ (aufrecht) und „ISO kursiv“ (15°) nach dem Vorbild von ISO 3098 / DIN 6776 Form B (Großbuchstaben 10/10 h, Kleinbuchstaben 7/10 h, Strichbreite 1/10 h). Auswählbar in der Schriftliste (Leiste, Text-Dialog, Eigenschaften, Bemaßung, Raum); keine Installation nötig, Bildschirm und PDF sehen auf jedem Rechner gleich aus. Enthalten: A–Z, a–z, 0–9, Umlaute, ß, Ø ø Ω µ ° ± ² ³ € und gängige Sonderzeichen. Im DXF-Export bleibt es ein normaler Text

## 1.1.5
- Fix: **Block auflösen (Sprengen) behält Attribute:** Attribute bleiben Attributdefinitionen (Tag, Beschriftung, Größe, Lage); der aktuelle Wert wird zur Vorgabe. So lässt sich ein aufgelöster Block ändern und wieder zum Block machen (vorher wurden die Attribute zu normalen Texten)
- Fix: **Griffe an Linien:** Beim Ziehen eines Linien-Endpunkts am Griff funktionieren jetzt Ortho (relativ zum anderen Ende) und der Objektfang inkl. Fangmarker, auch der **Schnittpunktfang mit kreuzenden Linien** (Linie lässt sich exakt auf eine andere Linie kürzen/verlängern) (vorher fehlten Ortho und die Anzeige des Fangpunkts)
- Fix: **Mehrere Monitore (Windows):** Die Menüs der oberen Menüleiste öffnen sich jetzt auf dem Monitor, auf dem das Programmfenster liegt (vorher erschienen sie auf dem Hauptbildschirm, sobald das Fenster auf einem zweiten Monitor stand). Dasselbe gilt für das automatische Ausweichen des Dialogs „Schriftkopf-Vorlage“
- Änderung: **Hintergrund-Vorgaben im Farbdialog:** Die Auswahl der Hintergrundvorgaben (Standard, Weiß, Schwarz, Dunkelgrau, Hellgrau, Blau, Beige) gibt es jetzt zusätzlich im Dialog *Einstellungen › Hintergrund Modell… / Hintergrund Layout…* (Feld „Vorgabe“, mit eigener Farbwahl darunter). Das Feld „Hintergrund“ in der oberen Werkzeugleiste bleibt unverändert erhalten
- Änderung: **Hintergrund Modell… / Hintergrund Layout…** wandern von „Ansicht“ nach „Einstellungen“
- Änderung: **Menü „Einfügen“:** alle Bemaßungen (Längen-, Radius-, Durchmesser-, Ketten-, Winkelbemaßung) stehen jetzt im Untermenü **Bemaßung**
- Änderung: Der Menüpunkt **Projekt › Einpolige Darstellung mit auswerten** entfällt – die Option steht (wie bisher) im Dialog „Dokumentation erzeugen / aktualisieren…"
- Änderung: **Menü „Bearbeiten“ übersichtlicher:** neue Untermenüs **Kopieren** (Kopieren, Kopieren mit Basispunkt, Kopieren präzise) und **Manipulator** (ein/aus, versetzen, zentrieren) neben dem bestehenden **Ausrichten**; die Einträge sind logisch gruppiert: Rückgängig/Wiederholen › Zwischenablage (Ausschneiden, Einfügen, Duplizieren) › Ändern (Verschieben, Drehen, Skalieren, Spiegeln, Strecken, Reihe) › Versatz, Länge, Stutzen, Brechen, Abrunden, Fase, Ausrichten, Manipulator › Eigenschaften, Übertragen, Suchen, Messen › Schnellauswahl, Alles markieren › Löschen

- Änderung: **Menü „Einstellungen“** statt „Sprache": enthält jetzt **Sprache** (Deutsch / English / Español), **Farbschema** und **Schriften verwalten…** (vorher unter „Ansicht“, obwohl sie die Oberfläche und nicht die Zeichnung betreffen). „Ansicht“ enthält nur noch Dinge, die die Darstellung der Zeichnung betreffen
- Änderung: Programmversion 1.1.5 (Info-Fenster, Installer)

## 1.1.4
- Neu: **Windows-Installer auch auf Spanisch** (zusätzlich zu Deutsch und Englisch; Sprachwahl beim Start des Installers)
- Fix: **Schriftkopf-Tags für den Titel englisch benannt:** Die drei Titelteile heißen jetzt auch in der Dokumentation `TITLE1`, `TITLE2`, `TITLE3` (die deutschen Namen `TITEL1`..`3` funktionieren weiterhin als Alias). Die Beschreibung der Berichtsseiten liest nun auch `TITLE1`..`3` (vorher nur `TITEL1`..`3`)
- Fix: **Block einfügen legt fehlende Layer an:** Verwendet ein Block (oder die Ebene, auf der er landet) einen Layer, den die Zeichnung nicht hat, wird er beim Einfügen angelegt und erscheint in der Layerverwaltung – Farbe/Stärke aus der Layer-Vorlage, sonst aus dem Block. Vorhandene Layer bleiben unverändert
- Neu: **Layer übernehmen und Layer-Vorlage:** Im Layer-Dialog gibt es „Aus Datei übernehmen…“ (Layer samt Farbe/Stärke aus einer anderen Zeichnung oder einem Projekt in die aktuelle Zeichnung kopieren; vorhandene Layer bleiben, bei abweichender Farbe wird einmal gefragt), „Als Vorlage speichern“ (alle Layer der aktuellen Zeichnung gelten künftig für neue Zeichnungen) und „Vorlage zurücksetzen“. Bestehende und geöffnete Dateien werden nie verändert. (Hintergrund: Layerfarben gehören zur Zeichnung, ein Block bringt nur den Layernamen mit)
- Neu: **Block-Varianten (wie in EPLAN):** Ein Block/Gerät kann mehrere Varianten enthalten, z. B. dieselbe Steckdose in vier Ausrichtungen mit jeweils passend platzierten Funktionstexten. Anlegen: Zeichnung markieren › *Blöcke › Variante zu Block hinzufügen…* › Basispunkt klicken › Blockdatei wählen und Variantennamen eingeben (die Datei wird direkt ergänzt). Wählen: beim Einfügen und per Doppelklick/*Attribute bearbeiten* im Feld **Variante**. Attributwerte, Geräteeinstellungen und Verknüpfungen bleiben beim Wechsel erhalten, frei verschobene Textpositionen der alten Variante werden zurückgesetzt. Zusätzliches Drehen bleibt möglich (Texte stehen dabei nie auf dem Kopf). Blöcke ohne Varianten und alte Dateien bleiben unverändert; schon platzierte Geräte übernehmen später hinzugefügte Varianten beim Öffnen ihres Dialogs
- Neu: **Texte und Attribute in Blöcken stehen nie auf dem Kopf:** Wird ein Block (z. B. ein Installationssymbol im Gebäudeplan) so gedreht, dass ein Text auf den Kopf käme (Textwinkel zwischen 90° und 270°), wird der Text um 180° umgedreht und sein Ankerpunkt gespiegelt – er bleibt lesbar und auf derselben Seite des Symbols. Senkrechte Texte (90° / 270°) bleiben erlaubt. Gilt für freie Texte und Attribute im Block; Geräte-Masken (IND/TYP/PER …) blieben schon immer waagerecht. Keine neue Einstellung nötig
- Fix/Neu: **Strecken bei Wänden:** Wände lassen sich mit „Strecken“ (`STR`, überkreuzendes Fenster) wie Polylinien strecken – Eckpunkte im Fenster wandern mit. Türen und Fenster, deren Mittelpunkt im Fenster liegt, werden jetzt mitgenommen (früher blieben sie stehen und hingen dann frei im Raum)
- Neu: **Spanische Oberfläche** (Menü Sprache › Español), übersetzt von AnabasaSoft (Pull Request #6), von uns an den aktuellen Stand angepasst: Sprache wird gespeichert, fehlende spanische Texte erscheinen auf Englisch (statt Deutsch), Test auf gleiche Schlüssel und Platzhalter in allen drei Sprachen. Auch die F1-Übersicht ist ins Spanische übersetzt, Datumsangaben erscheinen spanisch als TT/MM/JJJJ
- Änderung: **alle bisher fest im Programm stehenden deutschen/englischen Meldungen** (Statuszeile, Hinweise, Abfragen, Menüs der Ansichtsfenster usw., rund 300 Texte) stehen jetzt im Übersetzungswörterbuch (Schlüssel `txt.NNNN`) und sind in Deutsch, Englisch und Spanisch vorhanden; ein Test stellt sicher, dass kein Text mehr fest im Code steht und alle Platzhalter stimmen
- Fix: **„Wände verbinden“, wenn eine Wand eine andere schon an einem Ende berührt** (z. B. Winkel, dessen eines Ende bereits an der Wand liegt): es wurde das bereits angeschlossene Ende „verbunden“ (ohne sichtbare Änderung) und das freie Ende blieb mit Lücke und Zwischenstrich stehen. Jetzt wird das noch freie Ende angesetzt
- Fix: **„Wände verbinden“ an bestehende Winkel / zusammenhängende Räume:** Läuft eine Wand in der Verlängerung eines Winkels weiter (z. B. nach unten an der Ecke eines L), wurde sie früher über den Winkel zurück mit dessen anderem Ende verschmolzen und die Verbindung scheiterte oder wurde unsinnig. Jetzt werden alle vier Endkombinationen geprüft, Verbindungen, die über die Wand zurücklaufen, werden verworfen, und die Wand wird als T-Anschluss auf die Ecke bzw. Mittellinie gesetzt – ohne Zwischenstriche
- Fix: **ESC beim Zeichnen von Wand oder Raum** verwirft die angefangene Wand bzw. den angefangenen Raum und lässt das Werkzeug aktiv – man kann sofort die nächste Wand ziehen; erst ein zweites ESC (nichts in Arbeit) schaltet zurück auf Auswahl. Bisher wurde die angefangene Wand beim ESC angelegt und das Werkzeug beendet
- Änderung: Programmversion 1.1.4 (Info-Fenster, Installer)

## 1.1.3
- Neu: **Projekt › „Einpolige Darstellung mit auswerten“** (Häkchen, auch im Dialog „Dokumentation erzeugen“): Ist es gesetzt, werden einpolige Symbole wie normale gezählt (Listen, Nummerierung, Prüfung, Netz, SPS), sodass auch reine Einpol-Projekte Listen liefern. Ohne Häkchen bleibt alles wie bisher (nie mitgezählt). Die Einstellung wird je Projekt gespeichert.
- Neu: **3D-Teile mit „Strecken“ größer/kleiner machen** (derselbe Befehl wie in 2D: Menü Bearbeiten › Strecken / `ST`): 3D-Objekte wählen, Basispunkt an der zu verschiebenden Seite klicken (z. B. Oberkante des Schranks), Zielpunkt klicken oder Abstand tippen (z. B. `200` – Richtung der Maus, `-200` kehrt um). Große Teile (Korpus, Tür, Seitenwände) werden länger/kürzer, kleine Teile an dieser Seite wandern mit, der Rest bleibt. Nicht streckbar: Körper auf Arbeitsebenen, Kugeln, vereinigte Körper, Körper mit Ausschnitten.
- Fix: **Blattwechsel bei geöffneter 3D-Ansicht** brach ab mit `TclError: window ".!canvas" isn't packed`; die 3D-Ansicht wird jetzt vor dem Wechsel sauber geschlossen bzw. die Anzeige korrekt verankert.
- Neu: **3D-Objekte lassen sich mit Strg+C / Strg+X / Strg+V auch auf ein anderes Blatt kopieren:** in der 3D-Ansicht hängt die Kopie nach Strg+V an der Maus (mit Objektfang) und wird mit Klick abgesetzt. Fix: Beim Einfügen in der 2D-Ansicht lag ein 3D-Körper falsch (der Bezugspunkt war 0/0)
- Neu: **3D – exakter Abstand beim Verschieben:** Beim Ziehen am Achsenpfeil einfach die Zahl tippen (z. B. `300`, Rücktaste löscht, `-` = Gegenrichtung) und mit Enter übernehmen; ebenso nach einem Klick auf den Pfeil oder über die Eingabezeile
- Neu: **3D – Objektfang beim Verschieben und Platzieren auch mit den Kantenmitten des bewegten Körpers** (bisher nur mit dessen Ecken); die Kantenmitten bestehender Körper wurden schon gefangen
- Fix: **Verschobene Maskentexte (IND, MAN, TYP, PER, Polzahl) bleiben beim „Gerät erstellen“ an ihrer Position** (sie sprangen vorher auf die Standardlage zurück); ein späteres Verschieben am platzierten Gerät überschreibt die Vorgabe
- Neu: **F1 öffnet eine Übersicht aller Tastenkürzel, Maus-Aktionen und Befehle** (scrollbar, mit Suchfeld; auch Hilfe › Tastenkürzel und Befehle). Die Befehlsliste wird aus der Befehlstabelle des Programms erzeugt und bleibt dadurch vollständig
- Neu: Generator `tools/make_symbols_einpolig.py` für **einpolige Symbole** (Ordner „12 Single-pole“, Attribut POLE für die Polzahl, Attribut STRICH für den Polstrich „/“ (leer = ohne Strich), Häkchen „Einpolige Darstellung“ schon gesetzt); schreibt nur in einen eigenen Ausgabeordner
- Neu: **Polzahl bei eigenen einpoligen Geräten** (Feld „Polzahl“ im Gerätedialog, z. B. 3 oder 3+N, Anzeige genau wie getippt über der Kennzeichnung)
- Neu: **Einpolige Darstellung als Zweitdarstellung:** Häkchen „Einpolige Darstellung“ im Dialog von Gerätemaske, Block, Klemme und Kabel. So markierte Symbole zählen in keiner Liste (Geräte-, Stück-, Klemmen-, Kabel-, SPS-Liste), nicht im Netz, nicht in Querverweisen, nicht in der Projektprüfung und nicht in der Auto-Nummerierung – dasselbe Gerät ein- und mehrpolig zu zeichnen wirft nichts doppelt aus
- Neu: **Wände, Türen und Fenster für Gebäudegrundrisse** (Einfügen › Wand / Tür in Wand / Fenster in Wand): Wandstärke und Lage der Linie einstellbar, eigene Ebene „Wände“, Gehrungsecken, Objektfang auf allen Wandkanten; Türen und Fenster sind eigene, normale Objekte (per Klick in die Wand gesetzt, mit Griffen verschieb- und in der Breite änderbar, Doppelklick = nur deren Maße, Scharnierseite und Öffnungsrichtung), eine Tür schneidet die Lücke automatisch in die Wand
- Neu: **Wände verbinden** (zwei Wände anklicken › Einfügen › Wände verbinden): beide werden zu einer Wand mit Gehrungsecke, Mittellinien bis zum Schnittpunkt verlängert oder gekürzt
- Neu: **Wände schraffieren** direkt im Wanddialog (Doppelklick) oder per Rechtsklick › Wand schraffieren: schräg oder Kreuz, Linienabstand einstellbar, Türöffnungen bleiben frei
- Neu: **Knopf „Wände verbinden“** in der Werkzeugleiste: erste und zweite Wand anklicken, sie werden sofort zu einer Wand mit Gehrungsecke
- Neu: Wandschraffur auch als **Vollfläche** (ausgefüllt); Standard-Linienabstand 180 mm
- Fix: Schraffur lief durch Türen und Fenster; Türen und Fenster auf der Wandlinie (Lage „links/rechts“) wurden teils nicht in der Wand erkannt und schnitten keine Lücke
- Änderung: **Das separate Fenster „Maßtext ändern“ entfällt:** Doppelklick auf eine Bemaßung öffnet wieder deren Eigenschaften (mit Feld „Angezeigter Text“, gemessenem Wert und „Messwert wiederherstellen“, Pfeilgröße, Endstück …); der Text steht auch im Eigenschaftenfenster (Strg+1)
- Fix: **Eigenschaftenfenster bei Bemaßungen:** Texthöhe, Schriftart und Pfeilgröße lassen sich wieder einstellen (die Felder waren für Bemaßungen gesperrt)
- Neu: **Endstück der Bemaßung wählbar:** Pfeil oder **diagonaler Strich** (Eigenschaftenfenster, Eigenschaften-Dialog und Werkzeugleiste); Schriftart der Maßzahl einstellbar
- Neu: **Nachkommastellen der Bemaßung** einstellbar (0 bis 6): im Eigenschaftenfenster (Strg+1, auch für mehrere Bemaßungen gleichzeitig) und per Rechtsklick auf die Bemaßung › Nachkommastellen
- Neu: **Türmodelle:** einflügelig, Doppeltür (zwei gleiche Flügel), Doppeltür mit einem größeren Flügel (Anteil einstellbar, Seite umschaltbar) und Rolltor (gestrichelt in der Wandöffnung). Beim Wählen von „Tür“ / „Fenster“ öffnet sich zuerst das Eigenschaftsfenster (Modell, Maße, Anschlag), die Werte gelten für alle folgenden Klicks; Doppelklick auf eine gesetzte Tür ändert sie nachträglich
- Neu: **Räume** (Einfügen › Raum, Knopf „Raum“, Befehl `RAUM`): die Eckpunkte des Raums anklicken (beliebig viele, auch L-förmige Räume; Klick auf den ersten Punkt schließt), Raumnummer und Raumbezeichnung eintragen – die Fläche in m² wird automatisch berechnet. Der Kasten bleibt unsichtbar, sichtbar ist nur die Schrift (Nummer, Bezeichnung, Fläche); ein Klick auf die Schrift zeigt den Kasten mit Eckgriffen, mit denen sich die Raumgröße beliebig ändern lässt (die Fläche rechnet sich neu); der Mittelgriff verschiebt nur die Schrift, Doppelklick öffnet Nummer/Bezeichnung. Schriftart (auch fett) und Schrifthöhe im Raum-Dialog einstellbar. Eigene Ebene „Räume“, ausgegeben in PDF und DXF als Text
- Neu: **Wand schließen:** dieselbe Wand beim Verbinden zweimal anklicken (oder Rechtsklick › Wand schließen) verbindet Anfang und Ende mit sauberer Gehrungsecke
- Fix: **Türen und Fenster schnitten ihre Lücke und Schraffur nur im ersten Segment einer Wand richtig** (in allen weiteren Segmenten, z. B. bei Räumen aus einer Wand, lief die Schraffur durch die Tür)
- Neu: **Wände bilden automatisch eine gemeinsame Kontur:** wo sich Wände berühren, kreuzen oder überlappen, entfallen Wandflächen, Endkappen und Schraffur im Inneren der anderen Wand (T-Anschlüsse, Kreuzungen, Überstände)
- Neu: **T-Anschluss mit „Wände verbinden“:** liegt das Ende einer Wand vor oder in der Mitte einer anderen, wird es auf deren Mittellinie verlängert bzw. gekürzt
- Fix: **Ortho** gilt jetzt auch beim Ziehen von Wand- und Polylinienpunkten an den Griffen (relativ zum Nachbarpunkt)
- Fix: **„Wände verbinden“** blieb nach dem ersten Klick hängen (der Klick wurde auf den Objektfang gezogen und traf wieder die erste Wand); jetzt zählt die tatsächliche Klickposition, die zweite Wand muss eine andere sein, danach kehrt das Werkzeug zur Auswahl zurück
- Fix: liegen mehrere Wände übereinander, schneiden Tür und Fenster jetzt in alle (vorher blieb die Schraffur der anderen Wand stehen)
- Änderung: die Ebene „Wände“ hat standardmäßig die Farbe #c29bff
- Änderung: Programmversion 1.1.3 (Info-Fenster, Installer)
- Neu: **Schranktüren pro Viewport ausblenden** (Rechtsklick auf den Viewport › 3D-Ansicht in diesem Viewport › Schranktüren ausblenden): Tür, Türgriff und Schloss verschwinden nur in diesem Viewport; derselbe Schrank erscheint so in einem Layout mit und ohne Tür, ohne ihn doppelt zu zeichnen. Gespeichert mit dem Projekt, wirkt auf Objektfang und PDF

## 1.1.2
- Neu: **Zwischen Viewports wechseln**: in der Viewport-Ansicht wechselt ein Doppelklick in einen anderen Viewport direkt dorthin (wie in AutoCAD), ein Doppelklick außerhalb verlässt die Viewport-Ansicht; so lassen sich mehrere Ansichten desselben 3D-Modells im Layout einzeln einstellen
- Änderung: **Linux-Paket (.deb) mit vollständigen Programminfos**: Beschreibung „2D/3D-CAD für Elektrotechnik“, Open Source unter MIT-Lizenz (AppStream-Metadaten, Copyright-Datei), Projektseite GitHub, Kategorie Elektronik, installierte Größe; dieselben Metadaten im AppImage; Metadaten verweisen auf den Paketnamen (`katiecad`), damit die Paketverwaltung Name, Icon und Lizenz zuordnet; Icon in den AppStream-Metadaten eingetragen; das Paket aktualisiert den Software-Katalog bei Installation/Entfernung selbst
- Neu: **Klemmen (und Geräte-Masken) mit „anzeigen“-Haken je Feld** (IND, MAN, TYP, PER, NUM): ausgeblendete Felder bleiben für Listen und Auswertung erhalten, erscheinen aber nicht in der Zeichnung; die übrigen rücken ohne Lücke nach
- Fix: **Projekt als DXF exportieren** brach mit „Es konnte keine Seite erzeugt werden“ ab (seit den Schriftarten in 1.1.1 bekam die DXF-Seite Schrift-Parameter, die sie nicht kannte); die Meldung nennt jetzt außerdem den eigentlichen Grund
- Neu: **Windows-Installer mit KatieCAD-Banner**: Willkommens- und Abschlussseite zeigen Maskottchen und Logo, die übrigen Seiten das Maskottchen oben rechts (mehrere Größen für hohe Bildschirmauflösung), eigener Willkommenstext, Herausgeber- und Support-Links; Bilder aus `installer/KatieCAD_Setup_Banner.png` per `tools/make_installer_images.py`
- Neu: **Linux-AppImage**: das Programm als eine einzelne, direkt startbare Datei (`KatieCAD-<Version>-Linux-x86_64.AppImage`), ohne Ordner und Installation; wird vom Release-Workflow zusammen mit .deb und .tar.gz gebaut (`installer/build_appimage.sh`)
- Änderung: **Mindestgröße des Hauptfensters** (1010 × 600 Pixel, auf kleinen Bildschirmen bis zur Bildschirmgröße); das Fenster lässt sich nicht mehr so klein ziehen, dass das Programm unbedienbar wird
- Änderung: **Viewport-Ansicht rastet beim Drehen** (mittlere Maustaste, Viewcube) bis 4° neben Vorne/Hinten/Links/Rechts/Oben/Unten exakt ein, damit Bemaßungen im Layout echte Längen zeigen
- Fix: **Rechtsklick im Layout über einem Viewport** zeigte nur das Viewport-Menü, auch bei Bemaßungen/Texten darauf (kein Verschieben/Kopieren mit Basispunkt); jetzt öffnet sich das Menü des Objekts unter dem Mauszeiger, das Viewport-Menü hat zusätzlich Verschieben/Kopieren
- Fix: **Schrank ohne Tür und ohne Montageplatte** war bei „Verdeckte Kanten ausblenden“ ein geschlossener Quader; er ist jetzt vorne offen (Vorderseite aus dem Grundriss, auch gedreht/gespiegelt)
- Neu: **Maßtext ändern**: Doppelklick auf eine Bemaßung bzw. Rechtsklick › „Maßtext ändern…“ (Befehl `MASSTEXT`) öffnet einen eigenen Dialog für einen beliebigen Text (z. B. 150), `<>` = Messwert, mit Knopf „Messwert wiederherstellen“
- Neu: **Objektfang im Layout auf Viewport-Inhalt** (2D: alle Fangarten, 3D: Ecken, Kantenmitten, Zentren, ohne den Viewport zu aktivieren); **Bemaßungen im Layout** innerhalb eines Viewports zeigen den **Modellwert** statt Papier-mm
- Neu: **Verschieben/Kopieren von Punkt zu Punkt in 3D**: Basispunkt (z. B. Ecke) und Zielpunkt klicken, beide rasten auf Ecken, Kantenmitten und Zentren ein, mit gestrichelter Vorschau; Rechtsklick-Menü mit „Verschieben/Kopieren mit Basispunkt“; Befehle V/M/CO und Menü Bearbeiten gelten im 3D-Fenster jetzt räumlich; neuer Knopf in der 3D-Leiste
- Neu: **Viewcube und „Verdeckt“-Knopf im Layout**: ausgewählter/aktiver 3D-Viewport zeigt oben rechts den Viewcube (Flächenklick = Standardansicht, Pfeile, freies Drehen) und einen Knopf zum Ausblenden verdeckter Kanten; nur am Bildschirm, nicht im Druck/PDF
- Änderung: **Speichern-Fragen** bei ungespeicherten Änderungen (Öffnen, Beenden, Projekt öffnen/erstellen/schließen) nennen jetzt bei einem Projekt Projektname und Blatt und sagen, dass bei „Nein“ die Änderungen verloren gehen
- Neu: **Meldungsfenster im Design des Programms** (Farbschema, Ja/Nein/Abbrechen, J/N-Tasten, Enter/Esc) statt der Systemfenster
- Änderung: **Datei › Neu** fragt immer nach: bei ungespeicherten Änderungen „Änderungen speichern?“ (Ja/Nein/Abbrechen), sonst eine klare Bestätigung (Standard: Nein); in einem Projekt wird beim Klick auf Neu das **gesamte Projekt geschlossen** (vorher Frage „Änderungen im Projekt speichern?“), Blätter verwaltet man nur über die Seitenleiste
- Neu: **Eigene Menüleiste jetzt auch unter Windows**: sieht überall gleich aus und folgt dem Farbschema (die Windows-Menüleiste war immer weiß); macOS behält seine native Menüleiste; mit der Umgebungsvariable `KATIECAD_NATIVE_MENU=1` lässt sich die native Leiste erzwingen
- Fix: Info-Fenster zeigte links neben dem Maskottchen einen dünnen Strich (1 Pixel Rand in `KatieCAD_Maskottchen.png`); entfernt
- Fix (Linux): **Untermenüs der Menüleiste** (Ansicht › Farbschema, Werkzeugleisten platzieren, auch verschachtelt) ließen sich nicht öffnen; sie öffnen jetzt per Maus (Überfahren/Klick) und Tastatur (→ ← ↑ ↓, Enter, Esc); die Menüleiste folgt dem Farbschema
- Neu: Info-Fenster zeigt im **hellen Farbschema** den Schriftzug mit dunklem „Katie“ (Datei `KatieCAD_Banner_dunkel.png`); Violett und Schwarz behalten den hellen Schriftzug
- Änderung: **Zeichnungshintergrund (Modell und Layout) ist eine Programmeinstellung** und steht nicht mehr in der Zeichnungs-/Projektdatei; fremde Dateien öffnen mit dem eigenen Hintergrund, alte Dateien bleiben lesbar
- Neu: **Farbschema** (Ansicht › Farbschema): Violett (Standard), Schwarz und Hell für Menüs, Leisten, Seitenleisten und Dialoge; wirkt sofort und wird gespeichert
- Neu: **3D-Körper verschmelzen** (Menü 3D, `3DVERSCHMELZEN`, Rechtsklick): mehrere Körper per Boolescher Vereinigung zu einem Körper, Innenkanten und Überlappungen verschwinden, Bohrungen bleiben, wird gespeichert, lässt sich erneut mit weiteren Körpern verschmelzen
- Neu: **Hersteller-Feld `MAN`** in der Gerätemaske (Reihenfolge IND, MAN, TYP, PER, REF); Spalte *Hersteller* in der Geräteliste; die Stückliste nutzt MAN (sonst den Bauteilkatalog) und trennt gleiche Typen verschiedener Hersteller. Alle Symbole bekommen MAN über `tools/symbole_man_ergaenzen.py`
- Neu: **Verdeckte Kanten ausblenden** in der 3D-Ansicht (Knopf in der 3D-Leiste): Körper wirken massiv, Kanten dahinter verschwinden, Schränke sind eindeutig lesbar; Schrank ohne Tür ist vorne offen (Montageplatte sichtbar)
- Neu: **Verdeckte Kanten im Layout und PDF**: Einstellung pro Viewport (Rechtsklick › 3D-Ansicht), wird mit dem Projekt gespeichert und im PDF ausgegeben
- Neu: **Klemmen und Kabel** haben ebenfalls das Feld `MAN` (Klemmenplan, Kabelplan, Geräteliste, Stückliste)
- Änderung: Spaltentitel in den Listen verständlich: *ID* statt IND, *Typenbezeichnung* statt TYP, *Leistung* statt PER (Klemmleiste (ID)); auf den Zeichnungen bleiben die Kürzel
- Versionssprung auf 1.1.2

## 1.1.1
- Neu: **Projekt › Listen als Excel-Datei exportieren…** – Auswahl der Listen, eine .xlsx mit einem Tabellenblatt je Liste (ohne Zusatzbibliothek)
- Neue Symbole: Kategorie „11 Installation“ (Steckdose 1-/2-polig, mit Schutzkontakt, CEE 4-/5-polig, Leuchte) und Not-Halt (1- und 2-kanalig)
- Neu: **Von Layer** für Farbe und Stärke – Haken „Von Layer“ und Knopf im Farbdialog, „Von Layer“ in der Stärke-Auswahl der Leiste, im Eigenschaften-Fenster und in der Eigenschaftenpalette
- Neu: **Ausrichten an zwei Punkten** (`AUSRICHTEN` / `ALIGN` / `AL`) wie in AutoCAD: Quell-/Zielpunkte, Verschieben, Drehen und optional Skalieren, mit Vorschau; die bisherigen Kanten-Befehle heißen weiter `AUSLINKS`, `AUSRECHTS`, `AUSOBEN`, `AUSUNTEN`, `AUSMITTEH`, `AUSMITTEV`
- Objektfang **Schnittpunkt** findet jetzt auch Schnitte von Linien, Rechteck- und Polylinienkanten mit **Kreisen und Bögen** sowie von Kreisen/Bögen untereinander (bisher nur Linie × Linie)
- Fix: Das Fenster „Attribute bearbeiten“ (Gerät einfügen/ändern) wird bei vielen Anschlüssen (z. B. SPS-Baugruppe mit 16 Kanälen) nicht mehr höher als der Bildschirm: Die Liste ist **scrollbar**, OK/Abbrechen bleiben sichtbar
- Neu: **Eigene Schriften** (Ansicht › Schriften verwalten…) – installierte TrueType/OpenType-Schriften wählbar, echte Zeichenbreiten, Einbettung in PDF
- Neu: 3D-Rechtsklickmenü **Kopieren** – Schaltschrank oder beliebige 3D-Körper kopieren; die Kopie hängt mit Vorschau und Objektfang an der Maus und wird per Klick abgesetzt
- Suchen und Ersetzen: neuer Bereich **Nur Auswahl** – sucht und ersetzt nur in den markierten Objekten (beim Öffnen mit Markierung schon voreingestellt)
- Info-Fenster: Der Titeltext „KatieCAD“ ist durch den **Schriftzug-Banner** ersetzt (Datei `KatieCAD_Banner.png`, ohne die Datei erscheint wie bisher der Text)
- Versionssprung auf 1.1.1

## 1.1.0
- Suchen und Ersetzen über das ganze Projekt (alle Blätter); Doppelklick auf einen Treffer springt zum Objekt
- Eigenschaften übertragen (Layer, Farbe, Linientyp, Stärke, Texthöhe) von einem Objekt auf andere
- Layerfenster: „Bereinigen“ löscht alle nicht verwendeten Layer (im Projekt über alle Blätter)
- Messen zwischen zwei Punkten (Befehl `MESS` / `DI`): Abstand, dX, dY, Winkel
- Abrunden (`ABRUNDEN` / `F`) und Fase (`FASE`) an Ecken zweier Linien
- Neue Elemente Ellipse und Spline mit eigenen Zeichenwerkzeugen (Einfügen-Menü, Werkzeugleiste, Befehle `ELLIPSE`, `SPLINE`), Griffe, Drehen/Skalieren/Spiegeln, Strecken, Speichern/Laden, DXF-Export als Polylinie
- Winkelbemaßung aus 3 Punkten oder 2 Linien (Befehle `WINKEL`, `WINKELLINIEN`), Griffe, Skalieren/Spiegeln/Drehen
- Fix: Ein Rechteck verzerrte sich beim Drehen um beliebige Winkel (nur zwei Ecken wurden gedreht). Es wird jetzt zur Polylinie; bei 90°-Schritten bleibt es ein Rechteck
- Abrunden und Fase auch durch Anklicken von Rechtecken und Polylinien (Ecke = nur diese Ecke, Kante = alle Ecken)
- Versatz (`VERSATZ` / `O`) für Linien, Kreise, Bögen, Rechtecke und Polylinien
- Schnellauswahl (`QS`) nach Objektart, Layer, Farbe und Linientyp
- Kettenbemaßung (`KETTE`)
- Neue Berichte: Verbindungsliste, Stückliste (mit Bauteilkatalog für Hersteller, Bestellnummer, Beschreibung), Querverweisliste, Potenzialübersicht, Steckerübersicht, Etikettenliste, Revisionsübersicht (alle auch als CSV)
- Projekt › Bauteilkatalog…; Projekt › Geräte automatisch nummerieren (`NUMMERIEREN`)
- Werkzeugleiste mit Symbolen statt Texten: Zeichenwerkzeuge in Lila, Elektro-Werkzeuge in Rot; der Name erscheint als Hinweis, wenn die Maus kurz auf dem Symbol ruht; das aktive Werkzeug ist hervorgehoben (ohne Pillow bleiben die Texte)
- Suchen und Ersetzen als Symbol in der Werkzeugleiste
- „Block als Datei speichern“ und „Gerät als Datei speichern“ zusammengeführt: ein Eintrag „Block/Gerät als Datei speichern…“ (Menü Blöcke)
- Neue Symbolkategorie „10 PLC“ (SPS): Digital-/Analog-Ein- und -Ausgangsbaugruppen, CPU und Einzelkanäle; jede trägt das unsichtbare Attribut `SPS` (CPU/DI/DO/AI/AO) und als Pin-Namen die Kanaladresse – Grundlage für die spätere SPS-Liste
- SPS: Beschriftung der Kanal-Pins an den SPS-Baugruppen steht jetzt links neben der Anschlusslinie; Zusatzfelder (unsichtbare Attribute) Steuerung `STATION`, Steckplatz `PLATZ`, je Kanal Symbol `VPn_SYM` und Kommentar `VPn_KOM`
- Neue **SPS-Liste** (E/A-Liste: Steuerung, Baugruppe, Platz, Art, Adresse, Datentyp, Symbol, Kommentar, Anschluss, Fundstelle), auch als CSV
- Neues Elektro-Werkzeug **Funktionstext** (`FTEXT`): mehrzeiliger Text auf dem Layer „F-Text“; die Geräteliste und der Klemmenplan zeigen ihn ganz rechts in der Spalte „Funktion“ bei allen Geräten/Klemmen hinter dem Einfügepunkt
- „Gerät aus Datei laden…“ (Elektro) ersetzt durch „Block/Gerät aus Datei laden…“ im Menü Blöcke (lädt die Datei in die Blockbibliothek)
- Zoom +, Zoom −, Zoom Grenzen und Reset als Symbole (Lupen, Pfeilkreise) in der Werkzeugzeile; die Beschriftung „Elektro:“ ist rot
- Menü Blöcke: Eintrag „Blockliste…“ entfernt (gleiche Funktion wie „Block/Gerät einfügen“; Strg+B und `BL` bleiben)
- Querverweis mit „Übergabe / extern“ verweist nirgendwohin und wird nicht angesprungen: gleicher Text (z. B. `L1`) beliebig oft möglich, ohne `L1.1`, `L2.1` …
- Länge ändern (`LAENGE`): Linienende anklicken, dann neues Ende klicken oder `+5` / `-5` / `=50` tippen; Werkzeugleisten-Symbol
- Ausrichten (links, rechts, oben, unten, Mitte horizontal/vertikal) im Menü Bearbeiten
- Manipulator (`MANIP`): Achsenkreuz an der Auswahl; Verschieben nur auf der gewählten Achse (Objektfang zählt nur in Achsrichtung), Abstand tippbar, freies Verschieben über das Quadrat
- 3D-Drahtmodell in der Hauptansicht (Werkzeugleiste „3D:“ hinter Elektro mit Symbolen, Menü 3D, `3D`): Drehen (Mitteltaste), Verschieben (Strg+Mitteltaste), Zoom, Ansichtswürfel mit Richtungspfeilen, Perspektive, Raster ein/aus; Rechtsklick-Menü und Doppelklick (Eigenschaften, Maße, Layer ausblenden); Fläche als Arbeitsebene wählen und darauf Kreis/Rechteck/Polylinie zeichnen, hochziehen oder als Bohrung/Tasche in den Körper schneiden; 2D-Formen per Z-Pfeil hoch- oder runterziehen; Quader, Zylinder, Kegel, Pyramide, Kugel direkt erzeugen; Maße nachträglich ändern (`3DMASS`); 3D-Bemaßung aus jeder Ansicht; 3D-Ansicht in Layout-Viewports (auch im PDF); 3D-Manipulator (X/Y/Z); 3D-Blöcke; reines Drahtmodell (ohne verdeckte Kanten)
- 3D, Runde 3: Beim Zeichnen mit Linie/Kreis/Rechteck/Polylinie wird die **Fläche unter dem Cursor automatisch erkannt** (blau hervorgehoben) und direkt darauf gezeichnet – Skizzen und Bemaßungen landen nicht mehr „im Raum“; neues Werkzeug **Linie** auf der Arbeitsebene (offene Skizze)
- 3D, Runde 5: **Grundwerkzeuge gelten in 3D** (Linie, Polylinie, Kreis, Rechteck, Bemaßung wirken automatisch auf der Arbeitsebene / als 3D-Bemaßung, doppelte Symbole entfallen); Abrunden auch **oben/unten** (Dialog); Manipulator mit eigenem **orangen Anfasser** zum Versetzen (2D und 3D)
- 3D, Runde 6: **2D-only-Funktionen** (Bogen, Ellipse, Spline, Stutzen, Brechen, Elektro-Werkzeuge, Länge, Abrunden/Fase, Versatz, Ausrichten) sind in der 3D-Ansicht **gesperrt (ausgegraut)**, statt aus 3D zu werfen; **Text im 3D-Modell** (Text-Werkzeug, Doppelklick zum Bearbeiten); **MESS/DI in 3D** misst den Abstand zweier Raumpunkte (inkl. dX/dY/dZ, ohne neue Bemaßung); **Seitenleisten-Knopf (☰)** mit festem Platz unten links in der Statusleiste (keine Werkzeugleiste mehr, bleibt bei ausgeblendeter Seitenleiste sichtbar); **3D-Zeichnen mit Eingabezeile** (x,y / Radius / Breite,Höhe / Länge<Winkel), **OFANG und ORTHO gelten in 3D**; **Schaltschrank-Block** (3D › Schaltschrank, `SCHRANK`) mit 11 Standardgrößen, Montageplatte mit/ohne, optionale Tür (mit Türgriff und Schloss, rechts/links wählbar) und Seitenwände, **Objektfang beim Einfügen und beim Verschieben im 3D-Raum** (Ecken rasten an vorhandenen Objekten ein), Sockel 100/150/200 mm und freien Maßen; **Farbwähler im KatieCAD-Design mit RAL-Classic-Palette** und Eingabe der RAL-Nummer (z. B. 5015), Hex- oder RGB-Wert sowie zweitem Reiter „Farbfeld“ (Farbton 0–360, Sättigung, Helligkeit) und drittem Reiter „ACI (AutoCAD)“ (Index 1–255, Eingabe der Nummer; DXF-Export nimmt die ähnlichste ACI-Farbe); **3D-Text liegt auf der gewählten Fläche** (Strichschrift, Höhe und Winkel im Dialog); Eigenschaften-Dialog passt sich dem Inhalt an (keine große leere Fläche bei 3D-Körpern); Fix: Rechtsklick-Menü in der 3D-Ansicht unter Linux (blitzte nur kurz auf); Fix: Symbole „Drehen“, „Kanten abrunden“ und „Manipulator versetzen“ der 3D-Leiste wurden beim Öffnen der 3D-Ansicht zu leeren Balken; Info-Fenster nennt jetzt auch die 3D-Funktionen; Eigenschaften-Dialog der Linie mit **Länge** (ändert den Endpunkt, Punkt 1 bleibt); Eigenschaften-Dialog des Rechtecks mit **Breite/Höhe** und Größenänderung ab Ecke oder **beidseitig um die Mitte**; Leisten oben/unten liegen zeilenweise ohne Lücken (je Zeile ein eigener Rahmen)
- 3D, Runde 4: **Auswahlrahmen** wie in 2D (cyan von links = komplett, grün von rechts = berührt); **3D-Drehen** um X/Y/Z (`3DDREHEN`); **senkrechte Kanten abrunden** (`3DABRUNDEN`); **Manipulator frei versetzbar** in 2D und 3D (`3DPIVOT`, Umschalt+Klick auf das Quadrat in 2D) und als Drehpunkt; Durchbrüche, die nicht von oben offen sind, in 2D **gestrichelt**; Bohrung landet im richtigen Körper, wenn mehrere Flächen in einer Ebene liegen
- 3D-Objektfang mit **sichtbaren Markierungen** (Endpunkt, Mitte, Zentrum, Raster) beim Skizzieren und Bemaßen
- 3D-Raster nutzt jetzt den Statusleisten-Schalter (Raster ein/aus, F7) und kann **punktiert** dargestellt werden
- Fix: Ein schneller zweiter Klick wurde als Doppelklick gewertet und im Zeichenmodus/bei Verschieben/Manipulator verschluckt bzw. öffnete den Eigenschaften-Dialog
- Fix: Flächenerkennung auch direkt auf Kanten/Ecken (Frontansicht: Linie exakt auf die Körperecke); Reihenfolge der Werkzeugleisten änderbar (Ansicht › Werkzeugleisten › Weiter nach vorn/hinten oder Griff auf eine andere Leiste ziehen)
- Fix: Seitenleiste ließ sich in der 3D-Ansicht nach dem Ausblenden nicht mehr einblenden
- Werkzeugleisten **je Fachbereich** (Werkzeug, Elektro, 3D) getrennt oben/unten/rechts andockbar, mit Zeilenumbruch bei schmalem Fenster
- 3D im Layout-Viewport: Das 3D-Symbol schaltet im Layout den gewählten Viewport auf 3D (statt die Layout-Fläche zu ersetzen); aktivierbar, mit mittlerer Maustaste drehbar
- Symbol-Werkzeugleiste lässt sich oben, unten oder rechts andocken (Griff ziehen oder Ansicht › Werkzeugleiste), Auswahl wird gespeichert
- Texte können **fett** sein (Textdialog, Eigenschaften, Eigenschaftenpalette „Arial fett“); auch im PDF (Helvetica-Bold)
- Klemmenplan: gleicher Funktionstext erscheint nur bei der ersten Klemme einer Leiste
- Manipulator: Beim Verschieben fängt der Objektfang nicht mehr an den bewegten Objekten selbst (dadurch ging Senkrecht nicht); der Schalter in der Werkzeugleiste bleibt gedrückt, solange der Manipulator aktiv ist
- Werkzeugleiste: „Länge ändern“ steht vor „Suchen und Ersetzen“; „Maske“ steht hinter „Funktionstext“
- Versionssprung auf 1.1.0

## 1.0.3
- Info-Fenster: Maskottchen links neben den Texten (Datei `KatieCAD_Maskottchen.png`)
- Info-Fenster lässt sich nur noch einmal öffnen (erneutes Öffnen holt das vorhandene nach vorn)
- Neues Tastenkürzel Strg+B: öffnet die Blockliste (Blockauswahl)
- Schriftkopf „Standard (eingebaut)“ entfernt (identisch mit „Example A3“); es gibt nur noch die Vorlagen aus dem Ordner title_blocks
- Linux: eigene Menüleiste ohne Grab statt der Tk-Menüleiste – aufgeklappte Menüs schließen sich bei Fokuswechsel, Klick daneben und ESC (Windows/macOS unverändert; alte Menüs mit `KATIECAD_NATIVE_MENU=1`)
- Querverweise: gleicher Name über mehrere Blätter wird als Kette aufgelöst (abgehend → nächstes Blatt, ankommend → vorheriges Blatt), `L1.1`/`L1.2` sind nicht mehr nötig
- Koordinatenfeld: Beschriftung um 0,1 mm kleiner (PDF-Druck wirkte dicker)
- Menü: „Stutzen“ und „Brechen“ stehen jetzt unter Bearbeiten statt unter Einfügen
- Schraffur wie in AutoCAD: ohne Auswahl direkt in einen umschlossenen Bereich klicken (kreuzende Linien erlaubt), mehrere Bereiche nacheinander
- Strecken: wurden Objekte vorher mit einem überkreuzenden Fenster markiert, entfällt das zweite Aufziehen; gestreckt werden nur die markierten Objekte
- Querverweis „abgehend West“ / „ankommend Ost“: Bezeichnung steht an der Pfeilspitze bzw. -basis, der Verweis dahinter
- Automatische Elektro-Layer: Geräte → E_DEVICES, Leitungen/Verbindungen/Querverweise → E_LINES, Kabel → E_CABLE, Klemmen → E_CLAMPS, einzelne Pins → E_PIN (statt Layer 0); Layer werden bei Bedarf angelegt
- Koordinatenfeld: Auswahl DIN A4 (6 × 4) oder DIN A3 (8 × 5, 395 × 252,59 mm) oder eigene Werte
- Querverweis: Texthöhen von Bezeichnung und Zielangabe einstellbar (Standard jetzt 2,5 / 1,5 mm), Texte per Griff verschiebbar, Position zurücksetzbar
- Dokumentation: Deckblatt, Inhaltsverzeichnis und Listen wahlweise in DIN A4 oder DIN A3 (Inhalte skaliert)
- Blattliste: mehrere Blätter markieren (Strg/Umschalt + Klick), gemeinsam verschieben und löschen
- Fix: „Dokumentation erzeugen“ zeigt Fehler jetzt in einem Fenster an und schreibt sie ins Log, statt still nichts zu tun
- Querverweis: Bezeichnung und Zielangabe stehen standardmäßig in einer Zeile nebeneinander
- Klemmen: Klemmennummer (NUM) von 1,0 auf 1,75 mm vergrößert
- Texte frei verschiebbar (gelbe Griffe) bei Klemmen, Masken, Kabeln, Pins und Geräteblöcken (je Exemplar); Rechtsklick › Textpositionen zurücksetzen
- Koordinatenfeld: Beschriftung bleibt im Druck innerhalb ihres Streifens

## 1.0.2
- Einbauort pro Blatt (Blatt-Eigenschaften, F2): erscheint im Schriftfeld (`EINBAUORT` / `PLACE`) und unterscheidet Geräte-, Klemmen- und Kabellisten
- Menü: „Block/Gerät einfügen“ steht über „Block erzeugen“
- Fix: Maßtext der Bemaßung stand versetzt und ist jetzt zentriert über der Maßlinie
- Radius-/Durchmesser-Bemaßung klarer benannt (DR / DD)
- Klemmenplan: Spalte „Klemme (NUM)“ zwischen „Anschluss oben“ und „Anschluss unten“, neue Spalte „Brücke“ mit Grafik für verbundene Klemmen (nur erste Klemme einer Brücke zeigt das Ziel)
- Klemmenplan: an Potentialschienen (PE, N, …) steht nur noch der Potentialname statt aller Klemmen
- Klemmenplan: jede Klemmleiste beginnt auf einem eigenen Blatt
- Klemmenplan-Blätter heißen „Klemmenplan <Klemmleiste>“ (z. B. „Klemmenplan X1“)
- Inhaltsverzeichnis: „Art“ und „Beschreibung“ sind jetzt Blatt-Eigenschaften (F2); Standard-Art bleibt „Schaltplan", der Kunde wird nicht mehr als Beschreibung verwendet
- Block-Browser: Symbolbibliothek erscheint nur noch einmal („Symbole“ / „symbols“); ein zweiter, älterer Eintrag „symbols“ wird ausgeblendet
- Fix Projektprüfung: Klemmen ohne eigene IND erben die Klemmleiste wie im Klemmenplan (keine falschen „mehrfach vergeben“-Fehler); gleiche Kennzeichen an verschiedenen Einbauorten gelten nicht als doppelt
- Info-Fenster: neuer Untertitel mit Bezug zur Elektrotechnik
- PDF-Import (Datei > PDF importieren…): Vektorlinien, Kreise, Text und Flächen, PDF-Layer werden zu KatieCAD-Layern (eigener Leser auf Basis von pypdf, BSD-Lizenz; die MIT-Lizenz bleibt unberührt)
- Bildimport (Datei > Bild importieren…): Bilder werden in der Zeichnung gespeichert, im PDF ausgegeben und beim DXF-Export als Datei neben die DXF geschrieben
- PDF-Export schreibt die KatieCAD-Layer als PDF-Layer (in Acrobat, Bluebeam, Browser-Viewern ein-/ausblendbar; wieder importierbar)
- Schraffur: Auswahlfeld (Linien/Vollfläche) mit Abstand und Winkel in einem Dialog statt Texteingabe
- Info-Fenster kompakter, passt sich dem Inhalt an
- Info-Fenster: Log-Button öffnet die Log-Datei im Editor (keine Reiter mehr)

## 1.0.1
- Kontaktspiegel für Hauptgeräte (rechts neben dem Symbol oder unter dem Relais), frei verschiebbar
- Projektprüfung: doppelte Geräte, Querverweise (mit „extern“), Klemmen, offene Anschlüsse
- Eigenschaftenfenster (Strg+1) für gemischte Auswahlen, auch im Rechtsklickmenü
- Skalieren und Spiegeln von Objekten, Blöcken und Geräten
- Ganzes Projekt als eine DXF-Datei exportieren (4 Blätter pro Zeile)
- Infofenster mit Änderungsprotokoll und Programmprotokoll
- Fix: Kabel gingen beim Blattwechsel verloren
- Fix: Rechtsklickmenü unter Linux/Wayland, Logo im Infofenster unter Linux
- Fix: macOS-Info zeigt die richtige Version

## 1.0.0
- Erstes Release: 2D-CAD, Blöcke, Projekte mit Blättern, Schaltpläne, Querverweise, Klemmen, Kabel,
  Reports, Schriftfeld-Automatik, DXF/DWG-Import und -Export, Installer für Windows, Linux und macOS
