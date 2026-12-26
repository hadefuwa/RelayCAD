# -*- coding: utf-8 -*-
"""
relaycad/reports/sps_export.py - PLC tag files for engineering tools (NO Tkinter, BSD-3-Clause).

Input are the rows of reports/daten_sps.sps_liste (one per I/O channel). One file per tool:
  tia      XLSX, sheet "PLC Tags" (TIA Portal: PLC tags > Import)
  studio   CSV (Studio 5000 Logix Designer: Tools > Import > Tags and Logic Comments)
  twincat  .TcGVL global variable list (TwinCAT 3: GVLs > Add > Existing item)
  codesys  PLCopen XML (CODESYS: Project > Import PLCopenXML)
"""

import csv
import re
import uuid
from xml.sax.saxutils import escape, quoteattr

from relaycad.reports.anwenden import csv_sicher
from relaycad.reports.xlsx import xlsx_schreiben

FORMATE = ("tia", "studio", "twincat", "codesys")
ENDUNG = {"tia": ".xlsx", "studio": ".csv", "twincat": ".TcGVL", "codesys": ".xml"}

_ADRESSE = re.compile(r"^%?\s*([IEQAM])\s*([XBWD]?)\s*(\d+)(?:\.([0-7]))?$", re.I)
_UMLAUTE = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss"})


def adresse(text, datentyp):
    """'E0.1', '%I0.1', 'IW64' ... -> (area 'I'|'Q'|'M', size 'X'|'B'|'W'|'D', byte, bit) or None.
    German E / A count as I / Q. An analogue channel without a size letter is a word."""
    m = _ADRESSE.match(str(text or "").strip())
    if not m:
        return None
    bereich, groesse, byte, bit = m.groups()
    bereich = {"E": "I", "A": "Q"}.get(bereich.upper(), bereich.upper())
    groesse = groesse.upper() or ("X" if datentyp == "BOOL" else "W")
    if groesse == "X" and bit is None:
        return None
    if groesse != "X" and bit is not None:
        return None
    return bereich, groesse, int(byte), None if bit is None else int(bit)


def _adr_tia(a):
    bereich, groesse, byte, bit = a
    return "%%%s%d.%d" % (bereich, byte, bit) if groesse == "X" else "%%%s%s%d" % (bereich, groesse, byte)


def _adr_iec(a):
    bereich, groesse, byte, bit = a
    return "%%%sX%d.%d" % (bereich, byte, bit) if groesse == "X" else "%%%s%s%d" % (bereich, groesse, byte)


def variablen(zeilen):
    """Rows -> [{name, typ, adresse (tuple|None), kommentar, station}]. Names are made valid and
    unique for all four tools (letters, digits, single underscores; TwinCAT and Logix ignore case)."""
    out, vergeben = [], set()
    for z in zeilen:
        a = adresse(z.get("adresse"), z.get("datentyp"))
        roh = z.get("symbol") or "_".join(t for t in (z.get("baugruppe"), z.get("adresse")) if t) or "Tag"
        name = re.sub(r"[^A-Za-z0-9]+", "_", roh.translate(_UMLAUTE)).strip("_") or "Tag"
        if name[0].isdigit():
            name = "T_" + name
        name = name[:40].rstrip("_")
        basis, n = name, 2
        while name.lower() in vergeben:
            name = "%s_%d" % (basis[:36].rstrip("_"), n)
            n += 1
        vergeben.add(name.lower())
        kommentar = str(z.get("kommentar") or "").strip()
        if a is None and z.get("adresse"):              # keep what could not be read
            kommentar = (kommentar + " [%s]" % z["adresse"]).strip()
        out.append({"name": name, "typ": z.get("datentyp") or "BOOL", "adresse": a,
                    "kommentar": kommentar, "station": str(z.get("station") or "").strip()})
    return out


def _tia(pfad, vs):
    spalten = [(t, t, False) for t in ("Name", "Path", "Data Type", "Logical Address", "Comment",
                                       "Hmi Visible", "Hmi Accessible", "Hmi Writeable")]
    zeilen = [{"Name": v["name"], "Path": v["station"] or "Default tag table",
               "Data Type": "Bool" if v["typ"] == "BOOL" else "Int",
               "Logical Address": _adr_tia(v["adresse"]) if v["adresse"] else "",
               "Comment": v["kommentar"], "Hmi Visible": "True", "Hmi Accessible": "True",
               "Hmi Writeable": "True"} for v in vs]
    xlsx_schreiben(pfad, [("PLC Tags", spalten, zeilen)])


def _studio(pfad, vs):
    with open(pfad, "w", encoding="cp1252", errors="replace", newline="") as f:
        f.write('remark,"CSV-Import-Export"\r\nremark,"RelayCAD"\r\n0.3\r\n')
        w = csv.writer(f)
        w.writerow(["TYPE", "SCOPE", "NAME", "DESCRIPTION", "DATATYPE", "SPECIFIER", "ATTRIBUTES"])
        for v in vs:
            text = v["kommentar"]
            if v["adresse"]:
                text = ("%s (%s)" % (text, _adr_tia(v["adresse"])[1:])).strip()
            w.writerow(["TAG", "", v["name"], csv_sicher(text), v["typ"], "", ""])


def _twincat(pfad, vs):
    zeilen = ["{attribute 'qualified_only'}", "VAR_GLOBAL"]
    for v in vs:
        ort = " AT " + _adr_iec(v["adresse"]) if v["adresse"] else ""
        text = v["kommentar"].replace("\r", " ").replace("\n", " ")
        zeilen.append("\t%s%s : %s;%s" % (v["name"], ort, v["typ"], " // " + text if text else ""))
    zeilen.append("END_VAR")
    decl = "\n".join(zeilen).replace("]]>", "] ]>")
    kennung = uuid.uuid5(uuid.NAMESPACE_URL, "relaycad:gvl_io")
    with open(pfad, "w", encoding="utf-8", newline="\r\n") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n<TcPlcObject Version="1.1.0.1">\n'
                '  <GVL Name="GVL_IO" Id="{%s}">\n    <Declaration><![CDATA[%s\n]]></Declaration>\n'
                '  </GVL>\n</TcPlcObject>\n' % (kennung, decl))


def _codesys(pfad, vs):
    teile = ['<?xml version="1.0" encoding="utf-8"?>',
             '<project xmlns="http://www.plcopen.org/xml/tc6_0200">',
             '  <fileHeader companyName="" productName="RelayCAD" productVersion="1" '
             'creationDateTime="2000-01-01T00:00:00"/>',
             '  <contentHeader name="GVL_IO"><coordinateInfo>'
             '<fbd><scaling x="1" y="1"/></fbd><ld><scaling x="1" y="1"/></ld>'
             '<sfc><scaling x="1" y="1"/></sfc></coordinateInfo></contentHeader>',
             '  <types><dataTypes/><pous/></types>',
             '  <instances><configurations/></instances>',
             '  <addData><data name="http://www.3s-software.com/plcopenxml/globalvars" '
             'handleUnknown="implementation">',
             '    <globalVars name="GVL_IO">']
    for v in vs:
        ort = " address=%s" % quoteattr(_adr_iec(v["adresse"])) if v["adresse"] else ""
        text = ('<documentation><xhtml xmlns="http://www.w3.org/1999/xhtml">%s</xhtml></documentation>'
                % escape(v["kommentar"]) if v["kommentar"] else "")
        teile.append("      <variable name=%s%s><type><%s/></type>%s</variable>"
                     % (quoteattr(v["name"]), ort, v["typ"], text))
    teile += ["    </globalVars>", "  </data></addData>", "</project>", ""]
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(teile))


def exportieren(fmt, pfad, zeilen):
    """Writes the file of one tool. -> (number of tags, number without a readable address)."""
    vs = variablen(zeilen)
    {"tia": _tia, "studio": _studio, "twincat": _twincat, "codesys": _codesys}[fmt](pfad, vs)
    return len(vs), sum(1 for v in vs if v["adresse"] is None)
