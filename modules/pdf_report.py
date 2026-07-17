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

def generate_sales_history_pdf(data, start_date, end_date, adjustments_data=None):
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
    
    wrap_style = ParagraphStyle(
        'WrapStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=11
    )
    
    wrap_style_adj = ParagraphStyle(
        'WrapStyleAdj',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=9,
        leading=11,
        textColor=colors.HexColor("#c0392b")
    )
    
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
    
    # Combine Sales and Adjustments
    combined_data = []
    
    # 1. Process Sales Data
    grand_total = 0.0
    sales_count = 0
    for row in data:
        try:
            val = float(row[3] or 0)
        except (TypeError, ValueError):
            val = 0.0
        grand_total += val
        sales_count += 1
        
        # (Time, ID, Items, Total, Seller, Method)
        combined_data.append({
            "time": str(row[0]),
            "id": str(row[1]),
            "items": str(row[2]),
            "total": f"{val:.2f}",
            "seller": str(row[4]),
            "method": str(row[5]),
            "is_adj": False
        })
        
    # 2. Process Adjustments Data
    if adjustments_data:
        for adj in adjustments_data:
            product_name = str(adj[0])
            qty = str(adj[1])
            adj_type = str(adj[2])
            notes = str(adj[3] or "")
            tstamp = str(adj[4])
            
            combined_data.append({
                "time": tstamp,
                "id": f"ADJ-{adj_type}",
                "items": product_name,
                "total": f"-{qty}",
                "seller": notes,
                "method": "Adjustment",
                "is_adj": True
            })
            
    # Sort chronologically (descending)
    combined_data.sort(key=lambda x: x["time"], reverse=True)

    # Table Data
    # Columns: Time, Trans ID / Type, Items / Product, Total PHP / Qty, Seller / Notes, Method
    table_data = [["Time", "Trans ID / Type", "Items / Product", "Total / Qty", "Seller / Notes", "Method"]]
    
    for row in combined_data:
        table_data.append([
            str(row["time"]).replace("T", " ")[:19],
            row["id"],
            row["items"],
            row["total"],
            row["seller"],
            row["method"]
        ])
        
    # Table Styling
    # Removed fixed col_widths to emulate table-layout: auto
    # Enforcing rowHeights=40 for min-height: 40px
    t = Table(table_data, repeatRows=1, rowHeights=40)
    
    # Base styling
    style_cmds = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 1), (3, -1), 'RIGHT'), # Items and Total right aligned
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#bdc3c7")),
        ('LINEBELOW', (0, 0), (-1, -1), 1, colors.HexColor("#dddddd")),
    ]
    
    # Alternate row colors and highlight adjustments
    for i, row in enumerate(combined_data):
        row_idx = i + 1
        if row["is_adj"]:
            bg_color = colors.HexColor("#ffeded") # Light red for adjustments
            text_color = colors.HexColor("#c0392b") # Dark red text
        else:
            bg_color = colors.white if i % 2 == 0 else colors.HexColor("#f8f9fa")
            text_color = colors.black
            
        style_cmds.append(('BACKGROUND', (0, row_idx), (-1, row_idx), bg_color))
        style_cmds.append(('TEXTCOLOR', (0, row_idx), (-1, row_idx), text_color))
        if row["is_adj"]:
            style_cmds.append(('FONTNAME', (0, row_idx), (-1, row_idx), 'Helvetica-Oblique'))

    t.setStyle(TableStyle(style_cmds))
    
    elements.append(t)
    elements.append(Spacer(1, 20))
    
    # Footer Totals
    elements.append(Paragraph(f"<b>Total Sales Transactions:</b> {sales_count}", normal_style))
    elements.append(Paragraph(f"<b>Total Inventory Adjustments:</b> {len(combined_data) - sales_count}", normal_style))
    elements.append(Paragraph(f"<b>Grand Total Sales:</b> PHP {grand_total:,.2f}", normal_style))
    
    # Build Document
    doc.build(elements, onFirstPage=_draw_page_number, onLaterPages=_draw_page_number)
    
    return filepath
