"""Generate the Final Defense Manuscript Additions PDF.

Produces docs/Final_Defense_Manuscript_Additions.pdf describing what must
be added to the approved proposal-defense manuscript ("Inventory System
and POS with Smart Weighing Scale for Fresh Produce", November 2025) to
prepare it for the working-project (final/oral) defense and for final
binding.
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
OUTPUT_PATH = os.path.join(
    BASE_DIR, "docs", "Final_Defense_Manuscript_Additions.pdf"
)


# Liberation Serif is metric-compatible with Times New Roman and contains
# the peso (₱, U+20B1) glyph that the built-in Times-Roman font does not.
_LIB_SERIF_DIR = "/usr/share/fonts/truetype/liberation"
for _name, _file in (
    ("BodySerif", "LiberationSerif-Regular.ttf"),
    ("BodySerif-Bold", "LiberationSerif-Bold.ttf"),
    ("BodySerif-Italic", "LiberationSerif-Italic.ttf"),
    ("BodySerif-BoldItalic", "LiberationSerif-BoldItalic.ttf"),
):
    pdfmetrics.registerFont(TTFont(_name, f"{_LIB_SERIF_DIR}/{_file}"))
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
BODY_LEFT = ParagraphStyle("BodyLeftTNR", parent=BODY, alignment=TA_LEFT)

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
CENTERED = ParagraphStyle("Centered", parent=BODY, alignment=TA_CENTER)
NOTE = ParagraphStyle(
    "Note",
    parent=BODY_LEFT,
    fontName="BodySerif-Italic",
    fontSize=11,
    leading=15,
    spaceAfter=8,
)

CELL = ParagraphStyle(
    "TableCell",
    parent=BODY_LEFT,
    fontName="BodySerif",
    fontSize=10,
    leading=13,
    spaceAfter=0,
    spaceBefore=0,
)
CELL_BOLD = ParagraphStyle(
    "TableCellBold",
    parent=CELL,
    fontName="BodySerif-Bold",
)


# ---------------------------------------------------------------------------
# Page template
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
        title="Final Defense Manuscript Additions - SmartPOS",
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


def bullet(text):
    return Paragraph(f"&bull;&nbsp;&nbsp;{text}", BODY_LEFT)


def numbered(text, n):
    return Paragraph(f"{n}.&nbsp;&nbsp;{text}", BODY_LEFT)


def make_table(rows, col_widths, header=True, total_row=False):
    """Wrap each cell in a Paragraph so text wraps within column width."""
    data = []
    for i, row in enumerate(rows):
        styled_row = []
        for cell in row:
            if i == 0 and header:
                styled_row.append(Paragraph(cell, CELL_BOLD))
            elif total_row and i == len(rows) - 1:
                styled_row.append(Paragraph(cell, CELL_BOLD))
            else:
                styled_row.append(Paragraph(cell, CELL))
        data.append(styled_row)
    table = Table(data, colWidths=col_widths, repeatRows=1 if header else 0)
    style_cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        style_cmds.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAEAEA")))
    if total_row:
        style_cmds.append(
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F4F4F4"))
        )
    table.setStyle(TableStyle(style_cmds))
    return table


def addition_block(number, title, why, what_to_write, suggested_subheads=None,
                   notes=None):
    """One detailed “addition” entry. Returns a list of flowables."""
    flow = []
    head = f"{number}. {title}"
    header_block = [Paragraph(head, H3)]
    header_block.append(Paragraph(f"<b>Why this is needed:</b> {why}", BODY))
    flow.append(KeepTogether(header_block))
    flow.append(Paragraph("<b>What to write:</b>", BODY))
    if isinstance(what_to_write, str):
        flow.append(Paragraph(what_to_write, BODY))
    else:
        for item in what_to_write:
            flow.append(bullet(item))
    if suggested_subheads:
        flow.append(Paragraph("<b>Suggested subheadings (in order):</b>", BODY))
        for i, sub in enumerate(suggested_subheads, 1):
            flow.append(numbered(sub, i))
    if notes:
        flow.append(Paragraph(f"<b>Notes.</b> {notes}", BODY))
    flow.append(Spacer(1, 6))
    return flow


# ---------------------------------------------------------------------------
# Document content
# ---------------------------------------------------------------------------

def build_story():
    story = []

    # ----- Title page -----
    story.append(Spacer(1, 1.0 * inch))
    story.append(p("FINAL DEFENSE MANUSCRIPT ADDITIONS", TITLE_BIG))
    story.append(p(
        "What to add to the approved proposal-defense manuscript "
        "to prepare it for the working-project (final/oral) defense "
        "and final binding",
        SUBTITLE,
    ))
    story.append(Spacer(1, 0.2 * inch))
    story.append(p("Reference Manuscript:", CENTERED))
    story.append(p(
        "<b>Inventory System and POS with Smart Weighing Scale "
        "for Fresh Produce</b>",
        CENTERED,
    ))
    story.append(p(
        "A Thesis Proposal endorsed in November 2025 "
        "(STI College Balayan, ICT Program — BS Computer Engineering)",
        CENTERED,
    ))
    story.append(Spacer(1, 0.3 * inch))
    story.append(p("Proponents:", CENTERED))
    story.append(p("Lynbir Ace C. Banaag", CENTERED))
    story.append(p("Edrian M. Patulot", CENTERED))
    story.append(p("Aaron S. Villaluna", CENTERED))
    story.append(Spacer(1, 0.5 * inch))
    story.append(p(
        "Companion document to the Manuscript Change Document "
        "(SmartPOS, May 2026)",
        CENTERED,
    ))
    story.append(Spacer(1, 0.3 * inch))
    story.append(p("Document Date: May 2026", CENTERED))
    story.append(PageBreak())

    # ----- Document control -----
    story.append(p("Document Control", H1))
    control_rows = [
        ["Field", "Value"],
        ["Document Title", "Final Defense Manuscript Additions"],
        ["Reference Manuscript",
         "Inventory System and POS with Smart Weighing Scale for "
         "Fresh Produce (Nov 2025, proposal-defense version)"],
        ["Project Name", "SmartPOS"],
        ["Document Date", "May 2026"],
        ["Document Type",
         "Manuscript Completion Checklist for Oral/Final Defense"],
        ["Companion Document",
         "Manuscript Change Document (May 2026), "
         "which lists deviations between the proposal manuscript and "
         "the as-built system"],
        ["Distribution",
         "Thesis Adviser, Thesis Coordinator, Lead Panelist, Panel Members"],
        ["Status",
         "For internal use to prepare the final-bound manuscript "
         "before working-project defense"],
    ]
    story.append(make_table(control_rows, [1.6 * inch, 4.4 * inch]))
    story.append(Spacer(1, 0.2 * inch))

    story.append(p("Purpose of this Document", H2))
    story.append(p(
        "The currently bound manuscript was prepared and approved for "
        "<b>proposal defense</b>. Its body therefore covers only the "
        "Introduction, Review of Related Literature, and Methodology — "
        "i.e., the plan for the project. For the working-project "
        "(final/oral) defense, the manuscript must be expanded to also "
        "report on the implemented system, the tests performed against "
        "it, the results obtained, and the conclusions drawn from those "
        "results, plus the standard front- and back-matter that a "
        "final-bound thesis carries."
    ))
    story.append(p(
        "This document enumerates every section, chapter, and supporting "
        "artifact that must be added or revised before the manuscript is "
        "printed and bound for final defense. It is organised in the "
        "order in which the items will appear in the final manuscript "
        "and includes brief writing guidance, suggested subheadings, "
        "and the data-gathering activities each section depends on."
    ))
    story.append(p(
        "<i>Companion document.</i> Substantive deviations between the "
        "approved proposal and the as-built system (e.g., the addition "
        "of an Arduino microcontroller layer, the upgrade to Raspberry "
        "Pi 5, the move to offline-first storage) are catalogued "
        "separately in the <b>Manuscript Change Document</b>. That "
        "document drives the edits to the Hardware/Software, Block "
        "Diagram, Schematic, Limitations, and Budgetary Estimate "
        "sections; the present document drives everything else.",
        NOTE,
    ))
    story.append(PageBreak())

    # ----- Big picture: proposal vs. final -----
    story.append(p("Proposal Manuscript → Final Manuscript", H1))
    story.append(p(
        "The table below summarises the structural difference between "
        "the bound proposal manuscript and the expected structure of a "
        "final-defense BS Computer Engineering manuscript at "
        "STI College Balayan. Items marked <b>NEW</b> do not appear in "
        "the November 2025 manuscript and must be authored. Items "
        "marked <b>REVISE</b> exist but require substantial edits."
    ))
    story.append(Spacer(1, 4))
    structure_rows = [
        ["Section", "Proposal Mss.", "Final Mss.", "Action"],
        ["Title Page", "Yes — “A Thesis Proposal”", "Yes — “A Thesis”",
         "REVISE wording (drop “Proposal”)"],
        ["Endorsement Form", "For Proposal Defense",
         "For Oral / Final Defense",
         "REPLACE with new form"],
        ["Approval Sheet",
         "“This thesis proposal … recommended for acceptance and "
         "approval.”",
         "“This thesis … has been examined and accepted in partial "
         "fulfilment of the requirements …”",
         "REPLACE with post-defense approval sheet"],
        ["Abstract", "Absent", "Required (single page, structured)", "NEW"],
        ["Acknowledgement", "Absent", "Required", "NEW"],
        ["Dedication", "Absent", "Optional but customary", "NEW (optional)"],
        ["Table of Contents", "Yes", "Yes (re-paginated)",
         "REVISE to include all new sections"],
        ["List of Figures", "Yes", "Yes (re-numbered)",
         "REVISE to include new Chapter 4 figures"],
        ["List of Tables", "Absent", "Required if any tables exist", "NEW"],
        ["List of Abbreviations / Acronyms",
         "Absent",
         "Required (POS, HX711, MJPEG, k-NN, CSI, …)",
         "NEW"],
        ["Chapter 1 — Introduction", "Yes", "Yes",
         "Light revision (verb tense: “will” → “was/has been”)"],
        ["Chapter 2 — Review of Related Literature",
         "Yes", "Yes",
         "Light revision; add any new sources actually used in "
         "implementation"],
        ["Chapter 3 — Methodology",
         "Yes (planned)",
         "Yes (planned + executed)",
         "REVISE: tense to past, add Test Plan, Statistical "
         "Treatment, Ethics, Instruments"],
        ["Chapter 4 — Results and Discussion", "Absent",
         "Required — the bulk of the new manuscript",
         "NEW (largest single addition)"],
        ["Chapter 5 — Summary, Conclusions, and Recommendations",
         "Absent", "Required", "NEW"],
        ["References", "Yes",
         "Yes (any new sources added)",
         "REVISE if Chapter 4 cites new work"],
        ["Appendices", "Letter to Beneficiaries only (p. 44)",
         "Multi-appendix block (manuals, raw data, source listings, "
         "CVs)",
         "EXPAND substantially"],
        ["Curriculum Vitae", "Absent", "Required (1–2 pages per "
         "proponent)", "NEW"],
    ]
    story.append(make_table(
        structure_rows,
        [1.7 * inch, 1.45 * inch, 1.85 * inch, 1.5 * inch],
    ))
    story.append(PageBreak())

    # ----- FRONT MATTER ADDITIONS -----
    story.append(p("Front-Matter Additions", H1))

    story.extend(addition_block(
        1,
        "Updated Title Page",
        why=(
            "The bound copy says <i>“A Thesis Proposal”</i>. For the "
            "final-bound version this must say <i>“A Thesis”</i>. "
            "Date and signatures are updated to the final-defense date."
        ),
        what_to_write=[
            "Replace the line <i>“A Thesis Proposal”</i> with "
            "<i>“A Thesis”</i>.",
            "Update the date at the bottom of the page from "
            "<i>November 2025</i> to the actual final-defense / binding "
            "month and year.",
            "Re-confirm the program designation: "
            "<i>“In Partial Fulfilment of the Requirements for the "
            "Degree Bachelor of Science in Computer Engineering.”</i>",
            "Keep the proponent names exactly as bound on the proposal "
            "copy (Banaag, Patulot, Villaluna).",
        ],
    ))

    story.extend(addition_block(
        2,
        "Endorsement Form for Oral / Final Defense",
        why=(
            "The current form is titled <i>“ENDORSEMENT FORM FOR "
            "PROPOSAL DEFENSE”</i> and cites recommendation for "
            "<i>Proposal Defense</i>. A new form is required for the "
            "Oral/Final Defense, signed by the adviser, coordinator, "
            "and program head."
        ),
        what_to_write=[
            "Re-title to <i>“ENDORSEMENT FORM FOR ORAL / FINAL "
            "DEFENSE”</i> (or use the school's official form name).",
            "Replace <i>“has been examined and is recommended for "
            "Proposal Defense.”</i> with <i>“has been examined and is "
            "recommended for Oral / Final Defense.”</i>",
            "Update <i>“APPROVED FOR PROPOSAL DEFENSE”</i> to "
            "<i>“APPROVED FOR ORAL / FINAL DEFENSE”</i>.",
            "Get fresh signatures from the Thesis Adviser, Thesis "
            "Coordinator, and Program Head.",
            "Update the date.",
        ],
    ))

    story.extend(addition_block(
        3,
        "Updated Approval Sheet (post-defense)",
        why=(
            "The current Approval Sheet is the <i>pre-defense</i> "
            "version (recommending the work for acceptance). The "
            "final-bound copy carries the <i>post-defense</i> Approval "
            "Sheet that records the panel’s acceptance of the actual "
            "thesis."
        ),
        what_to_write=[
            "Open with <i>“This thesis titled …, prepared and submitted "
            "by …, has been examined and is hereby accepted in partial "
            "fulfilment of the requirements for the degree of Bachelor "
            "of Science in Computer Engineering.”</i> "
            "(adjust to the school's standard wording).",
            "Provide a signature block for the Thesis Adviser.",
            "Provide signature blocks for each Panel Member and the "
            "Lead Panelist.",
            "Provide a “Noted by” block for the Thesis Coordinator and "
            "Program Head.",
            "Add the final-defense date and a place for the Final "
            "Grade if the school requires it.",
        ],
    ))

    story.extend(addition_block(
        4,
        "Abstract",
        why=(
            "Every final-bound thesis carries an Abstract. It is the "
            "single most-read page of the manuscript and the only page "
            "that external readers (industry, future researchers, the "
            "library catalog) typically see."
        ),
        what_to_write=(
            "One page, 200–300 words, single-paragraph or four "
            "short paragraphs. Cover, in order: "
            "(1) the problem and target users (fresh-produce vendors); "
            "(2) the objective and the system that was built — name "
            "the major components: smart weighing scale with HX711 read "
            "by an Arduino, Raspberry Pi 5 controller, three USB "
            "cameras, MobileNetV2 + k-NN recognition, offline-first "
            "SQLite with optional cloud sync; "
            "(3) the methodology (engineering design process; "
            "field-testing with vendors); "
            "(4) the key quantitative findings (e.g., recognition "
            "accuracy %, weighing accuracy in grams, average multi-"
            "item transaction time vs. manual baseline, ISO 25010 "
            "rating); "
            "(5) the conclusion in one sentence. "
            "End with 4–6 keywords (e.g., <i>POS, smart weighing, "
            "fresh produce, MobileNetV2, k-NN, offline-first</i>)."
        ),
        notes=(
            "Use past tense throughout (<i>“was developed”</i>, "
            "<i>“achieved”</i>, <i>“yielded”</i>). The Abstract is "
            "written last, after Chapters 4 and 5 are stable."
        ),
    ))

    story.extend(addition_block(
        5,
        "Acknowledgement",
        why=(
            "Standard front-matter for final-bound theses. Recognises "
            "the people and institutions whose support made the project "
            "possible."
        ),
        what_to_write=(
            "One page, third-person or first-person plural "
            "(<i>“we”</i>) is acceptable. Acknowledge in this typical "
            "order: God / a Higher Power; Thesis Adviser "
            "(Engr. Ranzez Xyryl M. Encarnacion); Lead Panelist "
            "(Engr. Oliver B. Noriega); Panel Members "
            "(Engr. Jay B. Ilagan, Ms. Terranya M. Tiamson); Thesis "
            "Coordinator and Program Head; participating fresh-produce "
            "vendors who agreed to interviews and field testing; "
            "family and friends. Keep the tone formal."
        ),
    ))

    story.extend(addition_block(
        6,
        "Dedication (optional but customary)",
        why=(
            "Optional in most Philippine HEIs but customary at STI "
            "College Balayan in the proponents' own copy. May be "
            "omitted from the school-archive copy."
        ),
        what_to_write=(
            "Half page or less. Each proponent may dedicate the work "
            "individually (e.g., <i>“To my parents …”</i>) or the team "
            "may dedicate jointly. Single italic line at the centre "
            "of the page is the conventional layout."
        ),
    ))

    story.extend(addition_block(
        7,
        "List of Tables",
        why=(
            "The proposal manuscript contains only a List of Figures "
            "(p. v) because the body has no tables. Chapter 4 (Results) "
            "introduces a number of result tables that must be indexed."
        ),
        what_to_write=(
            "After the List of Figures, add a “List of Tables” page "
            "indexing every numbered table in the body of the "
            "manuscript. Tables likely to appear: "
            "Final Bill of Materials; Recognition Accuracy per "
            "Produce Item; Weighing Accuracy at Reference Weights; "
            "Transaction Time Comparison (manual vs. SmartPOS); "
            "ISO/IEC 25010 Evaluation Results; Vendor Usability "
            "Survey Results; Test Cases Executed; Statistical "
            "Treatment Summary."
        ),
    ))

    story.extend(addition_block(
        8,
        "List of Abbreviations and Acronyms",
        why=(
            "The manuscript uses many domain-specific acronyms (HX711, "
            "POS, MJPEG, k-NN, CSI, DSI, CUPS, GPIO, USB, SQLite, "
            "MSME, RRL). Final-bound theses provide a single-page "
            "glossary so readers do not have to search for the "
            "first-use definition."
        ),
        what_to_write=(
            "A two-column table with the abbreviation in the left "
            "column and the expanded form in the right column, "
            "alphabetised. Include at minimum: "
            "<i>API, CNN, CSI, CUPS, DSI, GPIO, GUI, HX711, IoT, "
            "k-NN, MJPEG, MSME, OS, POS, RAM, RRL, SBC, SCK, DOUT, "
            "SQL, SQLite, USB, UI, V4L2.</i>"
        ),
    ))

    story.append(PageBreak())

    # ----- CHAPTER REVISIONS -----
    story.append(p("Revisions to Existing Chapters", H1))

    story.extend(addition_block(
        9,
        "Chapter 1 — Introduction (light revision)",
        why=(
            "The narrative was written in future tense as a proposal. "
            "Final manuscripts read in past tense because the work has "
            "been completed."
        ),
        what_to_write=[
            "Convert future-tense statements (<i>“The proposed "
            "research aims to develop …”</i>) to past-tense (<i>“This "
            "research developed …”</i>).",
            "Where the manuscript says <i>“the proponents aim to”</i>, "
            "rewrite as <i>“the proponents implemented”</i>.",
            "Keep the Background of the Problem and Overview of the "
            "Current State of Technology mostly intact — they remain "
            "valid context.",
            "Update the Scope and Limitations to reflect the as-built "
            "system (cross-reference the Manuscript Change Document).",
            "Re-state the General and Specific Objectives unchanged "
            "and add a one-sentence transition: <i>“Each of these "
            "objectives is revisited in Chapter 5.”</i>",
        ],
    ))

    story.extend(addition_block(
        10,
        "Chapter 2 — Review of Related Literature (light revision)",
        why=(
            "RRL stays largely intact. Only sources newly cited inside "
            "Chapter 4 / Chapter 5 need to be added here."
        ),
        what_to_write=[
            "If Chapter 4 cites the MobileNetV2 paper "
            "(Sandler et al., 2018), add it to the Foreign Literature "
            "section and to References.",
            "If you cite ISO/IEC 25010:2011 in the evaluation chapter, "
            "add it under Foreign Literature / Standards.",
            "If you cite the scikit-learn k-NN documentation, add it "
            "as a reference.",
            "If the field-test methodology was informed by any new "
            "Filipino MSME study not already in the RRL, add it under "
            "Local Literature.",
            "Update the Synthesis paragraph (p. 27) to acknowledge "
            "that the literature directly motivated three "
            "implementation choices: Arduino layer (Villanueva et al., "
            "2021), offline-first architecture (Tanaman et al., 2023; "
            "Moreno et al., 2023), and vision-based recognition "
            "(Bukhari et al., 2021).",
        ],
    ))

    story.extend(addition_block(
        11,
        "Chapter 3 — Methodology (revise + extend)",
        why=(
            "The proposal Methodology covers the engineering design "
            "process, hardware/software, calendar, and budget. Final "
            "manuscripts also describe how the system was tested, "
            "what statistical treatment was applied, what instruments "
            "were used, and what ethical safeguards were observed."
        ),
        what_to_write=[
            "Move the existing methodology content under the heading "
            "<b>3.1 Engineering Methodology</b> (already drafted, "
            "p. 28–30).",
            "Convert the Test and Evaluate Prototype paragraph into a "
            "standalone <b>3.2 Test Plan and Test Cases</b> "
            "subsection (see addition #18 for what to put in it).",
            "Add <b>3.3 Evaluation Instruments</b>: describe the "
            "ISO/IEC 25010 questionnaire and the Likert-scale "
            "usability survey administered to vendors. Cite the "
            "instruments used.",
            "Add <b>3.4 Respondents</b>: describe how many vendors "
            "participated, where (Balayan public market or other), "
            "and the inclusion criteria.",
            "Add <b>3.5 Statistical Treatment of Data</b>: describe "
            "frequency, percentage, weighted mean, and the "
            "interpretation scale for Likert responses.",
            "Add <b>3.6 Ethical Considerations</b>: voluntary "
            "participation, informed consent, anonymisation of vendor "
            "data, secure handling of recorded transactions.",
            "Update the Calendar of Activities and the Budgetary "
            "Estimate to show planned vs. actual.",
        ],
    ))

    story.append(PageBreak())

    # ----- CHAPTER 4 (the big one) -----
    story.append(p("Chapter 4 — Results and Discussion (NEW, largest addition)", H1))
    story.append(p(
        "Chapter 4 is the heart of the final-defense manuscript. It "
        "presents the implemented system and reports the results of "
        "the tests performed on it. Each subsection below should open "
        "with a one-paragraph introduction, present its data in a "
        "table or figure, and close with a short discussion that "
        "interprets the data and ties it back to the corresponding "
        "Specific Objective on page 4."
    ))
    story.append(Spacer(1, 4))

    story.extend(addition_block(
        12,
        "4.1 Prototype Overview",
        why=(
            "Panelists must see what was actually built before they "
            "see how it performs."
        ),
        what_to_write=[
            "One paragraph describing the assembled SmartPOS unit at "
            "a high level: scale platform, vendor display, customer "
            "display, three cameras, Arduino, Raspberry Pi 5, thermal "
            "printer.",
            "An updated <b>Block Diagram</b> figure (the proposal "
            "Figure 1, modified per the Manuscript Change Document — "
            "Arduino now sits between HX711 and Pi).",
            "An updated <b>Schematic Diagram</b> figure (proposal "
            "Figure 8, modified to show HX711 → Arduino → USB → Pi 5).",
            "Photographs of the actual unit: front view, back view, "
            "internal wiring, and at least one in-use shot at the "
            "scale platform.",
        ],
        suggested_subheads=[
            "4.1.1 Final Block Diagram",
            "4.1.2 Final Schematic Diagram",
            "4.1.3 Photographs of the Assembled Unit",
            "4.1.4 Final Bill of Materials",
        ],
    ))

    story.extend(addition_block(
        13,
        "4.2 Hardware Implementation",
        why=(
            "Demonstrates that the hardware described in Chapter 3 was "
            "actually built and characterises it."
        ),
        what_to_write=[
            "Walk through each module from the Block Diagram: Smart "
            "Weighing Module (load cell + HX711 + Arduino), Multi-"
            "Camera System, Vendor Touchscreen, Customer Display, "
            "Thermal Printer.",
            "For each, give the part used, its connection to the Pi, "
            "and one photo or close-up.",
            "Include the calibration procedure used for the load cell "
            "(reference weight, calibration factor obtained, "
            "Calibration_Sketch.ino) and report the calibration "
            "factor that was finally written into "
            "<i>data/scale_config.txt</i>.",
        ],
    ))

    story.extend(addition_block(
        14,
        "4.3 Software Implementation",
        why=(
            "Documents the software actually delivered. Screenshots "
            "are essential — panelists almost always ask “show us the "
            "screen.”"
        ),
        what_to_write=[
            "Annotated screenshots of every major screen: PIN Login, "
            "Seller POS (Auto Mode), Seller POS (Manual Mode), Price "
            "Inquiry, Product Training, Owner / Admin Dashboard "
            "(Inventory, Reports, Analytics), Customer-Facing Display "
            "(running total, payment QR).",
            "A short write-up of the recognition pipeline: image "
            "capture → MobileNetV2 feature vector → k-NN classifier → "
            "label (with confidence). Reference the relevant file "
            "paths (modules/ai_engine.py, drivers/camera_driver.py).",
            "A short write-up of the persistence layer: SQLite WAL "
            "(modules/db_manager.py), the cloud-sync worker "
            "(modules/cloud_sync.py), and the printer retry queue.",
            "A diagram of the file/process layout (main.py spawns "
            "scale, camera, AI, DB, sync workers).",
        ],
        suggested_subheads=[
            "4.3.1 User Interfaces (Screenshots)",
            "4.3.2 Recognition Engine (MobileNetV2 + k-NN)",
            "4.3.3 Persistence and Cloud Sync",
            "4.3.4 Printing and Receipt Workflow",
            "4.3.5 Logging and Operational Hardening",
        ],
    ))

    story.extend(addition_block(
        15,
        "4.4 Recognition Engine Evaluation",
        why=(
            "Directly answers Specific Objective #2 "
            "(<i>“To develop a local pattern recognition module that "
            "utilizes three integrated cameras to automatically "
            "identify fresh produce …”</i>)."
        ),
        what_to_write=[
            "A description of the dataset: number of produce classes, "
            "number of reference images per class, conditions (light, "
            "background) under which images were captured.",
            "A <b>Recognition Accuracy</b> table with one row per "
            "produce class: number of test trials, correct "
            "identifications, accuracy %, average confidence.",
            "A <b>Confusion Matrix</b> figure (rows = actual, columns "
            "= predicted) for the full test set.",
            "A short comparison of the <i>strict</i> vs. "
            "<i>balanced</i> AI profiles "
            "(see config.py:80–103) — accuracy and average decision "
            "latency for each.",
            "Discussion: cases where recognition failed (e.g., very "
            "similar leafy greens), what mitigations the system "
            "offers (Manual Mode + Manual Post-Sale Training).",
        ],
    ))

    story.extend(addition_block(
        16,
        "4.5 Weighing Accuracy and Stability Evaluation",
        why=(
            "Directly answers Specific Objective #1 "
            "(<i>“To design a smart weighing system that accurately "
            "measures product weight …”</i>)."
        ),
        what_to_write=[
            "A test using a set of certified reference weights "
            "(e.g., 100 g, 250 g, 500 g, 1 kg, 2 kg, 5 kg) over 10 "
            "trials each. Report mean error and standard deviation per "
            "reference weight in a table.",
            "A repeatability test: place and remove the same item 10 "
            "times; report variance.",
            "A short discussion of how the multi-stage filter "
            "(median + EMA + deadband + stability window) influenced "
            "the displayed reading vs. the raw HX711 value.",
            "Compare against a commercial digital weighing scale used "
            "as reference, if available.",
        ],
    ))

    story.extend(addition_block(
        17,
        "4.6 Transaction Speed and Workflow Evaluation",
        why=(
            "Speaks to the “reduce queue time and arithmetic errors” "
            "claim in the Background of the Problem (p. 1–2)."
        ),
        what_to_write=[
            "Time a multi-item sale (e.g., 3 items) on the SmartPOS "
            "vs. a vendor’s manual workflow (digital scale + "
            "calculator + handwritten log). Report mean transaction "
            "time and the percentage reduction.",
            "Time per recognition event (capture → label) under "
            "<i>strict</i> and <i>balanced</i> profiles.",
            "Time-to-print a receipt after checkout, including "
            "first-print and retry-after-failure scenarios.",
            "Discussion: where the time is saved (no manual price "
            "entry, no manual addition, no handwriting).",
        ],
    ))

    story.extend(addition_block(
        18,
        "4.7 Reliability, Offline-First Behaviour, and Recovery",
        why=(
            "Justifies the change from cloud-only to offline-first "
            "(see Manuscript Change Document, item #6) with empirical "
            "evidence."
        ),
        what_to_write=[
            "<b>Wi-Fi-down test:</b> disconnect the network mid-sale; "
            "show that the sale completes, that the receipt prints, "
            "that the transaction is queued, and that the queue "
            "drains automatically when connectivity returns.",
            "<b>Printer-disconnect test:</b> physically unplug the "
            "thermal printer at print time; show that the receipt is "
            "queued and re-printed when the printer is reconnected "
            "(verifies the printer retry queue).",
            "<b>Continuous-run test:</b> run the system for X hours "
            "and report any UI freezes, memory growth, or crashes.",
            "<b>Power-cycle test:</b> hard-power-cycle the Pi during "
            "an active transaction; show that the database is not "
            "corrupted (SQLite WAL recovers cleanly) and that the "
            "system boots back into a usable state.",
            "Reference the rotating log files under "
            "<i>data/logs/</i> as evidence.",
        ],
    ))

    story.extend(addition_block(
        19,
        "4.8 Usability Evaluation (ISO/IEC 25010 + Vendor Survey)",
        why=(
            "Final-defense manuscripts at STI typically present a "
            "user-acceptance evaluation, often framed against "
            "ISO/IEC 25010 software-quality characteristics."
        ),
        what_to_write=[
            "Describe the methodology: number of vendor respondents, "
            "duration of hands-on use, instrument used (Likert 1–5).",
            "Tabulate the weighted-mean rating per ISO/IEC 25010 "
            "characteristic: Functional Suitability, Performance "
            "Efficiency, Compatibility, Usability, Reliability, "
            "Security, Maintainability, Portability.",
            "Use a verbal interpretation scale for the weighted mean "
            "(e.g., 4.21–5.00 = Excellent, 3.41–4.20 = Very "
            "Satisfactory, etc.).",
            "Report the open-ended vendor feedback themes "
            "(faster, less error-prone, transparent to customers, "
            "easy to learn) and any complaints (light glare on the "
            "platform, screen too small, etc.).",
            "Discussion: how the results map to each Specific "
            "Objective.",
        ],
    ))

    story.extend(addition_block(
        20,
        "4.9 Discussion of Findings vs. Specific Objectives",
        why=(
            "Closes the loop between the seven Specific Objectives "
            "stated on p. 4 and the data presented in §4.4–§4.8."
        ),
        what_to_write=(
            "A subsection per Specific Objective. For each, restate "
            "the objective, point to the section that produced "
            "evidence for it, and state in one sentence whether the "
            "objective was met. This subsection is the bridge to "
            "Chapter 5."
        ),
    ))

    story.append(PageBreak())

    # ----- CHAPTER 5 -----
    story.append(p("Chapter 5 — Summary, Conclusions, and Recommendations "
                   "(NEW)", H1))

    story.extend(addition_block(
        21,
        "5.1 Summary of Findings",
        why=(
            "A condensed restatement of every quantitative result "
            "from Chapter 4, organised under each Specific Objective. "
            "This is a reference subsection — panelists often skim it "
            "first."
        ),
        what_to_write=(
            "One paragraph per Specific Objective. Lead each "
            "paragraph with the objective text, then state the "
            "headline finding (e.g., <i>“Recognition accuracy "
            "averaged 95.3% across N produce classes …”</i>)."
        ),
    ))

    story.extend(addition_block(
        22,
        "5.2 Conclusions",
        why=(
            "Synthesises the findings into evaluative statements. "
            "Conclusions are interpretations, not raw data."
        ),
        what_to_write=(
            "Three to six numbered conclusion statements. Each "
            "conclusion should be supported by data from Chapter 4 "
            "and tied to the General Objective. Avoid restating "
            "results verbatim."
        ),
    ))

    story.extend(addition_block(
        23,
        "5.3 Recommendations",
        why=(
            "Documents what the next iteration of the system should "
            "address. Useful for future researchers and for "
            "addressing limitations the panel may raise."
        ),
        what_to_write=[
            "<b>For future researchers:</b> integrate a real-time "
            "GCash / e-wallet payment gateway (currently a documented "
            "limitation, p. 21); extend recognition to multi-item "
            "scenes; train a custom CNN head once enough data has "
            "been collected; explore battery-backed UPS for the Pi.",
            "<b>For deployment:</b> ruggedise the enclosure for "
            "wet-market conditions; add a barcode scanner channel for "
            "pre-packaged items (out of scope today, p. 21); "
            "internationalise the UI to Filipino / Tagalog (the "
            "manuscript notes English-only as a current limitation, "
            "p. 21).",
            "<b>For the school / program:</b> any methodological "
            "lessons learnt that the next cohort should adopt.",
        ],
    ))

    story.append(PageBreak())

    # ----- APPENDICES -----
    story.append(p("Appendices to Add", H1))
    story.append(p(
        "The proposal manuscript closes with “Appendix A — Letter to "
        "the Beneficiaries” (p. 44) only. The final manuscript should "
        "carry a substantial appendix block. The appendices below are "
        "the standard set for a BS Computer Engineering thesis at "
        "STI College Balayan; confirm the exact letter labels with the "
        "Thesis Coordinator."
    ))
    story.append(Spacer(1, 4))
    appendix_rows = [
        ["Letter", "Title", "Contents"],
        ["A", "Letter to the Beneficiaries",
         "Already drafted. Confirm signatures."],
        ["B", "Letter of Consent / Privacy Notice",
         "Used when interviewing or recording vendors. Includes "
         "voluntary-participation and data-handling clauses."],
        ["C", "Evaluation Instrument — Vendor Usability Survey",
         "Blank Likert-scale questionnaire actually administered. "
         "Include both English and a Filipino / Tagalog translation if "
         "vendors used the latter."],
        ["D", "Evaluation Instrument — ISO/IEC 25010 Checklist",
         "The questionnaire used in §4.8."],
        ["E", "Raw Evaluation Data",
         "Tabulated raw responses (anonymised) supporting the "
         "summary statistics in §4.8."],
        ["F", "Test Plan and Test Cases",
         "Tabulated test cases executed in §4.4–§4.7 with "
         "expected vs. actual results."],
        ["G", "User / Operator Manual",
         "Step-by-step instructions for Owner and Seller roles: "
         "PIN login, training a new product, performing a sale "
         "(auto and manual), running price inquiry, generating "
         "reports."],
        ["H", "Installation Manual",
         "Wiring diagram, OS image, Python environment setup, "
         "Arduino flashing instructions, Calibration procedure, "
         "and the .env.supabase configuration template."],
        ["I", "Final Schematic and Wiring Diagram",
         "High-resolution version of the post-change schematic "
         "(HX711 → Arduino → USB → Pi 5)."],
        ["J", "Calibration Log",
         "Reference weight used, calibration factor written to "
         "data/scale_config.txt, repeatability data."],
        ["K", "Source Code Listing or Repository Reference",
         "Either selected key files (config.py, main.py, "
         "drivers/scale_driver.py, drivers/camera_driver.py, "
         "modules/ai_engine.py, modules/db_manager.py, "
         "modules/cloud_sync.py, SmartScale_Arduino.ino) or a "
         "public Git repository URL with a commit hash."],
        ["L", "Photographs of the Build and Field Test",
         "Internal wiring, vendor using the system, market "
         "deployment, calibration setup."],
        ["M", "Updated Calendar of Activities (planned vs. actual)",
         "Gantt-style table or chart showing planned vs. actual "
         "dates for each phase."],
        ["N", "Updated Bill of Materials (final)",
         "The post-change BoM (incorporates the changes catalogued "
         "in the Manuscript Change Document)."],
        ["O", "Curriculum Vitae",
         "1–2 pages per proponent: personal information (no full "
         "address required), education, relevant skills, projects, "
         "contact email."],
    ]
    story.append(make_table(
        appendix_rows,
        [0.55 * inch, 1.95 * inch, 4.0 * inch],
    ))
    story.append(PageBreak())

    # ----- ARTIFACTS TO GATHER -----
    story.append(p("Documentary Artifacts to Gather (Action List)", H1))
    story.append(p(
        "Many of the additions above are <b>writing</b>. The items "
        "below are <b>data and media</b> that must be captured before "
        "the writing can begin. Treat this section as a punch-list."
    ))

    artifact_groups = [
        ("Photographs", [
            "Front view of the assembled unit on the stand.",
            "Back view showing the printer and cabling.",
            "Top-down view of the platform.",
            "Internal shot of the Arduino + HX711 + Pi 5.",
            "Vendor mid-transaction photo (with permission and "
            "letter of consent).",
            "Calibration setup with the reference weight on the "
            "platter.",
        ]),
        ("Screenshots", [
            "PIN login screen.",
            "Owner / Admin dashboard — Inventory tab.",
            "Owner / Admin dashboard — Reports / Analytics tabs.",
            "Seller POS — Auto Mode (with an item recognised, "
            "showing confidence).",
            "Seller POS — Manual Mode.",
            "Price Inquiry screen with multiple items detected.",
            "Product Training screen mid-capture.",
            "Customer-Facing Display showing running total and QR.",
            "A printed sample receipt (photograph or scan).",
            "Manual Post-Sale Training prompt.",
        ]),
        ("Quantitative test data", [
            "Recognition accuracy log (per class, per trial).",
            "Confusion-matrix CSV.",
            "Weighing accuracy log at each reference weight.",
            "Repeatability data (10 place-and-remove cycles).",
            "Transaction-time stopwatch data, manual vs. SmartPOS.",
            "ISO 25010 Likert responses (anonymised CSV).",
            "Vendor usability survey responses (anonymised CSV).",
            "Continuous-run log excerpt from data/logs/.",
        ]),
        ("Diagrams to redraw", [
            "Updated Block Diagram (Figure 1) per the Manuscript "
            "Change Document.",
            "Updated Schematic (Figure 8) per the Manuscript Change "
            "Document.",
            "Process / data-flow diagram of the recognition pipeline.",
            "Process / data-flow diagram of the offline-first cloud "
            "sync worker.",
        ]),
        ("Administrative items", [
            "Letters of consent signed by participating vendors.",
            "Updated Endorsement Form for Oral / Final Defense "
            "(advance signatures).",
            "Updated Approval Sheet template ready for panel "
            "signatures on defense day.",
            "Each proponent's CV (1–2 pages).",
        ]),
    ]
    for group_name, items in artifact_groups:
        story.append(Paragraph(group_name, H3))
        for item in items:
            story.append(bullet(item))
        story.append(Spacer(1, 4))

    story.append(PageBreak())

    # ----- PRINTING / BINDING CHECKLIST -----
    story.append(p("Pre-Printing Checklist for Final-Bound Copy", H1))
    story.append(p(
        "Run through the items below before sending the manuscript to "
        "the binder. Each item must be checked-off by the team and "
        "(where indicated) confirmed with the Thesis Coordinator."
    ))

    checklist_items = [
        "All future-tense references to the system rewritten in past "
        "tense.",
        "Title page now reads <i>“A Thesis”</i>, not <i>“A Thesis "
        "Proposal”</i>.",
        "Endorsement Form for Oral / Final Defense in place, signed.",
        "Updated Approval Sheet placed (post-defense version), with "
        "fresh panelist signatures collected on defense day.",
        "Abstract finalised (200–300 words + keywords).",
        "Acknowledgement and Dedication finalised.",
        "Table of Contents re-paginated against the actual page "
        "numbers in the final draft.",
        "List of Figures re-numbered against the new Chapter 4 figures.",
        "List of Tables added.",
        "List of Abbreviations / Acronyms added.",
        "Chapter 4 includes every test from §4.4–§4.8 with at least "
        "one figure or table per subsection.",
        "Chapter 5 covers all seven Specific Objectives explicitly.",
        "References list is alphabetised, follows APA 7th, and matches "
        "every in-text citation.",
        "Appendices are labeled consistently with the cross-references "
        "from Chapter 4 and Chapter 5.",
        "All figures have captions with figure number + descriptive "
        "title (matches the List of Figures).",
        "All tables have captions and are listed in the List of Tables.",
        "Page numbers: lowercase Roman in front matter, Arabic from "
        "Chapter 1 onward, restarting at page 1.",
        "Hardware/Software, Block Diagram, Schematic, Limitations, "
        "and Budgetary Estimate sections updated per the Manuscript "
        "Change Document.",
        "CVs of the three proponents included.",
        "Print preview reviewed at full size (Letter, 1-inch margins) "
        "before binding.",
        "Spine and cover wording confirmed with the binder "
        "(title, authors, year).",
        "Coordinator/Adviser sign-off on the final PDF before binding.",
    ]
    for i, item in enumerate(checklist_items, 1):
        story.append(numbered(item, i))

    story.append(Spacer(1, 0.2 * inch))
    story.append(p(
        "<i>If any item on the list above turns out to be missing — or "
        "if the school has additional requirements that this document "
        "did not anticipate — please raise it so it can be added "
        "before the manuscript is sent to print.</i>",
        NOTE,
    ))

    return story


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc = build_doc(OUTPUT_PATH)
    doc.build(build_story())
    print(f"Wrote: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
