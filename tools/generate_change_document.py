"""Generate the Manuscript Change Document PDF.

Produces docs/Manuscript_Change_Document.pdf describing every deviation between
the original thesis manuscript ("Inventory System and POS with Smart Weighing
Scale for Fresh Produce", November 2025) and the as-built SmartPOS system.
"""

import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    PageBreak,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_PATH = os.path.join(BASE_DIR, "docs", "Manuscript_Change_Document.pdf")


# Liberation Serif is metric-compatible with Times New Roman and contains
# the peso (₱, U+20B1) glyph that the built-in Times-Roman font does not.
_LIB_SERIF_DIR = "/usr/share/fonts/truetype/liberation"
pdfmetrics.registerFont(TTFont("BodySerif", f"{_LIB_SERIF_DIR}/LiberationSerif-Regular.ttf"))
pdfmetrics.registerFont(TTFont("BodySerif-Bold", f"{_LIB_SERIF_DIR}/LiberationSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("BodySerif-Italic", f"{_LIB_SERIF_DIR}/LiberationSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("BodySerif-BoldItalic", f"{_LIB_SERIF_DIR}/LiberationSerif-BoldItalic.ttf"))
pdfmetrics.registerFontFamily(
    "BodySerif",
    normal="BodySerif",
    bold="BodySerif-Bold",
    italic="BodySerif-Italic",
    boldItalic="BodySerif-BoldItalic",
)


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------

styles = getSampleStyleSheet()

BODY = ParagraphStyle(
    "BodyTNR",
    parent=styles["BodyText"],
    fontName="BodySerif",
    fontSize=12,
    leading=18,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
)

BODY_LEFT = ParagraphStyle(
    "BodyLeftTNR",
    parent=BODY,
    alignment=TA_LEFT,
)

H1 = ParagraphStyle(
    "H1TNR",
    parent=styles["Heading1"],
    fontName="BodySerif-Bold",
    fontSize=14,
    leading=18,
    alignment=TA_CENTER,
    spaceBefore=12,
    spaceAfter=10,
)

H2 = ParagraphStyle(
    "H2TNR",
    parent=styles["Heading2"],
    fontName="BodySerif-Bold",
    fontSize=13,
    leading=17,
    spaceBefore=12,
    spaceAfter=6,
    alignment=TA_LEFT,
)

H3 = ParagraphStyle(
    "H3TNR",
    parent=styles["Heading3"],
    fontName="BodySerif-Bold",
    fontSize=12,
    leading=16,
    spaceBefore=8,
    spaceAfter=4,
    alignment=TA_LEFT,
)

LABEL = ParagraphStyle(
    "Label",
    parent=BODY,
    fontName="BodySerif-Bold",
    fontSize=12,
    leading=16,
    alignment=TA_LEFT,
    spaceAfter=2,
)

TITLE_BIG = ParagraphStyle(
    "TitleBig",
    parent=styles["Title"],
    fontName="BodySerif-Bold",
    fontSize=18,
    leading=24,
    alignment=TA_CENTER,
    spaceAfter=20,
)

SUBTITLE = ParagraphStyle(
    "SubTitle",
    parent=BODY,
    fontName="BodySerif",
    fontSize=14,
    leading=18,
    alignment=TA_CENTER,
    spaceAfter=14,
)

CENTERED = ParagraphStyle(
    "Centered",
    parent=BODY,
    alignment=TA_CENTER,
)


# ---------------------------------------------------------------------------
# Page template with footer (page number, school)
# ---------------------------------------------------------------------------

def _on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("BodySerif-Italic", 10)
    canvas.drawString(inch, 0.5 * inch, "STI College Balayan")
    canvas.setFont("BodySerif", 10)
    canvas.drawRightString(LETTER[0] - inch, 0.5 * inch, str(doc.page))
    canvas.restoreState()


def build_doc(path):
    doc = BaseDocTemplate(
        path,
        pagesize=LETTER,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=0.9 * inch,
        title="Manuscript Change Document - SmartPOS",
        author="Lynbir Ace C. Banaag, Edrian M. Patulot, Aaron S. Villaluna",
    )
    frame = Frame(
        doc.leftMargin,
        doc.bottomMargin,
        doc.width,
        doc.height,
        id="normal",
    )
    template = PageTemplate(id="page", frames=[frame], onPage=_on_page)
    doc.addPageTemplates([template])
    return doc


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def p(text, style=BODY):
    return Paragraph(text, style)


def labeled(label_text, body_text):
    """Render '<b>Label.</b> body' as a single paragraph."""
    return Paragraph(
        f"<b>{label_text}.</b> {body_text}",
        BODY,
    )


def change_entry(number, title, manuscript, implemented, why_items, mss_ref=""):
    """Build a change entry. Returns a list of flowables.

    The header + manuscript-reference + first paragraph are kept together
    (so the entry never starts with a stranded header at the page bottom),
    but the rest of the entry is allowed to flow across pages so the
    section heading is not orphaned on its own page either.
    """
    flow = []
    head = f"{number}. {title}"
    header_block = [Paragraph(head, H3)]
    if mss_ref:
        header_block.append(Paragraph(f"<i>Manuscript reference: {mss_ref}</i>", BODY))
    header_block.append(labeled("In the manuscript", manuscript))
    flow.append(KeepTogether(header_block))

    flow.append(labeled("As implemented", implemented))
    flow.append(Paragraph("<b>Why this change was necessary:</b>", BODY))
    for item in why_items:
        flow.append(Paragraph(f"&bull;&nbsp;&nbsp;{item}", BODY_LEFT))
    flow.append(Spacer(1, 6))
    return flow


# ---------------------------------------------------------------------------
# Document content
# ---------------------------------------------------------------------------

def build_story():
    story = []

    # ----- Title page -----
    story.append(Spacer(1, 1.2 * inch))
    story.append(p("MANUSCRIPT CHANGE DOCUMENT", TITLE_BIG))
    story.append(p(
        "Documented deviations between the approved thesis manuscript "
        "and the as-built SmartPOS prototype",
        SUBTITLE,
    ))
    story.append(Spacer(1, 0.3 * inch))
    story.append(p("Reference Manuscript:", CENTERED))
    story.append(p(
        "<b>Inventory System and POS with Smart Weighing Scale "
        "for Fresh Produce</b>",
        CENTERED,
    ))
    story.append(p(
        "A Thesis Proposal Presented to the Faculty of the "
        "Information and Communications Technology Program, "
        "STI College Balayan (November 2025)",
        CENTERED,
    ))
    story.append(Spacer(1, 0.4 * inch))
    story.append(p("Proponents:", CENTERED))
    story.append(p("Lynbir Ace C. Banaag", CENTERED))
    story.append(p("Edrian M. Patulot", CENTERED))
    story.append(p("Aaron S. Villaluna", CENTERED))
    story.append(Spacer(1, 0.5 * inch))
    story.append(p("In Partial Fulfilment of the Requirements for the Degree", CENTERED))
    story.append(p("Bachelor of Science in Computer Engineering", CENTERED))
    story.append(Spacer(1, 0.6 * inch))
    story.append(p("Document Date: May 2026", CENTERED))
    story.append(PageBreak())

    # ----- Document control / revision page -----
    story.append(p("Document Control", H1))
    control_data = [
        ["Field", "Value"],
        ["Document Title", "Manuscript Change Document"],
        ["Reference Manuscript",
         "Inventory System and POS with Smart Weighing Scale "
         "for Fresh Produce (Nov 2025)"],
        ["Project Name", "SmartPOS"],
        ["Document Date", "May 2026"],
        ["Document Type", "Engineering Change Log / Manuscript Revision Notice"],
        ["Distribution",
         "Thesis Adviser, Thesis Coordinator, Lead Panelist, Panel Members"],
        ["Status", "For review prior to manuscript final-bound submission"],
    ]
    table = Table(control_data, colWidths=[1.6 * inch, 4.4 * inch])
    table.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), "BodySerif", 11),
        ("FONT", (0, 0), (-1, 0), "BodySerif-Bold", 11),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAEAEA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.25 * inch))

    story.append(p("Purpose of this Document", H2))
    story.append(p(
        "This document enumerates every material deviation between the "
        "approved thesis manuscript and the implemented SmartPOS system. "
        "It is intended to serve three purposes: "
        "(1) to make the engineering rationale for each change explicit, "
        "so reviewers can evaluate whether the as-built system still "
        "fulfils the original objectives; "
        "(2) to serve as a guide for revising the final-bound manuscript, "
        "specifically the Hardware, Software, Block Diagram, Schematic, "
        "Limitations, and Budgetary Estimate sections; and "
        "(3) to provide a permanent engineering record of the design "
        "decisions taken during prototype construction and field testing."
    ))
    story.append(p(
        "Each entry below cites the original manuscript page or figure, "
        "states what was originally proposed, states what was actually "
        "built, and explains why the change was technically or "
        "operationally necessary. Where appropriate, supporting references "
        "to the project source code are also given."
    ))
    story.append(PageBreak())

    # ----- Summary table -----
    story.append(p("Summary of Changes (At a Glance)", H1))
    story.append(p(
        "The table below summarises the twelve changes documented in this "
        "report. Detailed entries follow on subsequent pages.",
    ))
    story.append(Spacer(1, 4))

    summary_rows = [
        ["#", "Area", "Manuscript", "As Implemented"],
        ["1", "Weighing chain",
         "HX711 → Raspberry Pi GPIO (direct)",
         "HX711 → Arduino → USB serial → Raspberry Pi"],
        ["2", "Central Processing Unit",
         "Raspberry Pi 4 Model B (4GB)",
         "Raspberry Pi 5"],
        ["3", "Cameras",
         "3× Pi Camera V2 over CSI",
         "3× USB webcams over USB / V4L2"],
        ["4", "HX711 driver",
         "Python hx711py library on the Pi",
         "Bogdan Necula's HX711 Arduino library + pyserial on Pi"],
        ["5", "Recognition engine",
         "Generic \"local pattern recognition\"",
         "MobileNetV2 (transfer learning) + k-NN (k=3) classifier"],
        ["6", "Database architecture",
         "Cloud-only (continuous internet required)",
         "Offline-first SQLite + optional background cloud sync"],
        ["7", "GUI input",
         "Tkinter only",
         "Tkinter + custom on-screen virtual keyboard"],
        ["8", "Recognition profile storage",
         "Stored exclusively in cloud catalog",
         "Local pickle file plus dataset directory on the Pi"],
        ["9", "Training workflow",
         "Owner-only, pre-sale Product Training",
         "Pre-sale training + Manual Post-Sale Training during checkout"],
        ["10", "Payment UX",
         "Static QR code, manual phone verification (limitation)",
         "Same limitation, but explicit GCash/QR button & verify dialog"],
        ["11", "Scale signal handling",
         "Generic \"calibration routines\"",
         "Multi-stage filter: median, EMA, deadband, jump, stability"],
        ["12", "Operational hardening",
         "Not addressed",
         "Rotating logs + printer retry queue + cloud retry/backoff"],
    ]

    cell_style = ParagraphStyle(
        "SummaryCell",
        parent=BODY_LEFT,
        fontName="BodySerif",
        fontSize=9.5,
        leading=12,
        spaceAfter=0,
        spaceBefore=0,
    )
    cell_header_style = ParagraphStyle(
        "SummaryHeader",
        parent=cell_style,
        fontName="BodySerif-Bold",
        fontSize=10,
    )
    summary_data = [[Paragraph(text, cell_header_style) for text in summary_rows[0]]]
    for row in summary_rows[1:]:
        summary_data.append([Paragraph(text, cell_style) for text in row])

    summary_table = Table(
        summary_data,
        colWidths=[0.35 * inch, 1.3 * inch, 2.4 * inch, 2.45 * inch],
        repeatRows=1,
    )
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAEAEA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(summary_table)
    story.append(PageBreak())

    # ----- HARDWARE CHANGES -----
    story.append(p("Hardware Changes", H1))

    story.extend(change_entry(
        1,
        "Insertion of an Arduino microcontroller between the HX711 amplifier "
        "and the Raspberry Pi",
        mss_ref=(
            "Figure 1 (Block Diagram, p. 7); Figure 8 "
            "(Schematic, p. 16); Figure 15 (HX711 Module, p. 31); "
            "Functional Description, p. 8"
        ),
        manuscript=(
            "The HX711 load-cell amplifier is shown wired directly to the "
            "Raspberry Pi's GPIO pins. The Pi is described as reading the "
            "HX711 over GPIO using the j-dohnalek/hx711py Python library "
            "(Figure 25, p. 35), with no microcontroller in the chain."
        ),
        implemented=(
            "An Arduino board sits between the HX711 and the Raspberry Pi. "
            "The HX711 SCK and DOUT lines are bit-banged by the Arduino "
            "(pins D2 and D3, see SmartScale_Arduino/SmartScale_Arduino.ino), "
            "which performs averaging, applies the calibration factor, and "
            "streams the resulting weight in grams over USB serial at "
            "9600 baud. The Raspberry Pi receives these readings through "
            "/dev/ttyACM0 using pyserial (drivers/scale_driver.py), "
            "converts them to kilograms, and applies application-level "
            "filtering."
        ),
        why_items=[
            "<b>Real-time timing requirements.</b> The HX711 protocol "
            "requires deterministic, microsecond-level toggling of the SCK "
            "line. Raspberry Pi OS is a general-purpose Linux distribution "
            "that does not guarantee real-time scheduling. When the Pi is "
            "simultaneously running the Tkinter GUI, three concurrent "
            "OpenCV camera streams, MobileNetV2 inference, the cloud-sync "
            "worker, and CUPS printing, GPIO bit-banging is preempted often "
            "enough to produce corrupted reads, ghost weights, and dropouts "
            "during real selling. An Arduino is a deterministic, "
            "single-task microcontroller and produces clean, timing-correct "
            "reads.",
            "<b>Hardware decoupling.</b> The scale continues to deliver "
            "valid readings even when the Pi UI freezes, restarts, or is "
            "updated. This separation of concerns is critical in a market "
            "deployment, where a frozen GUI must not corrupt the underlying "
            "weight measurement.",
            "<b>Calibration becomes self-contained.</b> The calibration "
            "factor lives in firmware on the Arduino (see "
            "Calibration_Sketch/Calibration_Sketch.ino), so calibration "
            "can be performed independently of the POS application using "
            "only the Arduino IDE’s serial monitor.",
            "<b>Electrical safety and signal levels.</b> The HX711 board "
            "is a 5V part. Driving it from the 3.3V Pi GPIO is borderline "
            "in noisy environments. The Arduino natively handles 5V logic "
            "and isolates any miswiring on the load-cell side from the "
            "more expensive Raspberry Pi.",
            "<b>Aligned with reviewed literature.</b> Villanueva et al. "
            "(2021), already cited in the RRL, explicitly recommends a "
            "microcontroller-based weight monitoring stack for the same "
            "Philippine context."
        ],
    ))

    story.extend(change_entry(
        2,
        "Central Processing Unit upgraded from Raspberry Pi 4 Model B (4GB) "
        "to Raspberry Pi 5",
        mss_ref=(
            "Figure 1 (Block Diagram, p. 7); Figure 14 "
            "(Raspberry Pi 4 Model B, p. 30); Budgetary Estimate (p. 40)"
        ),
        manuscript=(
            "The CPU specified throughout the manuscript is the "
            "Raspberry Pi 4 Model B with 4GB RAM, with one line item in the "
            "budget at ₱3,744.00."
        ),
        implemented=(
            "The implementation runs on a Raspberry Pi 5. All firmware, "
            "operating system, and library versions in requirements.txt "
            "have been verified against Pi 5 hardware."
        ),
        why_items=[
            "<b>CPU throughput for AI inference.</b> The actual workload "
            "(MobileNetV2 feature extraction running over three live "
            "camera streams, plus k-NN search) is significantly heavier "
            "than the manuscript anticipated. The Pi 5’s Cortex-A76 "
            "cores are roughly two to three times faster than the Pi 4’s "
            "A72 cores, which keeps end-to-end recognition latency within "
            "the budget required for a real-time POS interaction.",
            "<b>USB and I/O bandwidth.</b> Three USB cameras streaming "
            "MJPEG, plus the Arduino serial link, plus the thermal printer, "
            "plus the customer display, exceed the practical USB 2.0 "
            "bandwidth available on a Pi 4. The Pi 5’s improved USB 3.0 "
            "subsystem handles this load without dropped frames.",
            "<b>RAM headroom.</b> TensorFlow + OpenCV + scikit-learn + "
            "Tkinter together can exceed 2GB of resident memory once "
            "recognition profiles are loaded. The Pi 5 (4–8GB SKUs) "
            "provides headroom without forcing the system into swap, "
            "which on a Class-10 SD card would severely degrade response "
            "time.",
            "<b>Power delivery to peripherals.</b> The Pi 5’s power "
            "subsystem provides more current to attached USB devices "
            "(Arduino, three cameras, printer), reducing brown-outs and "
            "USB renumeration events that were observed during initial "
            "Pi 4 bring-up.",
            "<b>Supply availability.</b> Pi 4 stock has become "
            "increasingly scarce in the Philippine market in favor of "
            "the Pi 5; standardising on the Pi 5 future-proofs the "
            "deployment and replacement units."
        ],
    ))

    story.extend(change_entry(
        3,
        "Cameras changed from Raspberry Pi Camera Module V2 (CSI) to "
        "USB webcams (V4L2)",
        mss_ref=(
            "Multi-Camera System (p. 8); Pattern Recognition Module "
            "(p. 5–6); Budgetary Estimate, line "
            "“Raspberry Pi Camera Module V2 8 Megapixel ×3” "
            "(p. 40)"
        ),
        manuscript=(
            "Three integrated cameras connect over the Camera Serial "
            "Interface (CSI). The budget table lists three units of the "
            "Raspberry Pi Camera Module V2 8 Megapixel for ₱4,800.00 "
            "(₱1,600 each)."
        ),
        implemented=(
            "Three generic USB webcams are discovered through V4L2 "
            "(/dev/video*) with a stable ordering computed from "
            "/dev/v4l/by-id/*-video-index0 paths "
            "(drivers/camera_driver.py:80–100). MJPEG hardware "
            "compression is enabled to reduce CPU load."
        ),
        why_items=[
            "<b>CSI port count.</b> A standard Raspberry Pi exposes only "
            "one to two CSI camera ports. Driving three CSI cameras "
            "simultaneously requires an add-on multiplexer board "
            "(e.g., Arducam multi-camera adapter), which adds an external "
            "ribbon-cable harness, a separate driver layer, and a single "
            "point of failure. USB cameras avoid this entirely.",
            "<b>Field replaceability.</b> A USB webcam can be unplugged "
            "and replaced in seconds with no disassembly. CSI cameras "
            "require opening the enclosure and reseating delicate ribbon "
            "cables, which is unacceptable for a vendor-operated POS in a "
            "wet-market environment.",
            "<b>Cost.</b> Generic 1080p USB webcams are widely available "
            "locally at roughly ₱500–₱800 each, while the "
            "official Pi Camera V2 module is increasingly difficult to "
            "source and is priced at ₱1,600 each in the original "
            "budget. Replacing them reduces the camera line item by "
            "approximately ₱2,400.",
            "<b>Library compatibility.</b> USB cameras work directly with "
            "the standard cv2.VideoCapture + V4L2 stack, with reliable "
            "MJPEG and frame-rate control. CSI cameras on Pi 5 require "
            "the libcamera stack rather than the legacy raspicam path, "
            "which would have added migration risk on top of every other "
            "change."
        ],
    ))

    story.append(PageBreak())

    # ----- SOFTWARE CHANGES -----
    story.append(p("Software Stack Changes", H1))

    story.extend(change_entry(
        4,
        "Weight-driver replaced: Python hx711py on the Pi → "
        "Bogdan Necula’s HX711 Arduino library + pyserial on the Pi",
        mss_ref="Figure 25. HX711 Python Library (p. 35)",
        manuscript=(
            "Figure 25 cites the j-dohnalek/hx711py library as the "
            "specialized software module “for interfacing with the "
            "HX711 analog-to-digital converter” on the Raspberry Pi."
        ),
        implemented=(
            "The HX711 protocol is implemented in C++ on the Arduino "
            "using Bogdan Necula’s widely used HX711 Arduino library "
            "(#include \"HX711.h\"). On the Pi, the only weight-related "
            "dependency is pyserial, which reads pre-processed weight "
            "lines from /dev/ttyACM0."
        ),
        why_items=[
            "<b>Direct consequence of Change #1.</b> Once the HX711 was "
            "moved behind the Arduino, the Python HX711 library on the "
            "Pi became dead weight — the Pi no longer talks to the "
            "amplifier directly.",
            "<b>Reliability of the Arduino library.</b> The C++ HX711 "
            "library is mature, runs against bare-metal AVR timers, and "
            "is the de facto reference implementation cited across "
            "Arduino tutorials and academic projects, including the "
            "Villanueva et al. (2021) reference in this thesis’s RRL.",
            "<b>Lower Pi-side dependency footprint.</b> pyserial is a "
            "pure-Python module with no native build requirements, "
            "whereas hx711py depends on RPi.GPIO and direct memory access "
            "to /dev/gpiomem, which behaves differently between Pi 4 and "
            "Pi 5 firmware revisions."
        ],
    ))

    story.extend(change_entry(
        5,
        "Recognition engine made explicit: MobileNetV2 (transfer learning) "
        "feature extractor + k-Nearest Neighbors classifier",
        mss_ref=(
            "Pattern Recognition Module (p. 5–6); Product Training "
            "Module (p. 6); Figure 6 Product Training Process (p. 14)"
        ),
        manuscript=(
            "The manuscript describes a generic “local pattern "
            "recognition module” that “uses the visual features "
            "stored in the Product Catalog to locally identify the "
            "produce.” No model architecture, training algorithm, or "
            "classifier is specified."
        ),
        implemented=(
            "Recognition is a two-stage pipeline (modules/ai_engine.py): "
            "(a) MobileNetV2 with ImageNet-pretrained weights "
            "(via tensorflow.keras.applications) extracts a fixed-length "
            "feature vector from each captured frame, and (b) a "
            "scikit-learn KNeighborsClassifier (k=3, distance-weighted) "
            "matches that vector against profiles persisted in "
            "recognition_profiles.pkl. Two operator-tunable recognition "
            "profiles — strict and balanced — are exposed via "
            "config.py:80–103, governing thresholds for confidence, "
            "vote count, lock-hold time, and weight transition windows."
        ),
        why_items=[
            "<b>Edge-deployable model.</b> Training a CNN from scratch on "
            "a Raspberry Pi is impractical. MobileNetV2 is roughly 14 MB, "
            "specifically engineered for mobile/edge inference, and ships "
            "with ImageNet-pretrained weights that already separate "
            "natural-image classes (including produce) into a useful "
            "feature space.",
            "<b>k-NN over a fixed softmax head.</b> A k-NN matcher allows "
            "the Owner to register a brand-new produce type at run time "
            "via the Product Training module without retraining a neural "
            "network. The system can learn a new fruit in seconds. This "
            "directly satisfies the manuscript objective “To create a "
            "product training module that allows an owner to build the "
            "pattern recognition database” (p. 4).",
            "<b>Operator-tunable strictness.</b> Real markets vary widely "
            "in lighting and produce condition. The strict and balanced "
            "profiles let the deployment trade off recognition latency "
            "versus false-positive risk without code changes."
        ],
    ))

    story.extend(change_entry(
        6,
        "Database architecture changed from cloud-only to offline-first "
        "SQLite with optional background cloud sync",
        mss_ref=(
            "Cloud Database in Functional Description (p. 8); "
            "Limitation — “Requirement for Continuous Internet "
            "Connectivity” (p. 21)"
        ),
        manuscript=(
            "All product data, transaction records, sales history, and "
            "user accounts are described as living in a remote Cloud "
            "Database. The manuscript explicitly accepts the limitation: "
            "“If connectivity is lost, no new sales transactions can "
            "be processed.” (p. 21)."
        ),
        implemented=(
            "The primary store is a local SQLite database "
            "(data/smart_pos.db) opened in WAL journal mode for "
            "concurrent reads "
            "(modules/db_manager.py:30–36). A background "
            "CloudSyncWorker (modules/cloud_sync.py) batches new "
            "transactions and pushes them to a configurable cloud "
            "endpoint (Supabase, or the local Flask receiver at "
            "cloud_sync_server/app.py for thesis demo) when the network "
            "is reachable, with exponential backoff and jitter on retry. "
            "Cloud sync is opt-in via SMARTPOS_CLOUD_SYNC_ENABLED."
        ),
        why_items=[
            "<b>Operational reality of the target environment.</b> "
            "Philippine wet/fresh-produce markets have unreliable mobile "
            "data and frequent power dips. A cloud-only design makes the "
            "system unusable during exactly the busy hours when speed "
            "matters most. Offline-first eliminates this failure mode "
            "outright.",
            "<b>Customer-facing latency.</b> Sales must complete in "
            "seconds. Round-tripping every cart update to a cloud "
            "database, even on a good connection, adds tens to hundreds "
            "of milliseconds per operation, which compounds during a "
            "multi-item sale.",
            "<b>Data integrity guarantees.</b> SQLite WAL combined with "
            "the retry-with-backoff sync worker guarantees no transaction "
            "is lost even on intermittent connectivity. The manuscript’s "
            "design would simply refuse to record sales offline.",
            "<b>Cited literature already supports this.</b> Tanaman et "
            "al. (2023) and Moreno et al. (2023) in the RRL recommend "
            "resilience and simplicity in MSME POS deployments. "
            "Offline-first is the operational expression of that "
            "recommendation.",
            "<b>Reduced limitation in the final manuscript.</b> The "
            "Limitations section can be revised: the system no longer "
            "requires continuous internet for sales — only for cloud "
            "reporting, which is now a value-add rather than a "
            "prerequisite."
        ],
    ))

    story.extend(change_entry(
        7,
        "GUI extended with a custom on-screen virtual keyboard",
        mss_ref=(
            "Tkinter GUI Framework (Figure 24, p. 35); Vendor Interface "
            "Module (p. 5)"
        ),
        manuscript=(
            "Tkinter is named as the GUI framework with no further "
            "discussion of input methods. The hardware list does not "
            "include a physical keyboard."
        ),
        implemented=(
            "Tkinter is retained, augmented by a custom on-screen "
            "virtual keyboard (ui/virtual_keyboard.py) that pops up over "
            "the appropriate input field. It is used at PIN-based login, "
            "in product training (entering produce names and "
            "price-per-kilogram), and in catalog search."
        ),
        why_items=[
            "<b>No physical keyboard in the deployment.</b> The hardware "
            "footprint and budget intentionally exclude a USB keyboard. "
            "Without an on-screen keyboard, the Owner could not enter "
            "names or PINs at all on a touch-only system.",
            "<b>Touch-friendly key sizes.</b> A custom keyboard widget "
            "lets the proponents size the keys appropriately for the "
            "10-inch capacitive touchscreen and for users wearing "
            "gloves or with wet hands."
        ],
    ))

    story.extend(change_entry(
        8,
        "Recognition profiles persisted locally on the Pi rather than "
        "exclusively in the cloud catalog",
        mss_ref=(
            "Product Catalog Module (p. 6); Functional Description, "
            "Cloud Database (p. 8)"
        ),
        manuscript=(
            "Recognition profiles for trained produce live in the "
            "Cloud Database as part of the Product Catalog."
        ),
        implemented=(
            "Recognition profiles are stored as a pickle file at the "
            "path defined by the SMARTPOS_PROFILES_PATH environment "
            "variable (default: recognition_profiles.pkl in the project "
            "root). A dataset directory holding reference images is "
            "configured by SMARTPOS_DATASET_DIR (config.py:42–54). "
            "Catalog metadata (names, prices, stock) still lives in the "
            "SQLite database and may be cloud-synced."
        ),
        why_items=[
            "<b>Recognition latency.</b> Loading recognition profiles "
            "from the cloud at every weighing event would add network "
            "round-trips to a hot path that runs many times per minute. "
            "A local pickle is read once at startup.",
            "<b>Direct consequence of Change #6.</b> Once the system is "
            "offline-first, the recognition profiles must also be "
            "available offline.",
            "<b>Operational tooling.</b> A file-on-disk profile is easy "
            "to back up, version, copy between development and "
            "production units, and restore after an SD-card swap."
        ],
    ))

    story.append(PageBreak())

    # ----- FEATURE / WORKFLOW CHANGES -----
    story.append(p("Feature and Workflow Changes", H1))

    story.extend(change_entry(
        9,
        "Manual Post-Sale Training mode added (new feature)",
        mss_ref="Product Training Module (p. 6); Figure 6 (p. 14)",
        manuscript=(
            "Product Training is described as an Owner-only, pre-sale "
            "activity. The Seller role has no access to training, and "
            "training cannot occur during a transaction."
        ),
        implemented=(
            "A toggleable Manual Post-Sale Training mode "
            "(MANUAL_POST_SALE_TRAINING_ENABLED in config.py:121–127, "
            "UI controls in ui/seller_pos.py around line 200 and a "
            "post-sale handler near line 580) lets the seller, during a "
            "live transaction, capture additional reference frames of "
            "an item that was misidentified or had low confidence, "
            "queue them, and run a training update after checkout."
        ),
        why_items=[
            "<b>Gradual visual drift.</b> Real produce changes appearance "
            "over a season — colour shifts with ripeness, shape varies "
            "with sourcing, and surface dirt/water alters apparent "
            "texture. A one-shot Owner training session cannot capture "
            "this drift; the model must learn continuously.",
            "<b>Catches recognition failures at the point of failure.</b> "
            "When the AI guesses wrong, the seller corrects it inside "
            "the same workflow without abandoning the sale. This was a "
            "direct response to field observations during prototype "
            "testing.",
            "<b>Aligns with the engineering design process</b> "
            "(Figure 13, p. 28). The Test → Improve loop produced this "
            "feature as a refinement after evaluating the prototype "
            "against real vendors."
        ],
    ))

    story.extend(change_entry(
        10,
        "Payment UX expanded with a first-class GCash/QR button and "
        "verification dialog (limitation unchanged)",
        mss_ref="Limitation — Absence of Integrated Payment Processing (p. 21)",
        manuscript=(
            "The system displays a static QR code; the vendor must "
            "manually verify on their personal phone that the digital "
            "payment was received. The manuscript records this as an "
            "explicit limitation."
        ),
        implemented=(
            "The same limitation still applies, but the checkout dialog "
            "now offers an explicit “PAY VIA GCASH / QR” button "
            "(ui/seller_pos.py:1546–1550) that pushes the QR code "
            "to the customer-facing display, plus a verification dialog "
            "where the seller confirms whether the GCash payment was "
            "received. Cash remains the default mode."
        ),
        why_items=[
            "<b>Discoverability.</b> Promoting QR payment from an implied "
            "fallback to a labeled button matches how vendors actually "
            "want to operate during checkout.",
            "<b>Auditability.</b> The verification dialog produces a "
            "clear payment_method record in the transaction log, which "
            "the manuscript’s static-QR description did not specify."
        ],
    ))

    story.extend(change_entry(
        11,
        "Scale signal handling engineered as an explicit, multi-stage "
        "filter pipeline",
        mss_ref=(
            "Improve: Redesign as Needed — “Calibration routines "
            "and error handling were strengthened” (p. 30)"
        ),
        manuscript=(
            "The methodology mentions strengthened calibration and error "
            "handling but does not describe an algorithm."
        ),
        implemented=(
            "A multi-stage filter (drivers/scale_driver.py:91–126) "
            "combines: a median window over recent samples; an "
            "exponential moving average with adaptive alpha (faster "
            "alpha when a large jump is detected); a deadband to "
            "suppress sub-perceptible jitter; a zero threshold to snap "
            "near-empty readings to zero; and a stability window that "
            "averages over consecutive in-range samples to publish a "
            "stable weight. All thresholds are surfaced in "
            "config.py:135–141."
        ),
        why_items=[
            "<b>Live load cells are noisy.</b> Air movement, table "
            "vibration, ambient temperature shift, and cable flex all "
            "produce visible jitter in the raw HX711 signal.",
            "<b>The recognition pipeline depends on a stable trigger.</b> "
            "MobileNetV2 capture is gated on “weight stabilised” "
            "(see Figure 3, Automated Sales Process, p. 11). Without a "
            "robust stability detector, the AI either fires too often "
            "(wasting CPU) or never (stalling the sale).",
            "<b>Tunability.</b> Different scales and platters need "
            "different thresholds; exposing them in config.py avoids "
            "code changes per deployment."
        ],
    ))

    story.extend(change_entry(
        12,
        "Operational hardening: structured rotating logs and a printer "
        "retry queue",
        mss_ref="Not addressed in the manuscript",
        manuscript=(
            "The manuscript does not describe logging, log retention, "
            "or recovery behaviour for the thermal printer."
        ),
        implemented=(
            "Centralised logging is configured in "
            "modules/logging_setup.py and produces rotating files under "
            "data/logs/ (size-capped via SMARTPOS_LOG_MAX_BYTES, kept "
            "with SMARTPOS_LOG_BACKUP_COUNT). A printer retry queue "
            "(config keys PRINT_MAX_RETRIES, PRINT_RETRY_BASE_SECONDS, "
            "PRINT_RETRY_MAX_SECONDS, PRINT_RETRY_JITTER_SECONDS, "
            "PRINT_RETRY_WORKER_INTERVAL_SECONDS, "
            "PRINT_RETRY_BATCH_SIZE) re-prints receipts with "
            "exponential backoff when the thermal printer is "
            "temporarily unavailable."
        ),
        why_items=[
            "<b>Thermal printers fail intermittently in market "
            "environments.</b> Paper jams, USB disconnects, and CUPS "
            "queue stalls all happen. Without retries, a sale is "
            "recorded but the receipt is lost. With retries, queued "
            "receipts re-print as soon as the printer recovers.",
            "<b>Diagnosability after the fact.</b> When a vendor "
            "reports a problem the next day, rotating logs make it "
            "possible to reconstruct what happened. Without them, "
            "field debugging is essentially guesswork.",
            "<b>Bounded disk usage.</b> Size-capped, rotating logs stop "
            "the SD card from filling up over weeks of operation."
        ],
    ))

    story.append(PageBreak())

    # ----- BUDGET IMPACT -----
    story.append(p("Budget Impact", H1))
    story.append(p(
        "The hardware substitutions described above affect three line "
        "items of the budget table on page 40 of the manuscript. The "
        "table below summarises the change. Pi 5 and Arduino prices are "
        "indicative ranges based on Philippine retailers (e.g., "
        "Makerlab, e-Gizmo, DIY Electronics), surveyed at the time of "
        "writing."
    ))
    story.append(Spacer(1, 4))

    budget_rows = [
        ["Manuscript Line Item",
         "Original Cost",
         "Implemented",
         "Estimated Cost",
         "Net Change"],
        ["Raspberry Pi 4 Model B (4GB)",
         "₱3,744.00",
         "Raspberry Pi 5 (4–8GB)",
         "₱4,500.00 – ₱5,500.00",
         "+₱800 to +₱1,800"],
        ["(no entry)",
         "—",
         "Arduino Uno (or Nano-class clone)",
         "₱400.00 – ₱700.00",
         "+₱400 to +₱700"],
        ["3× Pi Camera Module V2 8MP",
         "₱4,800.00",
         "3× generic 1080p USB webcams",
         "₱1,500.00 – ₱2,400.00",
         "−₱2,400 to −₱3,300"],
        ["Net effect on total budget",
         "",
         "",
         "",
         "Approximately cost-neutral; "
         "may be slightly cheaper overall"],
    ]

    budget_cell = ParagraphStyle(
        "BudgetCell",
        parent=BODY_LEFT,
        fontName="BodySerif",
        fontSize=9.5,
        leading=12,
        spaceAfter=0,
        spaceBefore=0,
    )
    budget_cell_header = ParagraphStyle(
        "BudgetCellHeader",
        parent=budget_cell,
        fontName="BodySerif-Bold",
        fontSize=10,
    )
    budget_cell_total = ParagraphStyle(
        "BudgetCellTotal",
        parent=budget_cell,
        fontName="BodySerif-Bold",
    )
    budget_data = [[Paragraph(text, budget_cell_header) for text in budget_rows[0]]]
    for row in budget_rows[1:-1]:
        budget_data.append([Paragraph(text, budget_cell) for text in row])
    budget_data.append([Paragraph(text, budget_cell_total) for text in budget_rows[-1]])

    budget_table = Table(
        budget_data,
        colWidths=[1.55 * inch, 0.95 * inch, 1.55 * inch, 1.25 * inch, 1.2 * inch],
        repeatRows=1,
    )
    budget_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAEAEA")),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F4F4F4")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(budget_table)
    story.append(Spacer(1, 0.2 * inch))
    story.append(p(
        "<b>Net effect on the project total.</b> The Pi-5 and Arduino "
        "additions are largely offset by the savings from substituting "
        "USB webcams for Pi Camera modules, so the total project "
        "budget remains close to the original ₱14,886.00. The "
        "as-built configuration delivers materially better real-world "
        "reliability for a comparable cost."
    ))
    story.append(PageBreak())

    # ----- MANUSCRIPT REVISION CHECKLIST -----
    story.append(p("Manuscript Revision Checklist", H1))
    story.append(p(
        "The following sections of the manuscript should be edited to "
        "reflect the as-built system before final binding. Cross-reference "
        "the change entries above for justification text."
    ))

    rev_items = [
        ("Figure 1, Block Diagram of the Process (p. 7)",
         "Insert an Arduino block between the HX711 and the Raspberry Pi. "
         "The HX711 GPIO arrow becomes “Arduino → USB serial → "
         "Raspberry Pi”. Replace the “Raspberry Pi 4 Model B (4GB)” "
         "label with “Raspberry Pi 5”. Change the “Multi-Camera "
         "System” → “CSI” arrow into “Multi-Camera "
         "System → USB.”"),
        ("Figure 8, Schematic Diagram (p. 16)",
         "Re-draw to show: HX711 → Arduino (DOUT/SCK on D2/D3) → "
         "USB-B → Raspberry Pi 5 USB-A. Remove the GPIO HX711 wiring "
         "from the Pi."),
        ("Figure 14 caption and image (p. 30)",
         "Replace “Raspberry Pi 4 Model B” with "
         "“Raspberry Pi 5”, including a Pi 5 photograph and an "
         "updated specifications paragraph."),
        ("Figure 15 (p. 31), “30kg Digital Weighing Scale with Load "
         "Cell and HX711 Module”",
         "Update the descriptive paragraph to clarify that the HX711 is "
         "read by an Arduino, which forwards measurements over USB to "
         "the Pi."),
        ("Figure 25 (p. 35), “HX711 Python Library”",
         "Remove or replace this figure. Substitute with a figure for "
         "“Bogdan Necula’s HX711 Arduino Library” in the "
         "software list, and add pyserial as a Pi-side dependency."),
        ("Hardware list — add an Arduino entry (p. 30–37)",
         "Add a new hardware subsection “Arduino Uno (or Nano-class "
         "compatible)” with photo, role description, and pin "
         "summary (D2 = SCK, D3 = DOUT, USB to Pi)."),
        ("Software list — add Arduino IDE (Section Hardware/Software, "
         "p. 30–37)",
         "Add Arduino IDE as a development tool used to compile and "
         "flash SmartScale_Arduino.ino and Calibration_Sketch.ino."),
        ("Software list — add MobileNetV2, scikit-learn, pyserial, "
         "SQLite",
         "Update the Software subsection to name MobileNetV2 (TensorFlow), "
         "scikit-learn KNeighborsClassifier, pyserial, and SQLite as "
         "the actual recognition and persistence stack."),
        ("Hardware list — cameras",
         "Replace “Raspberry Pi Camera Module V2 8 Megapixel ×3” "
         "with “3× USB webcams (1080p, MJPEG)” in the "
         "hardware photo block and budget table."),
        ("Limitations — “Requirement for Continuous Internet "
         "Connectivity” (p. 21)",
         "Re-write to reflect offline-first architecture: the system "
         "operates fully offline; cloud connectivity is required only "
         "for cross-device reporting and is not a prerequisite for "
         "sales."),
        ("Budgetary Estimate (p. 40)",
         "Apply the changes in the Budget Impact section above: replace "
         "the Pi 4 row with a Pi 5 row, replace the three Pi Camera "
         "rows with three USB webcam rows, and add a new Arduino row. "
         "Recompute the total."),
        ("Methodology — Plan and Create phases (p. 29–30)",
         "Add one paragraph each documenting the introduction of the "
         "Arduino microcontroller layer, the move to offline-first "
         "SQLite, and the choice of MobileNetV2 + k-NN as the "
         "recognition stack."),
    ]

    rev_table_data = [["Manuscript Section", "Required Edit"]]
    for section, edit in rev_items:
        rev_table_data.append([Paragraph(section, BODY_LEFT), Paragraph(edit, BODY_LEFT)])
    rev_table = Table(
        rev_table_data,
        colWidths=[2.4 * inch, 4.1 * inch],
        repeatRows=1,
    )
    rev_table.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, 0), "BodySerif-Bold", 11),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAEAEA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(rev_table)
    story.append(PageBreak())

    # ----- CLOSING NOTE -----
    story.append(p("Closing Note", H1))
    story.append(p(
        "All changes documented above were made during the "
        "Test → Improve phase of the engineering design process "
        "(Figure 13, p. 28) in direct response to either prototype "
        "field-testing or verified technical limitations of the "
        "originally proposed configuration. None of these changes "
        "alter the General Objective or any of the Specific Objectives "
        "stated on page 4 of the manuscript:"
    ))
    objectives = [
        "To design a smart weighing system that accurately measures "
        "product weight — <b>still satisfied</b>, with improved "
        "accuracy due to the dedicated Arduino path and the multi-stage "
        "filter.",
        "To develop a local pattern recognition module using three "
        "integrated cameras — <b>still satisfied</b>, now made "
        "concrete with MobileNetV2 + k-NN over three USB cameras.",
        "To create a product training module — <b>still satisfied</b>, "
        "extended with a Manual Post-Sale Training capability.",
        "To develop a POS module that applies the correct price per "
        "kilogram — <b>still satisfied</b>.",
        "To develop a price inquiry module — <b>still satisfied</b>.",
        "To develop integrated sales tracking with daily reports — "
        "<b>still satisfied</b>, and now resilient to internet outages.",
        "To implement multi-user authentication and role-based access — "
        "<b>still satisfied</b>, with the addition of a virtual "
        "keyboard for PIN entry.",
    ]
    for obj in objectives:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{obj}", BODY_LEFT))

    story.append(Spacer(1, 0.2 * inch))
    story.append(p(
        "<b>Items the proponents may also wish to add to this document, "
        "subject to adviser approval:</b>"
    ))
    optional_items = [
        "A side-by-side updated block diagram (manuscript ↔ as-built) "
        "as an additional figure in this change document.",
        "A photograph or rendered figure of the as-built unit showing the "
        "Arduino enclosure and the three USB webcams in their pyramid "
        "layout, to accompany Figures 9–12.",
        "An updated Calendar of Activities entry (p. 38–39) noting the "
        "additional sub-tasks introduced by the Arduino bring-up "
        "(firmware development, calibration sketch, USB enumeration "
        "testing) and the offline-first migration (SQLite schema design, "
        "cloud sync worker).",
        "A formal hardware bill of materials revision number (e.g., "
        "BoM Rev B) referenced from the Budgetary Estimate, so that "
        "panelists can trace future cost changes against a stable "
        "baseline.",
        "A short “Acceptance criteria delta” section describing "
        "any test cases that were added or modified as a result of the "
        "changes (for example, “sale completes successfully with "
        "Wi-Fi disconnected”, which would not have been a valid "
        "test under the manuscript’s cloud-only design).",
        "A sentence in the Synthesis (p. 27) acknowledging that "
        "Villanueva et al. (2021) directly motivates the Arduino layer, "
        "and that Tanaman et al. (2023) and Moreno et al. (2023) "
        "directly motivate the offline-first architecture, "
        "strengthening the link between the RRL and the as-built "
        "decisions.",
    ]
    for it in optional_items:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{it}", BODY_LEFT))

    story.append(Spacer(1, 0.2 * inch))
    story.append(p(
        "If any of the items above (or any other change you recall) is "
        "missing from this document, please raise it so it can be "
        "incorporated before this change document is endorsed alongside "
        "the final-bound manuscript."
    ))

    return story


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc = build_doc(OUTPUT_PATH)
    doc.build(build_story())
    print(f"Wrote: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
