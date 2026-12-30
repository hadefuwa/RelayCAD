# Symbol library

Basic symbols for electrical diagrams, ready to use in RelayCAD. Open them with
**Blocks > Insert block/device (I)**; the library appears there as **symbols**
(German UI: *Symbole*) with one sub-folder per category.

Deutsch: Grundsymbole für Stromlaufpläne. Zu finden unter **Blöcke > Block/Gerät einfügen (I)**
im Eintrag **Symbole**, je Kategorie ein Unterordner.

## Conventions

* Vertical orientation, 5 mm pole pitch, pins at +-7.5 mm (two-pin symbols).
* Every device symbol carries **one electrical mask** (IND / TYP / PER).
  Coils, motors, fuses, breakers, lamps etc. are *main devices*;
  contacts, push buttons and switches that belong to a coil or a control element are
  *auxiliary devices* (role "Hilfsgerät"), so that they refer to the main device with the
  same IND (e.g. coil `K1` and its contacts `K1`). Change the role with **Edit attributes** if needed.
* Pin numbering follows the usual contact designations (13/14 NO, 21/22 NC, 11/12/14 changeover,
  1..6 main contacts, A1/A2 coils, 95/96 overload contact).
* Line weight 0.35 mm, text height 2 mm.
* Placeholder values (`IND`, `TYP`, `PER`) are treated as "not filled in" by the lists.

## Symbols

### 01 Connections

| Name | Deutsch | Pins |
|---|---|---|
| Earth | Erde | PE |
| Chassis | Masse / Gehäuse | M |
| Fieldbus connector M8 | Feldbus-Steckverbinder M8 | 1, 2 |
| Fieldbus connector M12 | Feldbus-Steckverbinder M12 | 1, 2 |
| Fieldbus connector RJ45 | Feldbus-Steckverbinder RJ45 | 1, 2 |
| Fuse terminal | Sicherungsklemme | 1, 2 |
| Ground terminal | Schutzleiterklemme | PE1, PE2 |
| Double-deck terminal | Doppelstockklemme | 1, 2, 3, 4 |
| Cable gland | Kabelverschraubung | 1, 2 |

### 02 Contacts and switches

| Name | Deutsch | Pins |
|---|---|---|
| NO contact | Schließer | 13, 14 |
| NC contact | Öffner | 21, 22 |
| Changeover contact | Wechsler | 11, 12, 14 |
| NO contact 3-pole | Schließer 3-polig (Hauptkontakte) | 1, 2, 3, 4, 5, 6 |
| NO contact 4-pole | Schließer 4-polig | 1, 2, 3, 4, 5, 6, 7, 8 |
| Push button NO | Taster, Schließer | 13, 14 |
| Push button NC | Taster, Öffner | 21, 22 |
| Switch NO | Schalter (handbetätigt), Schließer | 13, 14 |
| Main switch 3-pole | Hauptschalter 3-polig (handbetätigt) | 1, 2, 3, 4, 5, 6 |
| Changeover contact 2-pole | Wechsler 2-polig | 11, 12, 14, 21, 22, 24 |
| Load-break switch 1-pole | Lastschalter 1-polig | 1, 2 |
| Load-break switch 3-pole | Lastschalter 3-polig | 1, 2, 3, 4, 5, 6 |
| Key switch NO | Schlüsselschalter, Schließer | 13, 14 |
| Key switch NC | Schlüsselschalter, Öffner | 21, 22 |
| Foot switch NO | Fußschalter, Schließer | 13, 14 |
| Foot switch NC | Fußschalter, Öffner | 21, 22 |
| Pull-cord switch NO | Zugschalter, Schließer | 13, 14 |
| Pull-cord switch NC | Zugschalter, Öffner | 21, 22 |
| Illuminated push-button NO | Leuchttaster, Schließer | 13, 14 |

### 03 Protection

| Name | Deutsch | Pins |
|---|---|---|
| Fuse 1-pole | Sicherung 1-polig | 1, 2 |
| Fuse 2-pole | Sicherung 2-polig | 1, 2, 3, 4 |
| Fuse 3-pole | Sicherung 3-polig | 1, 2, 3, 4, 5, 6 |
| Fuse 4-pole | Sicherung 4-polig | 1, 2, 3, 4, 5, 6, 7, 8 |
| Circuit breaker 1-pole | Leitungsschutzschalter / Leistungsschalter 1-polig | 1, 2 |
| Circuit breaker 3-pole | Leistungsschalter 3-polig | 1, 2, 3, 4, 5, 6 |
| Motor protection switch 3-pole | Motorschutzschalter 3-polig | 1, 2, 3, 4, 5, 6 |
| Overload relay 3-pole | Motorrelais / Überstromauslöser 3-polig (Hauptstrompfad) | 1, 2, 3, 4, 5, 6 |
| Overload relay contact NC | Motorrelais Öffnerkontakt (95/96) | 95, 96 |
| Moulded-case breaker 3-pole | Kompaktleistungsschalter 3-polig | 1, 2, 3, 4, 5, 6 |
| Moulded-case breaker 4-pole | Kompaktleistungsschalter 4-polig | 1, 2, 3, 4, 5, 6, 7, 8 |
| Thermal-magnetic breaker 1-pole | Leitungsschutzschalter thermisch-magnetisch 1-polig | 1, 2 |
| Thermal-magnetic breaker 3-pole | Leitungsschutzschalter thermisch-magnetisch 3-polig | 1, 2, 3, 4, 5, 6 |
| Arc-fault protection 1-pole | Brandschutzschalter (AFDD) 1-polig | 1, 2 |
| Fuse switch-disconnector 3-pole | Sicherungslasttrennschalter 3-polig | 1, 2, 3, 4, 5, 6 |
| Fuse switch-disconnector 4-pole | Sicherungslasttrennschalter 4-polig | 1, 2, 3, 4, 5, 6, 7, 8 |
| Motor protection switch trip contact NC | Motorschutzschalter Hilfskontakt Öffner (Auslösemeldung) | 95, 96 |
| Motor protection switch trip contact NO | Motorschutzschalter Hilfskontakt Schließer (Auslösemeldung) | 97, 98 |

### 04 Coils and actuators

| Name | Deutsch | Pins |
|---|---|---|
| Coil | Spule (Schütz / Relais) | A1, A2 |
| Solenoid valve coil | Magnetventil (Spule) | 1, 2 |
| Indicator lamp | Meldeleuchte | X1, X2 |
| Horn / buzzer | Hupe / Summer | 1, 2 |
| Relay coil | Relaisspule | A1, A2 |
| Latching relay coil | Stromstoßrelais / bistabiles Relais, Spule | A1, A2 |
| Latching relay coil 2 windings | Bistabiles Relais, Spule mit 2 Wicklungen (Set/Reset) | A1, A2, B1, B2 |
| Solid-state relay | Halbleiterrelais | A1, A2, 1, 2 |
| Solenoid | Hubmagnet | 1, 2 |
| Brake coil | Bremsspule | BR+, BR- |
| Contactor 3-pole with auxiliary blocks | Schütz 3-polig mit Hilfsschalterblock | 1, 2, 3, 4, 5, 6 |
| Indicator lamp red | Meldeleuchte rot (RD) | X1, X2 |
| Indicator lamp green | Meldeleuchte grün (GN) | X1, X2 |
| Indicator lamp yellow | Meldeleuchte gelb (YE) | X1, X2 |
| Indicator lamp blue | Meldeleuchte blau (BU) | X1, X2 |
| Indicator lamp white | Meldeleuchte weiß (WH) | X1, X2 |
| Beacon | Signalleuchte (Rundumleuchte) | X1, X2 |
| Panel siren | Sirene (Schaltplan) | 1, 2 |

### 05 Motors and drives

| Name | Deutsch | Pins |
|---|---|---|
| Motor 3-phase | Drehstrommotor | U1, V1, W1 |
| Motor 1-phase | Wechselstrommotor | U1, U2 |
| Motor DC | Gleichstrommotor | A1, A2 |
| Servo motor | Servomotor | U1, V1, W1 |
| Stepper motor | Schrittmotor | A+, A-, B+, B- |
| Brake motor 3-phase | Bremsmotor 3-phasig | U1, V1, W1 |
| Two-speed motor (Dahlander) | Dahlander-Motor (zwei Drehzahlen) | 1U, 1V, 1W, 2U, 2V, 2W |
| Generator 1 phase | Generator einphasig | U1, U2 |
| Fan | Lüfter | 1, 2 |
| Filter fan | Filterlüfter | 1, 2 |
| Cabinet heater | Schaltschrankheizung | 1, 2 |

### 06 Passive components

| Name | Deutsch | Pins |
|---|---|---|
| Resistor | Widerstand | 1, 2 |
| Capacitor | Kondensator | 1, 2 |
| Capacitor polarised | Elektrolytkondensator (gepolt) | 1, 2 |
| Inductor | Spule / Drossel | 1, 2 |

### 07 Semiconductors

| Name | Deutsch | Pins |
|---|---|---|
| Diode | Diode | A, K |
| Zener diode | Z-Diode | A, K |
| LED | Leuchtdiode | A, K |
| Bridge rectifier | Brückengleichrichter | +, -, AC1, AC2 |

### 08 Sources and transformers

| Name | Deutsch | Pins |
|---|---|---|
| Battery | Batterie | +, - |
| Power supply AC-DC | Netzteil AC/DC | L, N, +, - |
| Transformer 1-phase | Transformator einphasig | 1, 2, 3, 4 |
| UPS | USV (unterbrechungsfreie Stromversorgung) | L, N, L', N' |
| Rectifier | Gleichrichter (Netzteil-Block) | L1, L2, +, - |
| Transformer 3-phase Dyn | Drehstromtransformator Dyn | 1U1, 2U1, 1U2, 2U2, 1U3, 2U3 |
| Power supply 24 V DC 1-phase | Netzteil 24 V DC einphasig | L, N, +24V, 0V |
| Power supply 24 V DC 3-phase | Netzteil 24 V DC dreiphasig | L1, L2, L3, +24V, 0V |

### 09 Measuring

| Name | Deutsch | Pins |
|---|---|---|
| Voltmeter | Voltmeter | 1, 2 |
| Ammeter | Amperemeter | 1, 2 |
| Shunt | Messwiderstand (Shunt) | 1, 2 |
| Display | Anzeige (Display) | +, - |

### 10 PLC

| Name | Deutsch | Pins |
|---|---|---|
| PLC DI 8 / DI 16 | SPS Digitaleingang 8 / 16 Kanäle | I0.0 …, 1M |
| PLC DO 8 / DO 16 | SPS Digitalausgang 8 / 16 Kanäle | Q0.0 …, L+, M |
| PLC AI 4 | SPS Analogeingang 4 Kanäle | AI0 … AI3, M |
| PLC AO 4 | SPS Analogausgang 4 Kanäle | AO0 … AO3, M |
| PLC CPU | SPS Zentraleinheit | L+, M |
| PLC channel DI / DO | SPS Einzelkanal Ein-/Ausgang | I0.0 / Q0.0, M |

PLC symbols carry the invisible attribute `SPS` (`CPU`, `DI`, `DO`, `AI`, `AO`); the pin name is the
channel address (rename it in the reference, e.g. `I4.2`). This marks an object as a PLC for the PLC list. Further invisible attributes (edit with **Edit attributes**): `STATION` (controller), `PLATZ` (slot) and per channel `VPn_SYM` (symbol), `VPn_KOM` (comment).

### 11 Installation

| Name | Deutsch | Pins |
|---|---|---|
| One-way switch | Ausschalter | 1, 2 |
| Two-way switch | Wechselschalter | 1, 2 |
| Dimmer | Dimmer | 1, 2 |
| Emergency lighting | Notbeleuchtung | 1, 2 |
| Data outlet | Datendose | 1, 2 |
| Distribution board | Verteiler | 1, 2 |
| Cabinet light | Schaltschrankleuchte | 1, 2 |

### 13 Drives and starters

| Name | Deutsch | Pins |
|---|---|---|
| VFD power | Frequenzumrichter Leistungsteil | L1 L2 L3, U V W PE |
| VFD control terminals | Frequenzumrichter Steuerklemmen | 24V DI1-3 DCOM, AI1 AGND AO1 RO1 RO2 |
| Soft starter power | Sanftstarter Leistungsteil | L1 L2 L3, T1 T2 T3 |
| Soft starter control terminals | Sanftstarter Steuerklemmen | A1 START STOP COM RESET, A2 13 14 95 96 |
| Overload relay 3-pole | Überlastrelais 3-polig | 1-6 |
| Overload relay contact NC / NO | Überlastrelais Öffner / Schließer | 95-96 / 97-98 |

The power part of a drive is the *main device*; its control-terminal block is an *auxiliary device*:
give both the same IND (e.g. `-T1`). The control-terminal pin names are generic, rename them to
the terminals of your drive when you insert it. The overload relay contacts are auxiliary devices
of the overload relay (same IND, e.g. `-F2`).

### 14 Relays and monitoring

| Name | Deutsch | Pins |
|---|---|---|
| Thermistor relay (PTC) | Thermistor-Motorschutzrelais | A1 T1, A2 T2 |
| Thermistor relay contact | Thermistor-Motorschutzrelais Wechsler | 95 96 98 |
| Safety relay 2-channel | Sicherheitsrelais 2-kanalig | A1 S11 S12 S21 S22 S33 S34, A2 |
| Safety relay contact NO | Sicherheitsrelais Freigabekontakt | 13 14 (rename to 23 24 ...) |
| Plug-in relay with socket | Steckrelais mit Sockel | A1, A2, 11, 12, 14 |
| Light curtain | Lichtvorhang (Sicherheit) | L+, L-, OSSD1, OSSD2 |
| Safety door switch 2-channel | Sicherheits-Türschalter 2-kanalig | 11, 12, 21, 22 |
| Two-hand control | Zweihandbedienung | 13, 14, 23, 24 |
| Safety PLC | Sicherheitssteuerung | L+, M, F-DI, F-DO |
| Ethernet switch | Ethernet-Switch | P1, P2, P3, P4, 24V |

### 15 Sensors and field devices

| Name | Deutsch | Pins |
|---|---|---|
| Proximity sensor PNP / NPN | Näherungsschalter PNP / NPN | BN BK BU |
| Photoelectric sensor PNP | Optischer Sensor PNP | BN BK BU |
| PTC thermistor | PTC-Kaltleiter | T1 T2 |
| Limit switch NO / NC | Positionsschalter Schließer / Öffner | 13 14 / 11 12 |
| Pressure switch NO / NC | Druckschalter Schließer / Öffner | 13 14 / 11 12 |
| Selector switch 3-position | Wahlschalter Hand-0-Auto | 13 14, 23 24 |
| Transmitter 2-wire 4-20 mA | Messumformer 2-Leiter | + - |
| Transmitter 3-wire | Messumformer 3-Leiter | L+ OUT M |
| Level switch NO | Füllstandsschalter, Schließer | 13, 14 |
| Level switch NC | Füllstandsschalter, Öffner | 21, 22 |
| Flow switch NO | Strömungswächter, Schließer | 13, 14 |
| Flow switch NC | Strömungswächter, Öffner | 21, 22 |
| PT100 sensor | Temperatursensor Pt100 | L+, L-, OUT |
| Flow sensor | Durchflusssensor | L+, L-, OUT |
| Encoder | Drehgeber | L+, L-, OUT |
| Inductive sensor 3-wire | Induktiver Sensor 3-Draht | L+, L-, OUT |
| Capacitive sensor 3-wire | Kapazitiver Sensor 3-Draht | L+, L-, OUT |
| Ultrasonic sensor | Ultraschallsensor | L+, L-, OUT |
| Level sensor | Füllstandssensor | L+, L-, OUT |
| Thermocouple type K | Thermoelement Typ K | +, - |
| Cabinet thermostat NC | Schaltschrank-Thermostat, Öffner | 11, 12 |

Sensors are *main devices* (each is a part of its own). The wire colours BN / BK / BU are brown,
black and blue (the usual 3-wire sensor cable).

### Panel layout / 01 DIN rail devices

Front views for panel layout drawings, in **real millimetres** with the origin at the centre of each
device, so devices line up on a DIN rail drawn at y = 0: DIN rail 500 mm, MCB 1-, 2-, 3-pole,
motor protection switch, contactor 3-pole, interface relay, power supply 24 V, PLC module, terminal
block, VFD. The sizes are **typical generic values**: scale or edit the block to match the part you
use. They have no pins and no electrical mask (like the floor-plan symbols), so they are never counted
in the device or parts list; type the designation into the attribute `DEV`. Wiring ducts come from
**Insert > Cable duct**.

## Notes

* The symbols are **simplified drawings in the spirit of IEC 60617 / DIN EN 60617**,
  drawn from scratch for this project. They are not a copy of the standard. Please check
  them against the standard (and your company rules) before using them in released drawings;
  corrections are welcome.
* Actuator heads of push buttons and hand-operated switches, the thermal release of the motor
  protection switch and the overload relay are particularly simplified.
* **PLC-controls pack:** categories 13 to 15 and *Panel layout* come from `tools/make_symbols_plc.py`,
  which only adds its own files (it never deletes anything).
* **Regenerate / extend:** the files are produced by `tools/make_symbols.py`. Add a symbol
  there (a few lines of drawing code) and run `python tools/make_symbols.py`. Hand-made blocks
  can simply be placed in any sub-folder of `symbols/` as `*.relayblock` files
  (**Blocks > Save block as file...**), but regenerating deletes the category sub-folders first,
  so keep your own symbols in your own block folder or add them to the script.

### 16 Fluid power

Hydraulic and pneumatic symbols after ISO 1219-1 (IEC only). Valves are rows of position boxes; the box that
holds the ports is the rest position. Pneumatic energy is a hollow triangle, hydraulic a filled one. These parts
are ignored by the electrical rules of the project check (they have the function class *fluid*).

| Name | Deutsch | Pins |
|---|---|---|
| Air service unit | Wartungseinheit | 2, 1 |
| Check valve | Rückschlagventil | 1, 2 |
| Compressor | Verdichter | P, S |
| Double-acting cylinder cushioned | Zylinder, doppeltwirkend, Endlagendämpfung | A, B |
| Double-acting cylinder | Zylinder, doppeltwirkend | A, B |
| Dual-pressure valve | Zweidruckventil (UND) | A, B, X |
| Exhaust | Entlüftung | R |
| Filter | Filter | 2, 1 |
| Hydraulic motor | Hydromotor | A, T |
| Hydraulic pump fixed | Hydropumpe, konstant | P, S |
| Hydraulic pump variable | Hydropumpe, verstellbar | P, S |
| Hydraulic supply | Hydraulikquelle | P |
| Pneumatic motor | Druckluftmotor | A, T |
| Pneumatic supply | Druckluftquelle | P |
| Pressure gauge | Manometer | P |
| Pressure regulator | Druckregler | 2, 1 |
| Pressure relief valve | Druckbegrenzungsventil | P, T |
| Rotary actuator | Schwenkantrieb | A, B |
| Shuttle valve | Wechselventil (ODER) | A, B, X |
| Single-acting cylinder | Zylinder, einfachwirkend (Federrückstellung) | A |
| Tank | Behälter | T |
| Throttle valve adjustable | Drosselventil, einstellbar | 2, 1 |
| Throttle valve | Drosselventil | 2, 1 |
| Valve 2_2 NC solenoid spring | Wegeventil 2/2, in Ruhe gesperrt, Magnet, Feder | P, A |
| Valve 2_2 NO solenoid spring | Wegeventil 2/2, in Ruhe offen, Magnet, Feder | P, A |
| Valve 3_2 NC pushbutton spring | Wegeventil 3/2, in Ruhe gesperrt, Handtaster, Feder | A, P, R |
| Valve 3_2 NC roller lever spring | Wegeventil 3/2, in Ruhe gesperrt, Rollenhebel, Feder | A, P, R |
| Valve 3_2 NC solenoid spring | Wegeventil 3/2, in Ruhe gesperrt, Magnet, Feder | A, P, R |
| Valve 3_2 NO solenoid spring | Wegeventil 3/2, in Ruhe offen, Magnet, Feder | A, P, R |
| Valve 4_2 solenoid spring | Wegeventil 4/2, Magnet, Feder | A, B, P, R |
| Valve 5_2 double solenoid | Wegeventil 5/2, zwei Magnete (Impulsventil) | A, B, R, P, S |
| Valve 5_2 solenoid spring | Wegeventil 5/2, Magnet, Feder | A, B, R, P, S |
| Valve 5_3 closed centre solenoid spring | Wegeventil 5/3, Mittelstellung gesperrt, Magnet, Feder | A, B, R, P, S |

## PLC hardware symbols

The symbols under `10 PLC/<maker> <series>` are RelayCAD's own drawings. Product and company names are trademarks of their owners and only say which hardware the terminal names fit; there is no endorsement. Check terminal names against the maker's manual before wiring.
