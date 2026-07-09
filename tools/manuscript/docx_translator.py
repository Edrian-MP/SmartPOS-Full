"""Translate the existing ReportLab story (Paragraphs, Tables, PageBreaks,
Spacers, KeepTogether) into an editable Microsoft Word document.

The point: do not duplicate the manuscript content. Walk the same flowables
the PDF generator already produces, and emit equivalent docx structures.
"""

import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt, RGBColor

from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    Spacer,
    Table,
)


# ---------------------------------------------------------------------------
# Style → Word mapping
# ---------------------------------------------------------------------------

# Map our ParagraphStyle "name" attributes to a (alignment, size, bold,
# italic, space_after) tuple. Names come from styles.py.
_ALIGN = {
    "TA_LEFT": WD_ALIGN_PARAGRAPH.LEFT,
    "TA_CENTER": WD_ALIGN_PARAGRAPH.CENTER,
    "TA_JUSTIFY": WD_ALIGN_PARAGRAPH.JUSTIFY,
    "TA_RIGHT": WD_ALIGN_PARAGRAPH.RIGHT,
}


def _alignment_from_style(style):
    align_int = getattr(style, "alignment", 0)
    if align_int == 0:
        return WD_ALIGN_PARAGRAPH.LEFT
    if align_int == 1:
        return WD_ALIGN_PARAGRAPH.CENTER
    if align_int == 2:
        return WD_ALIGN_PARAGRAPH.RIGHT
    if align_int == 4:
        return WD_ALIGN_PARAGRAPH.JUSTIFY
    return WD_ALIGN_PARAGRAPH.LEFT


def _set_page_number_format(section, num_fmt):
    """Set the page-number format on a Word section.

    num_fmt: 'lowerRoman' for i, ii, iii … or 'decimal' for 1, 2, 3 …
    """
    sect_pr = section._sectPr
    pg_num_type = sect_pr.find(qn("w:pgNumType"))
    if pg_num_type is None:
        pg_num_type = OxmlElement("w:pgNumType")
        sect_pr.append(pg_num_type)
    pg_num_type.set(qn("w:fmt"), num_fmt)
    pg_num_type.set(qn("w:start"), "1")


def _add_page_number_field(paragraph):
    """Insert a Word PAGE field into the given paragraph."""
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.text = "PAGE"
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_begin)
    run._r.append(instr)
    run._r.append(fld_char_end)


def _add_section_footer(section, school_text="STI College Balayan"):
    """Add a footer with 'STI College Balayan' (left, italic) and the
    page number (right). The footer applies to the whole section."""
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.text = ""  # reset

    # Use a tab-stop style: left text, then a tab to the right side, then
    # the page number. Set tab stops at left and right.
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.5),
                                              alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    run_left = p.add_run(school_text)
    run_left.italic = True
    run_left.font.name = "Times New Roman"
    run_left.font.size = Pt(10)

    run_tab = p.add_run("\t")
    run_tab.font.name = "Times New Roman"
    run_tab.font.size = Pt(10)

    _add_page_number_field(p)
    # Style the page-number run.
    for run in p.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(10)


# ---------------------------------------------------------------------------
# Inline-text parsing: convert ReportLab/Paragraph mini-HTML into docx runs.
# ---------------------------------------------------------------------------

# Recognise <b>, <i>, <br/>, &amp;, &nbsp;, &bull;
_TAG_RE = re.compile(
    r"(<b>|</b>|<i>|</i>|<br\s*/?>|&amp;|&nbsp;|&bull;|"
    r"<font[^>]*>|</font>)",
    re.IGNORECASE,
)


def _decode_entities(text):
    """Decode the entities ReportLab paragraphs use (we keep most as-is)."""
    return (
        text.replace("&amp;", "&")
        .replace("&nbsp;", " ")
        .replace("&bull;", "•")
    )


def _emit_paragraph_runs(paragraph, html_text, base_font="Times New Roman",
                         base_size=12, base_bold=False, base_italic=False):
    """Walk the mini-HTML and emit docx runs onto `paragraph`.

    Recognises <b>, <i>, <br/>, &amp;, &nbsp;, &bull;. Ignores <font ...>
    tags (treats them as transparent).
    """
    bold = base_bold
    italic = base_italic
    pos = 0
    for match in _TAG_RE.finditer(html_text):
        # Emit text before the tag.
        before = html_text[pos:match.start()]
        if before:
            run = paragraph.add_run(_decode_entities(before))
            run.bold = bold
            run.italic = italic
            run.font.name = base_font
            run.font.size = Pt(base_size)

        tag = match.group(0).lower()
        if tag == "<b>":
            bold = True
        elif tag == "</b>":
            bold = base_bold
        elif tag == "<i>":
            italic = True
        elif tag == "</i>":
            italic = base_italic
        elif tag.startswith("<br"):
            paragraph.add_run().add_break(WD_BREAK.LINE)
        elif tag == "&amp;":
            run = paragraph.add_run("&")
            run.bold = bold
            run.italic = italic
            run.font.name = base_font
            run.font.size = Pt(base_size)
        elif tag == "&nbsp;":
            run = paragraph.add_run(" ")
            run.bold = bold
            run.italic = italic
            run.font.name = base_font
            run.font.size = Pt(base_size)
        elif tag == "&bull;":
            run = paragraph.add_run("•")
            run.bold = bold
            run.italic = italic
            run.font.name = base_font
            run.font.size = Pt(base_size)
        # <font ...> and </font> are ignored (transparent).
        pos = match.end()

    tail = html_text[pos:]
    if tail:
        run = paragraph.add_run(_decode_entities(tail))
        run.bold = bold
        run.italic = italic
        run.font.name = base_font
        run.font.size = Pt(base_size)


# ---------------------------------------------------------------------------
# Translator
# ---------------------------------------------------------------------------

class Translator:
    """Walk a list of ReportLab flowables and append them to a docx Document."""

    def __init__(self, document, default_font="Times New Roman",
                 default_size=12):
        self.document = document
        self.default_font = default_font
        self.default_size = default_size

    def translate(self, flowables):
        for fl in flowables:
            self._dispatch(fl)

    def _dispatch(self, fl):
        if isinstance(fl, KeepTogether):
            # docx has no direct equivalent; just translate the inner items.
            for inner in fl._content:
                self._dispatch(inner)
        elif isinstance(fl, PageBreak):
            self._page_break()
        elif isinstance(fl, Spacer):
            self._spacer(fl)
        elif isinstance(fl, Table):
            self._table(fl)
        elif isinstance(fl, Paragraph):
            self._paragraph(fl)
        else:
            # Unknown flowable: skip with a placeholder paragraph so the
            # gap is visible in the docx.
            p = self.document.add_paragraph(
                f"[Untranslated flowable: {type(fl).__name__}]"
            )
            for run in p.runs:
                run.italic = True

    # -- handlers -----------------------------------------------------------

    def _page_break(self):
        p = self.document.add_paragraph()
        p.add_run().add_break(WD_BREAK.PAGE)

    def _spacer(self, spacer):
        # Each Spacer in ReportLab is height-only. Approximate it with an
        # empty paragraph whose vertical space equals the spacer height.
        height_pts = float(spacer.height) * 72.0 / 72.0  # height is in pts already
        p = self.document.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(max(0.0, float(spacer.height)))

    def _paragraph(self, paragraph):
        style = paragraph.style
        style_name = getattr(style, "name", "Body")

        p = self.document.add_paragraph()
        p.alignment = _alignment_from_style(style)

        # Decide font size and weight per style.
        size = float(getattr(style, "fontSize", self.default_size))
        font_name = self.default_font
        bold = "Bold" in getattr(style, "fontName", "")
        italic = "Italic" in getattr(style, "fontName", "")

        # Spacing.
        leading = float(getattr(style, "leading", size * 1.4))
        space_before = float(getattr(style, "spaceBefore", 0.0))
        space_after = float(getattr(style, "spaceAfter", 0.0))
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        # Use an explicit line spacing in points to honour the original leading.
        p.paragraph_format.line_spacing = Pt(leading)

        text = paragraph.text or ""
        _emit_paragraph_runs(
            p,
            text,
            base_font=font_name,
            base_size=size,
            base_bold=bold,
            base_italic=italic,
        )

    def _table(self, table):
        """Render a ReportLab Table as a Word table."""
        # ReportLab table data is in `table._cellvalues`.
        data = table._cellvalues
        if not data:
            return

        n_rows = len(data)
        n_cols = max(len(row) for row in data)

        word_table = self.document.add_table(rows=n_rows, cols=n_cols)
        word_table.style = "Table Grid"

        # Approximate column widths from the original colWidths.
        col_widths = getattr(table, "_colWidths", None)
        if col_widths:
            for i, w in enumerate(col_widths):
                if i >= n_cols:
                    break
                # ReportLab widths are in points; convert to inches.
                width_in = float(w) / 72.0
                for row in word_table.rows:
                    if i < len(row.cells):
                        row.cells[i].width = Inches(width_in)

        for r, row in enumerate(data):
            for c, cell in enumerate(row):
                word_cell = word_table.cell(r, c)
                # Clear default empty paragraph.
                word_cell.text = ""
                p = word_cell.paragraphs[0]
                if isinstance(cell, Paragraph):
                    text = cell.text or ""
                    style = cell.style
                    size = float(getattr(style, "fontSize", 11))
                    p.alignment = _alignment_from_style(style)
                    bold = "Bold" in getattr(style, "fontName", "")
                    italic = "Italic" in getattr(style, "fontName", "")
                    _emit_paragraph_runs(
                        p,
                        text,
                        base_font=self.default_font,
                        base_size=size,
                        base_bold=bold,
                        base_italic=italic,
                    )
                else:
                    text = str(cell or "")
                    _emit_paragraph_runs(
                        p,
                        text,
                        base_font=self.default_font,
                        base_size=11,
                    )
        # Add a small space-after paragraph below the table for breathing room.
        spacer = self.document.add_paragraph()
        spacer.paragraph_format.space_after = Pt(6)


def configure_document(document):
    """Set page size to Letter, 1-inch margins, default Times New Roman."""
    section = document.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(0.9)

    # Default style.
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)


def add_section(document, num_fmt="decimal", restart_numbering=False):
    """Append a fresh section (so the body can use Arabic numbering after
    Roman front matter)."""
    new_section = document.add_section(WD_SECTION.NEW_PAGE)
    new_section.page_width = Inches(8.5)
    new_section.page_height = Inches(11.0)
    new_section.left_margin = Inches(1.0)
    new_section.right_margin = Inches(1.0)
    new_section.top_margin = Inches(1.0)
    new_section.bottom_margin = Inches(0.9)

    sect_pr = new_section._sectPr
    pg_num_type = sect_pr.find(qn("w:pgNumType"))
    if pg_num_type is None:
        pg_num_type = OxmlElement("w:pgNumType")
        sect_pr.append(pg_num_type)
    pg_num_type.set(qn("w:fmt"), num_fmt)
    if restart_numbering:
        pg_num_type.set(qn("w:start"), "1")
    return new_section


__all__ = [
    "Translator",
    "configure_document",
    "add_section",
    "_set_page_number_format",
    "_add_section_footer",
]
