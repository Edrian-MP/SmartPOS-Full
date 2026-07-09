"""Front matter content: title page, endorsement, approval, abstract,
acknowledgement, dedication, TOC, list of figures, list of tables,
list of abbreviations."""

from reportlab.lib.units import inch

from .helpers import (
    bullet,
    chapter,
    figure_caption,
    gap,
    label_value_row,
    make_table,
    p,
    page_break,
    two_col_signature_block,
)
from .styles import BODY, BODY_CENTER, NOTE


def title_page():
    s = []
    s.append(gap(0.4))
    s.append(p("<b>INVENTORY SYSTEM AND POS WITH SMART WEIGHING</b>",
               BODY_CENTER))
    s.append(p("<b>SCALE FOR FRESH PRODUCE</b>", BODY_CENTER))
    s.append(gap(1.0))
    s.append(p("A Thesis", BODY_CENTER))
    s.append(p("Presented to the Faculty of the", BODY_CENTER))
    s.append(p("Information and Communications Technology Program",
               BODY_CENTER))
    s.append(p("STI College Balayan", BODY_CENTER))
    s.append(gap(1.0))
    s.append(p("In Partial Fulfilment", BODY_CENTER))
    s.append(p("of the Requirements for the Degree", BODY_CENTER))
    s.append(p("Bachelor of Science in Computer Engineering", BODY_CENTER))
    s.append(gap(1.0))
    s.append(p("<b>Lynbir Ace C. Banaag</b>", BODY_CENTER))
    s.append(p("<b>Edrian M. Patulot</b>", BODY_CENTER))
    s.append(p("<b>Aaron S. Villaluna</b>", BODY_CENTER))
    s.append(gap(0.6))
    s.append(p("[PLACEHOLDER: Final Defense Month, Year]", BODY_CENTER))
    s.append(page_break())
    return s


def endorsement_form():
    s = []
    s.append(p("<b>ENDORSEMENT FORM FOR ORAL / FINAL DEFENSE</b>",
               BODY_CENTER))
    s.append(gap(0.2))
    s.append(label_value_row(
        "TITLE OF RESEARCH:",
        "Inventory System and POS with Smart "
        "Weighing Scale for Fresh Produce",
    ))
    s.append(gap(0.05))
    s.append(label_value_row(
        "NAME OF PROPONENTS:",
        "Lynbir Ace C. Banaag<br/>"
        "Edrian M. Patulot<br/>"
        "Aaron S. Villaluna",
    ))
    s.append(gap(0.15))
    s.append(p(
        "In Partial Fulfilment of the Requirements<br/>"
        "for the degree Bachelor of Science in Computer Engineering<br/>"
        "has been examined and is recommended for Oral / Final "
        "Defense.",
        BODY_CENTER,
    ))
    s.append(gap(0.15))
    s.append(p("<b>ENDORSED BY:</b>", BODY_CENTER))
    s.extend(two_col_signature_block(
        "Engr. Ranzez Xyryl M. Encarnacion",
        "Thesis Adviser",
        sig_space=0.35 * inch,
    ))
    s.append(gap(0.15))
    s.append(p("<b>APPROVED FOR ORAL / FINAL DEFENSE:</b>", BODY_CENTER))
    s.extend(two_col_signature_block(
        "Ms. Terranya M. Tiamson",
        "Thesis Coordinator",
        sig_space=0.35 * inch,
    ))
    s.append(gap(0.15))
    s.append(p("<b>NOTED BY:</b>", BODY_CENTER))
    s.extend(two_col_signature_block(
        "Engr. Jay B. Ilagan",
        "Program Head",
        sig_space=0.35 * inch,
    ))
    s.append(gap(0.2))
    s.append(p("[PLACEHOLDER: Final Defense Month, Year]", BODY_CENTER))
    s.append(page_break())
    return s


def approval_sheet():
    s = []
    s.append(p("<b>APPROVAL SHEET</b>", BODY_CENTER))
    s.append(gap(0.25))
    s.append(p(
        "This thesis titled <b>Inventory System and POS with Smart "
        "Weighing Scale for Fresh Produce</b>, prepared and submitted by "
        "<b>Lynbir Ace C. Banaag; Edrian M. Patulot; and Aaron S. "
        "Villaluna</b>, in partial fulfilment of the requirements for "
        "the degree of Bachelor of Science in Computer Engineering, has "
        "been examined and is hereby accepted.",
        BODY,
    ))
    s.append(gap(0.3))
    s.append(p("<b>Engr. Ranzez Xyryl M. Encarnacion</b>", BODY_CENTER))
    s.append(p("Thesis Adviser", BODY_CENTER))
    s.append(gap(0.3))
    s.append(p(
        "Accepted and approved by the Thesis Review Panel<br/>"
        "in partial fulfilment of the requirements for the degree of<br/>"
        "Bachelor of Science in Computer Engineering",
        BODY_CENTER,
    ))
    s.append(gap(0.3))
    # Two-column row of panel members.
    panel_rows = [
        [
            p("<b>Engr. Jay B. Ilagan</b>", BODY_CENTER),
            p("<b>Ms. Terranya M. Tiamson</b>", BODY_CENTER),
        ],
        [
            p("Panel Member", BODY_CENTER),
            p("Panel Member", BODY_CENTER),
        ],
    ]
    from reportlab.platypus import Table, TableStyle
    panel_table = Table(panel_rows, colWidths=[3.0 * inch, 3.0 * inch])
    panel_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    s.append(panel_table)
    s.append(gap(0.3))
    s.append(p("<b>Engr. Oliver B. Noriega</b>", BODY_CENTER))
    s.append(p("Lead Panelist", BODY_CENTER))
    s.append(gap(0.3))
    s.append(p("<b>Noted:</b>", BODY_CENTER))
    s.append(gap(0.2))
    noted_rows = [
        [
            p("<b>Ms. Terranya M. Tiamson</b>", BODY_CENTER),
            p("<b>Engr. Jay B. Ilagan</b>", BODY_CENTER),
        ],
        [
            p("Thesis Coordinator", BODY_CENTER),
            p("Program Head", BODY_CENTER),
        ],
    ]
    noted_table = Table(noted_rows, colWidths=[3.0 * inch, 3.0 * inch])
    noted_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    s.append(noted_table)
    s.append(gap(0.3))
    s.append(p("[PLACEHOLDER: Final Defense Month, Year]", BODY_CENTER))
    s.append(page_break())
    return s


def abstract_page():
    s = []
    s.append(p("<b>ABSTRACT</b>", BODY_CENTER))
    s.append(gap(0.3))
    s.append(p(
        "Traditional fresh-produce vendors in the Philippines rely on "
        "manual weighing scales, mental arithmetic, and handwritten "
        "logbooks. This study developed and field-tested SmartPOS, an "
        "integrated point-of-sale and inventory system with a smart "
        "weighing scale designed for fresh-produce retailers. The "
        "prototype combines a 30 kg load cell read by an HX711 amplifier "
        "and an Arduino microcontroller (which streams calibrated weight "
        "values over USB serial), a Raspberry Pi 5 controller, three USB "
        "webcams for visual product recognition using a MobileNetV2 "
        "transfer-learning feature extractor and a k-Nearest Neighbors "
        "(k=3, distance-weighted) classifier, an offline-first SQLite "
        "database with optional background cloud synchronisation, a 10-"
        "inch capacitive touchscreen for the vendor, a 7-inch HDMI "
        "customer-facing display, and a 58 mm USB thermal invoice "
        "printer.",
        BODY,
    ))
    s.append(p(
        "The system was developed using the Engineering Design Process "
        "and was evaluated through controlled bench tests and field "
        "trials with fresh-produce vendors in Balayan, Batangas. "
        "Recognition accuracy averaged "
        "[PLACEHOLDER: average accuracy %] across "
        "[PLACEHOLDER: N classes] produce classes; weighing accuracy "
        "showed a mean error of "
        "[PLACEHOLDER: mean error in grams] over reference weights "
        "between 100 g and 5 kg; multi-item transactions completed "
        "[PLACEHOLDER: % faster] than the manual baseline; and the "
        "system maintained continuous sales operation through Wi-Fi "
        "outages, printer disconnects, and power-cycle events. Vendor "
        "respondents rated the system "
        "[PLACEHOLDER: weighted mean] on the ISO/IEC 25010 evaluation "
        "instrument, interpreted as [PLACEHOLDER: verbal interpretation].",
        BODY,
    ))
    s.append(p(
        "The findings indicate that an offline-first, vision-assisted POS "
        "designed around the operational realities of Philippine wet "
        "markets can replace manual logbooks, reduce arithmetic errors, "
        "shorten queue time, and capture digital sales records without "
        "requiring continuous internet connectivity.",
        BODY,
    ))
    s.append(gap(0.2))
    s.append(p(
        "<b>Keywords:</b> point of sale, smart weighing scale, fresh "
        "produce, MobileNetV2, k-Nearest Neighbors, offline-first, "
        "Raspberry Pi 5, Arduino, HX711.",
        BODY,
    ))
    s.append(p(
        "<i>Note. Bracketed [PLACEHOLDER] values must be filled in "
        "from the Chapter 4 results before final binding.</i>",
        NOTE,
    ))
    s.append(page_break())
    return s


def acknowledgement_page():
    s = []
    s.append(p("<b>ACKNOWLEDGEMENT</b>", BODY_CENTER))
    s.append(gap(0.3))
    s.append(p(
        "The proponents wish to express their sincere gratitude to all "
        "those who made the completion of this thesis possible.",
        BODY,
    ))
    s.append(p(
        "First and foremost, to <b>God Almighty</b>, for the wisdom, "
        "strength, perseverance, and good health granted throughout the "
        "duration of this study.",
        BODY,
    ))
    s.append(p(
        "To <b>Engr. Ranzez Xyryl M. Encarnacion</b>, the proponents' "
        "Thesis Adviser, for the patient guidance, technical insight, "
        "and constructive feedback that shaped every phase of this "
        "project — from problem formulation through prototype "
        "construction and field testing.",
        BODY,
    ))
    s.append(p(
        "To <b>Engr. Oliver B. Noriega</b>, Lead Panelist, and to the "
        "Panel Members, <b>Engr. Jay B. Ilagan</b> and <b>Ms. Terranya "
        "M. Tiamson</b>, for the rigorous review, critical questions, "
        "and recommendations that strengthened both the technical "
        "execution and the academic quality of this work.",
        BODY,
    ))
    s.append(p(
        "To <b>Ms. Terranya M. Tiamson</b>, Thesis Coordinator, and to "
        "<b>Engr. Jay B. Ilagan</b>, Program Head of the Bachelor of "
        "Science in Computer Engineering program, for their continued "
        "support, administrative assistance, and encouragement.",
        BODY,
    ))
    s.append(p(
        "To the participating fresh-produce vendors of Balayan, "
        "Batangas — <b>Mrs. Lorna Abellera, Mrs. Racquel Amo, Mr. Noel "
        "Bilog, Mrs. Grace Dador, and Mrs. Lorelyn Jolongbayan</b> — for "
        "graciously accommodating interviews, allowing the prototype to "
        "be tested in their stalls, and for sharing the operational "
        "insights that made this system genuinely responsive to vendor "
        "needs.",
        BODY,
    ))
    s.append(p(
        "Finally, to the proponents' <b>families and friends</b>, for "
        "their unwavering support, understanding, and encouragement "
        "throughout this academic journey.",
        BODY,
    ))
    s.append(gap(0.3))
    s.append(p("— The Proponents", BODY_CENTER))
    s.append(page_break())
    return s


def dedication_page():
    s = []
    s.append(gap(2.5))
    s.append(p("<b>DEDICATION</b>", BODY_CENTER))
    s.append(gap(1.0))
    s.append(p(
        "<i>[PLACEHOLDER: Each proponent (or the team jointly) may "
        "compose a short dedication to be inserted on this page. "
        "A single italicised line centred on the page is the "
        "conventional layout — see the Final Defense Manuscript "
        "Additions document, item 6.]</i>",
        BODY_CENTER,
    ))
    s.append(page_break())
    return s


def table_of_contents():
    s = []
    s.append(p("<b>TABLE OF CONTENTS</b>", BODY_CENTER))
    s.append(gap(0.2))
    rows = [
        ["Section", "Page"],
        ["Title Page", "i"],
        ["Endorsement Form for Oral / Final Defense", "ii"],
        ["Approval Sheet", "iii"],
        ["Abstract", "iv"],
        ["Acknowledgement", "v"],
        ["Dedication", "vi"],
        ["Table of Contents", "vii"],
        ["List of Figures", "viii"],
        ["List of Tables", "ix"],
        ["List of Abbreviations and Acronyms", "x"],
        ["<b>Chapter 1 — Introduction</b>", "1"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Background of the Problem", "1"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Overview of the Current State of Technology",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Objectives of the Study", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Scope and Limitations of the Study",
         "[P]"],
        ["<b>Chapter 2 — Review of Related Literature, Studies, and Systems</b>",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Foreign Literature", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Local Literature", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Foreign Studies", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Local Studies", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Synthesis", "[P]"],
        ["<b>Chapter 3 — Methodology</b>", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.1 Engineering Methodology", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.2 Hardware and Software", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.3 Test Plan and Test Cases", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.4 Evaluation Instruments", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.5 Respondents", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.6 Statistical Treatment of Data",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.7 Ethical Considerations", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.8 Calendar of Activities", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;3.9 Budgetary Estimate", "[P]"],
        ["<b>Chapter 4 — Results and Discussion</b>", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.1 Prototype Overview", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.2 Hardware Implementation", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.3 Software Implementation", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.4 Recognition Engine Evaluation",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.5 Weighing Accuracy and Stability "
         "Evaluation", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.6 Transaction Speed and Workflow Evaluation",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.7 Reliability, Offline-First Behaviour, "
         "and Recovery", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.8 Usability Evaluation (ISO/IEC 25010 "
         "+ Vendor Survey)", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;4.9 Discussion of Findings vs. Specific "
         "Objectives", "[P]"],
        ["<b>Chapter 5 — Summary, Conclusions, and Recommendations</b>",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;5.1 Summary of Findings", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;5.2 Conclusions", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;5.3 Recommendations", "[P]"],
        ["<b>References</b>", "[P]"],
        ["<b>Appendices</b>", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;A. Letter to the Beneficiaries",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;B. Transcript of Interview", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;C. Letter of Consent / Privacy Notice",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;D. Vendor Usability Survey Instrument",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;E. ISO/IEC 25010 Evaluation Instrument",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;F. Raw Evaluation Data", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;G. Test Plan and Test Cases", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;H. User / Operator Manual", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;I. Installation Manual", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;J. Final Schematic and Wiring Diagram",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;K. Calibration Log", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;L. Source Code Listing or Repository "
         "Reference", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;M. Photographs of the Build and Field Test",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;N. Updated Calendar of Activities (planned "
         "vs. actual)", "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;O. Updated Bill of Materials (final)",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Curriculum Vitae of the Proponents",
         "[P]"],
        ["&nbsp;&nbsp;&nbsp;&nbsp;Adviser's Acceptance Form", "[P]"],
    ]
    s.append(make_table(rows, [5.5 * inch, 0.9 * inch]))
    s.append(p(
        "<i>Note. [P] page numbers will resolve once the manuscript "
        "is paginated in Word.</i>",
        NOTE,
    ))
    s.append(page_break())
    return s


def list_of_figures():
    s = []
    s.append(p("<b>List of Figures</b>", BODY_CENTER))
    s.append(gap(0.2))
    rows = [
        ["Figure", "Title", "Page"],
        ["1", "Block Diagram of the Process (revised)", "[P]"],
        ["2", "Seller / Owner Login Process", "[P]"],
        ["3", "Auto-Recognize Selling Process", "[P]"],
        ["4", "Manual Mode Selling Process", "[P]"],
        ["5", "Automated Price Inquiry Process", "[P]"],
        ["6", "Product Training Process", "[P]"],
        ["7", "Daily Sales Report Generation Process", "[P]"],
        ["8", "Schematic Diagram of the Digital Weighing Scale (revised)",
         "[P]"],
        ["9", "Isometric View of the Digital Weighing Scale", "[P]"],
        ["10", "Front View of the Digital Weighing Scale", "[P]"],
        ["11", "Back View of the Digital Weighing Scale", "[P]"],
        ["12", "Dimensions of the Digital Weighing Scale", "[P]"],
        ["13", "Engineering Design Process Model", "[P]"],
        ["14", "Raspberry Pi 5", "[P]"],
        ["15", "30 kg Load Cell Sensor and HX711 Module", "[P]"],
        ["16", "Arduino Uno (microcontroller layer)", "[P]"],
        ["17", "10-inch Capacitive Touchscreen Display", "[P]"],
        ["18", "58 mm USB Thermal Invoice Printer", "[P]"],
        ["19", "7-inch HDMI Customer-Facing Display", "[P]"],
        ["20", "64 GB Class 10 Micro SD Card", "[P]"],
        ["21", "5V 3A USB-C Power Supply", "[P]"],
        ["22", "USB Webcams (3 units)", "[P]"],
        ["23", "Additional Peripherals", "[P]"],
        ["24", "Raspberry Pi OS", "[P]"],
        ["25", "Python 3.9+", "[P]"],
        ["26", "Tkinter GUI Framework", "[P]"],
        ["27", "Bogdan Necula's HX711 Arduino Library", "[P]"],
        ["28", "CUPS (Common Unix Printing System)", "[P]"],
        ["29", "Matplotlib / Plotly", "[P]"],
        ["30", "Development Tools (Git, pip, VS Code, Arduino IDE)", "[P]"],
        ["31", "Photograph of the Assembled Unit (front view)", "[P]"],
        ["32", "Photograph of the Assembled Unit (back / internal)", "[P]"],
        ["33", "Recognition Pipeline Data Flow", "[P]"],
        ["34", "Offline-First Cloud Sync Worker Data Flow", "[P]"],
        ["35", "Screenshot — PIN Login", "[P]"],
        ["36", "Screenshot — Seller POS (Auto Mode)", "[P]"],
        ["37", "Screenshot — Seller POS (Manual Mode)", "[P]"],
        ["38", "Screenshot — Price Inquiry", "[P]"],
        ["39", "Screenshot — Product Training", "[P]"],
        ["40", "Screenshot — Owner / Admin Dashboard (Inventory)", "[P]"],
        ["41", "Screenshot — Owner / Admin Dashboard (Reports)", "[P]"],
        ["42", "Screenshot — Customer-Facing Display", "[P]"],
        ["43", "Photograph of a Printed Sample Receipt", "[P]"],
        ["44", "Confusion Matrix — Recognition Test Set", "[P]"],
    ]
    s.append(make_table(rows, [0.7 * inch, 4.8 * inch, 0.9 * inch]))
    s.append(page_break())
    return s


def list_of_tables():
    s = []
    s.append(p("<b>List of Tables</b>", BODY_CENTER))
    s.append(gap(0.2))
    rows = [
        ["Table", "Title", "Page"],
        ["1", "Final Bill of Materials", "[P]"],
        ["2", "Recognition Accuracy per Produce Class", "[P]"],
        ["3", "Strict vs. Balanced AI Profile Comparison", "[P]"],
        ["4", "Weighing Accuracy at Reference Weights", "[P]"],
        ["5", "Repeatability Test Data", "[P]"],
        ["6", "Transaction Time — Manual vs. SmartPOS", "[P]"],
        ["7", "ISO/IEC 25010 Weighted-Mean Ratings", "[P]"],
        ["8", "Verbal Interpretation Scale (Likert weighted mean)", "[P]"],
        ["9", "Vendor Usability Survey Summary", "[P]"],
        ["10", "Test Cases Executed", "[P]"],
        ["11", "Calendar of Activities (planned vs. actual)", "[P]"],
    ]
    s.append(make_table(rows, [0.7 * inch, 4.8 * inch, 0.9 * inch]))
    s.append(page_break())
    return s


def list_of_abbreviations():
    s = []
    s.append(p("<b>List of Abbreviations and Acronyms</b>", BODY_CENTER))
    s.append(gap(0.2))
    rows = [
        ["Abbreviation", "Meaning"],
        ["API", "Application Programming Interface"],
        ["BSCpE", "Bachelor of Science in Computer Engineering"],
        ["CNN", "Convolutional Neural Network"],
        ["CSI", "Camera Serial Interface"],
        ["CUPS", "Common Unix Printing System"],
        ["DSI", "Display Serial Interface"],
        ["EMA", "Exponential Moving Average"],
        ["GPIO", "General-Purpose Input/Output"],
        ["GUI", "Graphical User Interface"],
        ["HDMI", "High-Definition Multimedia Interface"],
        ["HX711", "24-bit ADC Load-Cell Amplifier"],
        ["ICT", "Information and Communications Technology"],
        ["IoT", "Internet of Things"],
        ["ISO/IEC", "International Organization for Standardization / "
                   "International Electrotechnical Commission"],
        ["k-NN", "k-Nearest Neighbors"],
        ["MJPEG", "Motion JPEG"],
        ["MSME", "Micro, Small, and Medium Enterprise"],
        ["OS", "Operating System"],
        ["PIN", "Personal Identification Number"],
        ["POS", "Point of Sale"],
        ["QR", "Quick Response (code)"],
        ["RAM", "Random-Access Memory"],
        ["RRL", "Review of Related Literature"],
        ["SBC", "Single-Board Computer"],
        ["SCK / DOUT", "Serial Clock / Data Out (HX711 lines)"],
        ["SQL", "Structured Query Language"],
        ["UI / UX", "User Interface / User Experience"],
        ["USB", "Universal Serial Bus"],
        ["V4L2", "Video for Linux 2"],
        ["WAL", "Write-Ahead Log (SQLite journal mode)"],
    ]
    s.append(make_table(rows, [1.3 * inch, 5.2 * inch]))
    s.append(page_break())
    return s


def build_front_matter():
    """All front-matter pages in order."""
    pages = []
    pages.extend(title_page())
    pages.extend(endorsement_form())
    pages.extend(approval_sheet())
    pages.extend(abstract_page())
    pages.extend(acknowledgement_page())
    pages.extend(dedication_page())
    pages.extend(table_of_contents())
    pages.extend(list_of_figures())
    pages.extend(list_of_tables())
    pages.extend(list_of_abbreviations())
    return pages
