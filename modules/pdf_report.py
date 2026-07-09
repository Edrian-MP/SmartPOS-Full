import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch

def _draw_page_number(canvas, doc):
    page_num = canvas.getPageNumber()
    text = f"Page {page_num}"
    canvas.saveState()
    canvas.setFont('Helvetica', 9)
    # Position bottom right
    canvas.drawRightString(doc.pagesize[0] - 40, 0.5 * inch, text)
    canvas.restoreState()

def generate_sales_history_pdf(data, start_date, end_date):
    """
    Generates a PDF report for Sales History.
    Returns the absolute path to the generated PDF.
    """
    # 1. Setup output directory and filename
    reports_dir = os.path.join(os.getcwd(), "Reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"Sales_Report_{timestamp}.pdf"
    filepath = os.path.join(reports_dir, filename)
    
    # 2. Setup Document
    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    title_style = styles['Heading1']
    title_style.alignment = 1 # Center
    subtitle_style = styles['Heading3']
    subtitle_style.alignment = 1 # Center
    normal_style = styles['Normal']
    
    elements = []
    
    # Header Information
    elements.append(Paragraph("SmartPOS", title_style))
    elements.append(Paragraph("Sales History Report", subtitle_style))
    elements.append(Spacer(1, 4))
    
    # Date filters
    s_date = start_date if start_date else "Beginning of time"
    e_date = end_date if end_date else "Present"
    gen_time = datetime.now().strftime("%B %d, %Y %H:%M:%S")
    
    elements.append(Paragraph(f"<b>Start Date:</b> {s_date}", normal_style))
    elements.append(Paragraph(f"<b>End Date:</b> {e_date}", normal_style))
    elements.append(Paragraph(f"<b>Generated:</b> {gen_time}", normal_style))
    elements.append(Spacer(1, 20))
    
    # Table Data
    # Columns: Time, ID, Items, Total, Seller, Method
    table_data = [["Time", "Transaction ID", "Items", "Total (PHP)", "Seller", "Method"]]
    
    total_transactions = len(data)
    grand_total = 0.0
    
    for row in data:
        try:
            val = float(row[3] or 0)
        except (TypeError, ValueError):
            val = 0.0
        grand_total += val
        
        # Format row for display
        table_data.append([
            str(row[0]),
            str(row[1]),
            str(row[2]),
            f"{val:.2f}",
            str(row[4]),
            str(row[5])
        ])
        
    # Table Styling
    # Rebalanced for A4 width (approx 515 pts available with 40pt margins)
    col_widths = [95, 150, 40, 70, 110, 50]
    
    t = Table(table_data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#f8f9fa")),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 1), (3, -1), 'RIGHT'), # Items and Total right aligned
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#bdc3c7")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")])
    ]))
    
    elements.append(t)
    elements.append(Spacer(1, 20))
    
    # Footer Totals
    elements.append(Paragraph(f"<b>Total Transactions:</b> {total_transactions}", normal_style))
    elements.append(Paragraph(f"<b>Grand Total Sales:</b> PHP {grand_total:,.2f}", normal_style))
    
    # Build Document
    doc.build(elements, onFirstPage=_draw_page_number, onLaterPages=_draw_page_number)
    
    return filepath
