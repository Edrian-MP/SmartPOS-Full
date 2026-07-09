"""Shared styles, fonts, and page templates for the revised manuscript."""

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    NextPageTemplate,
    PageTemplate,
)


# -- Fonts: Liberation Serif is metric-compatible with Times New Roman
# -- and contains the peso glyph.
_LIB = "/usr/share/fonts/truetype/liberation"
for _name, _file in (
    ("BodySerif", "LiberationSerif-Regular.ttf"),
    ("BodySerif-Bold", "LiberationSerif-Bold.ttf"),
    ("BodySerif-Italic", "LiberationSerif-Italic.ttf"),
    ("BodySerif-BoldItalic", "LiberationSerif-BoldItalic.ttf"),
):
    pdfmetrics.registerFont(TTFont(_name, f"{_LIB}/{_file}"))
pdfmetrics.registerFontFamily(
    "BodySerif",
    normal="BodySerif",
    bold="BodySerif-Bold",
    italic="BodySerif-Italic",
    boldItalic="BodySerif-BoldItalic",
)


_styles = getSampleStyleSheet()

# Body paragraphs — Times-style, justified, ~1.5 line spacing.
BODY = ParagraphStyle(
    "Body",
    parent=_styles["BodyText"],
    fontName="BodySerif",
    fontSize=12,
    leading=18,
    firstLineIndent=0,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
)
BODY_LEFT = ParagraphStyle("BodyLeft", parent=BODY, alignment=TA_LEFT)
BODY_CENTER = ParagraphStyle("BodyCenter", parent=BODY, alignment=TA_CENTER)
BODY_NOIDENT = ParagraphStyle("BodyNoIndent", parent=BODY, firstLineIndent=0)

# Centered chapter heading (like "Methodology" / "Introduction" in the original).
H_CHAPTER = ParagraphStyle(
    "Chapter",
    parent=BODY,
    fontName="BodySerif-Bold",
    fontSize=14,
    leading=20,
    alignment=TA_CENTER,
    spaceBefore=0,
    spaceAfter=14,
)

# Left-aligned bold subsection heading.
H_SECTION = ParagraphStyle(
    "Section",
    parent=BODY,
    fontName="BodySerif-Bold",
    fontSize=12,
    leading=18,
    alignment=TA_LEFT,
    spaceBefore=10,
    spaceAfter=6,
)

# Smaller bold headings (third-level).
H_SUBSEC = ParagraphStyle(
    "Subsection",
    parent=BODY,
    fontName="BodySerif-Bold",
    fontSize=12,
    leading=18,
    alignment=TA_LEFT,
    spaceBefore=8,
    spaceAfter=4,
)

# Centered figure caption (matches "Figure N. Title").
FIGURE_CAPTION = ParagraphStyle(
    "FigureCaption",
    parent=BODY,
    fontName="BodySerif-Bold",
    fontSize=12,
    leading=18,
    alignment=TA_CENTER,
    spaceBefore=4,
    spaceAfter=4,
)
TABLE_CAPTION = FIGURE_CAPTION

# Title page — centered, larger.
TITLE_PAGE = ParagraphStyle(
    "TitlePage",
    parent=BODY,
    fontName="BodySerif-Bold",
    fontSize=14,
    leading=22,
    alignment=TA_CENTER,
)
TITLE_BIG = ParagraphStyle(
    "TitleBig",
    parent=BODY,
    fontName="BodySerif-Bold",
    fontSize=14,
    leading=22,
    alignment=TA_CENTER,
)

# Used inside table cells to allow wrapping.
CELL = ParagraphStyle(
    "TableCell",
    parent=BODY_LEFT,
    fontName="BodySerif",
    fontSize=11,
    leading=14,
    spaceAfter=0,
    spaceBefore=0,
)
CELL_BOLD = ParagraphStyle(
    "TableCellBold",
    parent=CELL,
    fontName="BodySerif-Bold",
)
CELL_CENTER = ParagraphStyle("TableCellCenter", parent=CELL, alignment=TA_CENTER)


# Italic centered note.
NOTE = ParagraphStyle(
    "Note",
    parent=BODY,
    fontName="BodySerif-Italic",
    alignment=TA_CENTER,
)


# -- Page templates: Roman page numbers for front matter, Arabic for body.
def _draw_footer(canvas, doc, label):
    canvas.saveState()
    canvas.setFont("BodySerif-Italic", 10)
    canvas.drawString(inch, 0.5 * inch, "STI College Balayan")
    canvas.setFont("BodySerif", 10)
    canvas.drawRightString(LETTER[0] - inch, 0.5 * inch, label)
    canvas.restoreState()


def _to_roman(n):
    if n <= 0:
        return ""
    nums = [
        (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"),
        (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
        (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"),
    ]
    out = []
    for value, sym in nums:
        while n >= value:
            out.append(sym)
            n -= value
    return "".join(out)


# Frame that defines the printable area for both templates.
def _frame(doc):
    return Frame(
        doc.leftMargin,
        doc.bottomMargin,
        doc.width,
        doc.height,
        id="normal",
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )


def build_doc(path, title, author):
    doc = BaseDocTemplate(
        path,
        pagesize=LETTER,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=0.9 * inch,
        title=title,
        author=author,
    )

    # Track state: which template is active and the current "logical" page.
    state = {"phase": "front", "front_page": 0, "body_page": 0}

    def _front_on_page(canvas, doc_):
        # Suppress page number on the title page (page i is implicit, often blank).
        state["front_page"] += 1
        if state["front_page"] == 1:
            # Title page: school footer left, no page number.
            canvas.saveState()
            canvas.setFont("BodySerif-Italic", 10)
            canvas.drawString(inch, 0.5 * inch, "STI College Balayan")
            canvas.restoreState()
        else:
            label = _to_roman(state["front_page"])
            _draw_footer(canvas, doc_, label)

    def _body_on_page(canvas, doc_):
        state["body_page"] += 1
        _draw_footer(canvas, doc_, str(state["body_page"]))

    front_template = PageTemplate(
        id="front",
        frames=[_frame(doc)],
        onPage=_front_on_page,
    )
    body_template = PageTemplate(
        id="body",
        frames=[_frame(doc)],
        onPage=_body_on_page,
    )
    doc.addPageTemplates([front_template, body_template])
    return doc


__all__ = [
    "BODY",
    "BODY_LEFT",
    "BODY_CENTER",
    "BODY_NOIDENT",
    "H_CHAPTER",
    "H_SECTION",
    "H_SUBSEC",
    "FIGURE_CAPTION",
    "TABLE_CAPTION",
    "TITLE_PAGE",
    "TITLE_BIG",
    "CELL",
    "CELL_BOLD",
    "CELL_CENTER",
    "NOTE",
    "build_doc",
    "NextPageTemplate",
]
