from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib import colors


def build_pdf():
    root = Path('/home/groupnine/SmartPOS (1)')
    md_path = root / 'docs' / 'GroupNine_Mock_Oral_Exam_Workbook.md'
    pdf_path = root / 'GroupNine_Mock_Oral_Exam_Workbook.pdf'

    text = md_path.read_text(encoding='utf-8')
    lines = text.splitlines()

    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10.5,
        leading=15.0,
        alignment=TA_LEFT,
        spaceAfter=4,
    )
    h1 = ParagraphStyle(
        'H1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1f3a5f'),
        spaceBefore=10,
        spaceAfter=10,
    )
    h2 = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13.5,
        leading=18,
        textColor=colors.HexColor('#2e4f7a'),
        spaceBefore=8,
        spaceAfter=6,
    )
    h3 = ParagraphStyle(
        'H3',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor('#3c5d89'),
        spaceBefore=6,
        spaceAfter=4,
    )
    mono = ParagraphStyle(
        'Mono',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=9.2,
        leading=12.5,
    )

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title='Group Nine Mock Oral Exam Workbook',
    )

    def _page_footer(canvas, d):
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.HexColor('#6b7a90'))
        canvas.drawRightString(A4[0] - 16 * mm, 9 * mm, f"Page {d.page}")
        canvas.restoreState()

    story = []
    for raw in lines:
        line = raw.rstrip()
        if not line:
            story.append(Spacer(1, 3))
            continue

        if line.startswith('# '):
            story.append(Paragraph(line[2:].replace('&', '&amp;'), h1))
            continue

        if line.startswith('## '):
            story.append(Paragraph(line[3:].replace('&', '&amp;'), h2))
            continue

        if line.startswith('### '):
            story.append(Paragraph(line[4:].replace('&', '&amp;'), h3))
            continue

        if line.startswith('```'):
            continue

        if line.startswith('  ') or line.startswith('- '):
            text_line = line
            if text_line.startswith('- '):
                text_line = '• ' + text_line[2:]
            story.append(Preformatted(text_line, mono if '`' in text_line else body))
            continue

        safe = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        story.append(Paragraph(safe, body))

    doc.build(story, onFirstPage=_page_footer, onLaterPages=_page_footer)
    print(str(pdf_path))


if __name__ == '__main__':
    build_pdf()