"""Exact bounded ODS displayed-cell selectors; no formulas or external data.

Original bytes and SHA-256 are checked by the existing independent verifier.
Only named worksheets and explicit 1-based row/column selectors are supported.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from io import BytesIO
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile

from .groe_factory_verify import require, ReviewHold, MAX_ORIGINAL

OFFICE = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
TABLE = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
MAX_XML = 4 * 1024 * 1024
MAX_MEMBER_TOTAL = 16 * 1024 * 1024
MAX_ROWS = 100000
MAX_COLS = 16384


def _cell(raw, sheet, row, col):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_ORIGINAL and raw.startswith(b"PK\x03\x04"))
    require(isinstance(sheet,str) and 0 < len(sheet)<=300 and type(row) is int and 1<=row<=MAX_ROWS
            and type(col) is int and 1<=col<=MAX_COLS)
    with ZipFile(BytesIO(raw)) as z:
        members=z.infolist()
        require(0<len(members)<=100 and len({m.filename for m in members})==len(members)
                and sum(m.file_size for m in members)<=MAX_MEMBER_TOTAL)
        mt=z.getinfo("mimetype")
        require(mt.file_size==46 and z.read(mt)==b"application/vnd.oasis.opendocument.spreadsheet")
        info=z.getinfo("content.xml")
        require(0<info.file_size<=MAX_XML)
        with z.open(info) as f:
            data=f.read(MAX_XML+1)
        require(len(data)==info.file_size)
    # Strict UTF-8 only; prohibit DTD/entity syntax before invoking XML.
    xml=data.decode("utf-8","strict")
    require("<!DOCTYPE" not in xml.upper() and "<!ENTITY" not in xml.upper() and "\x00" not in xml)
    doc=ET.fromstring(xml)
    tables=[t for t in doc.findall(f"./{OFFICE}body/{OFFICE}spreadsheet/{TABLE}table") if t.get(TABLE+"name")==sheet]
    require(len(tables)==1)
    rn=0
    for r in tables[0].findall(TABLE+"table-row"):
        repeat=int(r.get(TABLE+"number-rows-repeated","1"))
        require(0<repeat<=1048576)
        if rn<row<=rn+repeat:
            cn=0
            for c in r:
                if c.tag not in (TABLE+"table-cell",TABLE+"covered-table-cell"):continue
                count=int(c.get(TABLE+"number-columns-repeated","1"))
                require(0<count<=MAX_COLS and cn+count<=MAX_COLS)
                if cn<col<=cn+count:
                    # Covered/merged cells and ambiguous repeated nonempty
                    # entries cannot be used as independently identified values.
                    require(c.tag==TABLE+"table-cell" and repeat==count==1
                            and c.get(TABLE+"formula") is None
                            and not any(x.tag.endswith("}cell-range-source") for x in c.iter()))
                    return c
                cn+=count
            break
        rn+=repeat
    raise ReviewHold("Missing exact ODS cell")


def select(raw, selector):
    try:
        require(len(selector) in (4,5) and selector[0] in ("text","display_integer","text_fragment"))
        mode,sheet,row,col,*args=selector
        require((len(args)==1)==(mode=="text_fragment"))
        c=_cell(raw,sheet,row,col)
        # Plain directly stored paragraph only. No formula evaluation, links,
        # nested markup, or inferred values. Reject empty and hidden cells.
        pars=c.findall(TEXT+"p")
        require(len(pars)==1 and isinstance(pars[0].text,str))
        shown=pars[0].text
        if mode=="text_fragment":
            # Permit only explicitly stored space markup in narrative
            # context, not styling, links or any computed content.
            for child in pars[0]:
                require(child.tag==TEXT+"s" and len(child)==0 and not child.text
                        and set(child.attrib)<={TEXT+"c"})
                count=int(child.get(TEXT+"c","1"))
                require(1<=count<=10)
                shown+=" "*count+(child.tail or "")
            require(0<len(shown)<=1500)
        else:
            require(len(pars[0])==0 and 0<len(shown)<=300 and shown==shown.strip())
        require(not any(ord(ch)<32 for ch in shown))
        if mode=="display_integer":
            require(c.get(OFFICE+"value-type")=="float"
                    and re.fullmatch(r"-?(?:0|[1-9][0-9]{0,15}|[1-9][0-9]{0,2}(?:,[0-9]{3})+)",shown))
            val=c.get(OFFICE+"value","")
            require(len(val)<=80 and re.fullmatch(r"-?[0-9]{1,18}(?:\.[0-9]{1,50})?",val))
            require(Decimal(val).quantize(Decimal(1),rounding=ROUND_HALF_UP)==Decimal(shown.replace(",","")))
        else:
            require(c.get(OFFICE+"value-type")=="string")
            if mode=="text_fragment":
                frag=args[0]
                require(isinstance(frag,str) and 0<len(frag)<=300 and frag==frag.strip()
                        and len(list(re.finditer(r"(?<!\w)"+re.escape(frag)+r"(?!\w)",shown)))==1)
                return frag
        return shown
    except (BadZipFile, ET.ParseError, KeyError, LookupError, TypeError, ValueError, OSError, InvalidOperation, RuntimeError):
        raise ReviewHold("Exact ODS cell held") from None
