# Third-party symbols

Some symbols in this folder were converted from other open projects. Each is listed here with its source, author, licence and the changes made. The conversion keeps the shapes of the originals but changes the file format, scale, pin and device-mask data.

## QElectroTech elements collection (via FaseCAD)

Source: https://github.com/Brandix97/FaseCAD (elements/), originally https://qelectrotech.org/

Licence: Creative Commons Attribution 3.0 (CC BY 3.0), https://creativecommons.org/licenses/by/3.0/. Terms of the collection (elements/ELEMENTS.LICENSE): use in diagrams is free; if the collection or parts of it are redistributed outside a diagram, the CC BY conditions apply (attribution); using the files as sample data for building machine learning models is not permitted.

(c) the QElectroTech team and FaseCAD. Authors are named per symbol below.

| Symbol | Source file | Author or notice | Commit |
|---|---|---|---|
| 02 Contacts and switches/NC contact off-delay.relayblock | `10_electric/05_iec_60617_cuadros/01_contactos/contacto_nc_temporizado_desconexion.elmt` | Author: FaseCAD. Drawn following IEC 60617 (graphical symbols) and IEC 61082-1 (document rules). | `7d2d831` |
| 02 Contacts and switches/NC contact on-delay.relayblock | `10_electric/05_iec_60617_cuadros/01_contactos/contacto_nc_temporizado_conexion.elmt` | Author: FaseCAD. Drawn following IEC 60617 (graphical symbols) and IEC 61082-1 (document rules). | `7d2d831` |
| 02 Contacts and switches/NO contact off-delay.relayblock | `10_electric/05_iec_60617_cuadros/01_contactos/contacto_na_temporizado_desconexion.elmt` | Author: FaseCAD. Drawn following IEC 60617 (graphical symbols) and IEC 61082-1 (document rules). | `7d2d831` |
| 02 Contacts and switches/NO contact on-delay.relayblock | `10_electric/05_iec_60617_cuadros/01_contactos/contacto_na_temporizado_conexion.elmt` | Author: FaseCAD. Drawn following IEC 60617 (graphical symbols) and IEC 61082-1 (document rules). | `7d2d831` |
| 02 Contacts and switches/NO+NC push-button switch.relayblock | `10_electric/05_iec_60617_cuadros/06_mando/pulsador_na_nc.elmt` | Author: FaseCAD. Drawn following IEC 60617 (graphical symbols) and IEC 61082-1 (document rules). | `7d2d831` |

Changes: converted to the RelayCAD block format, scaled to the RelayCAD grid, device mask and pin data added, names translated.
