from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT

root = Path('/home/groupnine/SmartPOS (1)')
md_path = root / 'docs' / 'GroupNine_Defense_Script.md'
pdf_path = root / 'GroupNine.pdf'

text = md_path.read_text(encoding='utf-8')
lines = text.splitlines()

styles = getSampleStyleSheet()
body = ParagraphStyle(
    'Body',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=10.2,
    leading=14,
    alignment=TA_LEFT,
    spaceAfter=3,
)
h1 = ParagraphStyle(
    'H1',
    parent=styles['Heading1'],
    fontName='Helvetica-Bold',
    fontSize=16,
    leading=20,
    spaceBefore=8,
    spaceAfter=8,
)
h2 = ParagraphStyle(
    'H2',
    parent=styles['Heading2'],
    fontName='Helvetica-Bold',
    fontSize=12.6,
    leading=16,
    spaceBefore=8,
    spaceAfter=6,
)
mono = ParagraphStyle(
    'Mono',
    parent=styles['Code'],
    fontName='Courier',
    fontSize=9,
    leading=12,
)

doc = SimpleDocTemplate(
    str(pdf_path),
    pagesize=A4,
    leftMargin=16 * mm,
    rightMargin=16 * mm,
    topMargin=14 * mm,
    bottomMargin=14 * mm,
    title='Group Nine Defense Script and System Handbook',
)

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

    if line.startswith('```'):
        continue

    if line.startswith('  ') or line.startswith('- `'):
        story.append(Preformatted(line, mono))
        continue

    safe = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    if safe.startswith('- '):
        safe = '• ' + safe[2:]
    story.append(Paragraph(safe, body))

doc.build(story)
print(str(pdf_path))
