"""Reusable building blocks for manuscript content."""

from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from .styles import (
    BODY,
    BODY_CENTER,
    BODY_LEFT,
    CELL,
    CELL_BOLD,
    CELL_CENTER,
    FIGURE_CAPTION,
    H_CHAPTER,
    H_SECTION,
    H_SUBSEC,
)


def p(text, style=BODY):
    return Paragraph(text, style)


def chapter(title):
    """Centered chapter heading."""
    return Paragraph(title, H_CHAPTER)


def section(title):
    return Paragraph(title, H_SECTION)


def subsec(title):
    return Paragraph(title, H_SUBSEC)


def figure_caption(text):
    return Paragraph(text, FIGURE_CAPTION)


def table_caption(text):
    return Paragraph(text, FIGURE_CAPTION)


def figure_placeholder(number, description, height=2.6 * inch):
    """A boxed placeholder showing where a figure goes plus its caption."""
    box = Table(
        [[Paragraph(
            f"<i>[FIGURE {number}: {description}]</i><br/><br/>"
            f"<font size='10' color='#777777'>"
            f"Insert image here in Word.</font>",
            CELL_CENTER,
        )]],
        colWidths=[5.5 * inch],
        rowHeights=[height],
    )
    box.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#bbbbbb")),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fafafa")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    return box


def make_table(rows, col_widths, header=True, total_row=False,
               first_col_center=False):
    """Wrap each cell in a Paragraph for proper text wrap."""
    data = []
    for i, row in enumerate(rows):
        styled_row = []
        for j, cell in enumerate(row):
            if i == 0 and header:
                style = CELL_BOLD
            elif total_row and i == len(rows) - 1:
                style = CELL_BOLD
            elif first_col_center and j == 0:
                style = CELL_CENTER
            else:
                style = CELL
            styled_row.append(Paragraph(cell, style))
        data.append(styled_row)
    table = Table(data, colWidths=col_widths, repeatRows=1 if header else 0)
    style_cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        style_cmds.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAEAEA")))
    if total_row:
        style_cmds.append(
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F4F4F4"))
        )
    table.setStyle(TableStyle(style_cmds))
    return table


def two_col_signature_block(name_left, title_left, name_right=None,
                            title_right=None, gap=0.3 * inch, sig_space=0.5 * inch):
    """Two-column centered signature block (name above title)."""
    if name_right is None:
        # Single centered block.
        return [
            Spacer(1, sig_space),
            Paragraph(f"<b>{name_left}</b>", BODY_CENTER),
            Paragraph(title_left, BODY_CENTER),
        ]
    rows = [
        [
            Paragraph(f"<b>{name_left}</b>", CELL_CENTER),
            Paragraph(f"<b>{name_right}</b>", CELL_CENTER),
        ],
        [
            Paragraph(title_left, CELL_CENTER),
            Paragraph(title_right, CELL_CENTER),
        ],
    ]
    table = Table(rows, colWidths=[3.0 * inch, 3.0 * inch])
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return [Spacer(1, sig_space), table]


def label_value_row(label, value, label_width=2.0 * inch, value_width=4.0 * inch):
    """Two-column row with bold left label and regular right value."""
    rows = [[Paragraph(f"<b>{label}</b>", CELL),
             Paragraph(value, CELL)]]
    table = Table(rows, colWidths=[label_width, value_width])
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return table


def bullet(text):
    return Paragraph(f"&bull;&nbsp;&nbsp;{text}", BODY_LEFT)


def numbered(text, n):
    return Paragraph(f"{n}.&nbsp;&nbsp;{text}", BODY_LEFT)


def kt(items):
    """Wrap a small group in KeepTogether (avoid bad page breaks)."""
    return KeepTogether(items)


def gap(height_in=0.2):
    return Spacer(1, height_in * inch)


def page_break():
    return PageBreak()


__all__ = [
    "p",
    "chapter",
    "section",
    "subsec",
    "figure_caption",
    "table_caption",
    "figure_placeholder",
    "make_table",
    "two_col_signature_block",
    "label_value_row",
    "bullet",
    "numbered",
    "kt",
    "gap",
    "page_break",
]
