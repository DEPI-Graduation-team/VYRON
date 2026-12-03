"""Small helpers on top of python-docx for the VYRON documents."""
import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

GREEN = RGBColor(0x04, 0x79, 0x54)   # DEPI #047954
TEAL = RGBColor(0x0F, 0xAB, 0x7D)    # DEPI #0FAB7D
BLUE = RGBColor(0x33, 0x6E, 0xA8)    # DEPI #336EA8
GOLD = RGBColor(0xD7, 0xB1, 0x19)    # DEPI #D7B119
GREY = RGBColor(0x5B, 0x66, 0x60)
FONT = "Calibri"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CONTENT_W = 6.3  # inches between margins (A4, 2.2 cm margins)


def _fonts(rpr_parent, name=FONT):
    rpr = rpr_parent.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), name)


def new_document(header_text):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for m in ("left_margin", "right_margin"):
        setattr(sec, m, Cm(2.2))
    sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)
    sec.different_first_page_header_footer = True

    st = doc.styles
    normal = st["Normal"]
    normal.font.name, normal.font.size = FONT, Pt(11)
    _fonts(normal.element)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for name, size, color, before, after in (("Title", 34, GREEN, 0, 6), ("Heading 1", 17, GREEN, 18, 8),
                                             ("Heading 2", 13.5, GREEN, 14, 6), ("Heading 3", 12, BLUE, 10, 4)):
        s = st[name]
        s.font.name, s.font.size, s.font.bold, s.font.color.rgb = FONT, Pt(size), True, color
        s.font.italic = False
        _fonts(s.element)
        pf = s.paragraph_format
        pf.space_before, pf.space_after, pf.keep_with_next = Pt(before), Pt(after), True
    for name in ("List Bullet", "List Bullet 2", "Caption"):
        _fonts(st[name].element)
    cap = st["Caption"]
    cap.font.size, cap.font.italic, cap.font.bold, cap.font.color.rgb = Pt(9), True, False, GREY
    cap.paragraph_format.space_after = Pt(10)

    # header / footer (not on the cover page)
    hp = sec.header.paragraphs[0]
    hp.text = ""
    r = hp.add_run(header_text)
    r.font.size, r.font.color.rgb = Pt(8.5), GREY
    border(hp, "bottom", "0FAB7D", 6)
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for part in ("Page ", "PAGE", " of ", "NUMPAGES"):
        if part in ("PAGE", "NUMPAGES"):
            field(fp, part, size=8.5)
        else:
            rr = fp.add_run(part)
            rr.font.size, rr.font.color.rgb = Pt(8.5), GREY
    return doc


def border(p, side, color, size=8, space=4):
    ppr = p._p.get_or_add_pPr()
    bdr = ppr.find(qn("w:pBdr"))
    if bdr is None:
        bdr = OxmlElement("w:pBdr")
        ppr.append(bdr)
    e = OxmlElement(f"w:{side}")
    e.set(qn("w:val"), "single"), e.set(qn("w:sz"), str(size)), e.set(qn("w:space"), str(space)), e.set(qn("w:color"), color)
    bdr.append(e)


def shade(p_or_cell, fill):
    el = p_or_cell._p.get_or_add_pPr() if hasattr(p_or_cell, "_p") else p_or_cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"), s.set(qn("w:color"), "auto"), s.set(qn("w:fill"), fill)
    el.append(s)


def field(p, code, size=None):
    def fc(kind):
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kind)
        return e
    r1 = p.add_run()
    r1._r.append(fc("begin"))
    r2 = p.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {code} "
    r2._r.append(it)
    r3 = p.add_run()
    r3._r.append(fc("separate"))
    r4 = p.add_run("1" if code in ("PAGE", "NUMPAGES") else "Right-click here and choose Update Field to build the table of contents.")
    r5 = p.add_run()
    r5._r.append(fc("end"))
    if size:
        for r in (r4,):
            r.font.size, r.font.color.rgb = Pt(size), GREY


def rich(p, text, size=None, color=None):
    """Add text with **bold** and `code` markup; [[x]] = yellow placeholder."""
    import re
    for tok in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\[\[[^\]]+\]\])", text):
        if not tok:
            continue
        if tok.startswith("**"):
            r = p.add_run(tok[2:-2]); r.bold = True
        elif tok.startswith("`"):
            r = p.add_run(tok[1:-1]); r.font.name = "Consolas"; r.font.size = Pt((size or 11) - 1.5)
            _fonts(r._r, "Consolas")
            r.font.color.rgb = RGBColor(0x1F, 0x2A, 0x5C)
            continue
        elif tok.startswith("[["):
            r = p.add_run(tok[2:-2]); r.bold = True; r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        else:
            r = p.add_run(tok)
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    return p


def para(doc, text, style=None, size=None, color=None, align=None, after=None):
    p = doc.add_paragraph(style=style)
    rich(p, text, size, color)
    if align:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def bullets(doc, items, level=1):
    for it in items:
        if isinstance(it, (list, tuple)):
            bullets(doc, it, 2)
            continue
        p = doc.add_paragraph(style="List Bullet" if level == 1 else "List Bullet 2")
        rich(p, it)
        p.paragraph_format.space_after = Pt(3)


def steps(doc, items):
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(f"{i}.  "); r.bold = True; r.font.color.rgb = GREEN
        rich(p, it)


def callout(doc, text, fill="EAF6F1", line="0FAB7D"):
    p = doc.add_paragraph()
    shade(p, fill)
    border(p, "left", line, 24, 8)
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(4), Pt(10)
    rich(p, text, size=10.5)
    return p


def table(doc, headers, rows, widths, size=9.5, header_fill="047954"):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(size), RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, header_fill)
    # repeat header row on every page
    trpr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trpr.append(th)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            rich(cells[i].paragraphs[0], str(v), size=size)
            cells[i].paragraphs[0].paragraph_format.space_after = Pt(0)
            if ri % 2 == 1:
                shade(cells[i], "F2F8F5")
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)
            tr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit"); cant.set(qn("w:val"), "true"); row._tr.get_or_add_trPr().append(cant)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def image(doc, rel_path, width, caption=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(ROOT, rel_path), width=Inches(width))
    if caption:
        c = doc.add_paragraph(caption, style="Caption")
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def images_row(doc, items, caption=None):
    """Several images side by side in a borderless table. items: [(rel_path, width_in, label)]."""
    t = doc.add_table(rows=2, cols=len(items))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (path, w, label) in enumerate(items):
        c = t.rows[0].cells[i]
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        c.paragraphs[0].add_run().add_picture(os.path.join(ROOT, path), width=Inches(w))
        l = t.rows[1].cells[i].paragraphs[0]
        l.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = l.add_run(label); r.font.size, r.font.color.rgb, r.italic = Pt(9), GREY, True
    if caption:
        c = doc.add_paragraph(caption, style="Caption")
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def hyperlink(p, url, text, size=None):
    part = p.part
    rid = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "336EA8"); rpr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    if size:
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)
    r.append(rpr)
    t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t)
    h.append(r); p._p.append(h)


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def toc(doc):
    p = doc.add_paragraph()
    field(p, 'TOC \\o "1-2" \\h \\z \\u')
