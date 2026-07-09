"""References, Appendices, and CVs."""

from reportlab.lib.units import inch
from reportlab.platypus import Spacer

from .helpers import (
    bullet,
    chapter,
    figure_caption,
    figure_placeholder,
    gap,
    make_table,
    p,
    page_break,
    section,
    subsec,
)
from .styles import BODY, BODY_CENTER, NOTE


# A reusable hanging-indent style for references.
def _ref(text):
    return p(text, BODY)


# ===========================================================================
# REFERENCES (verbatim from the proposal manuscript)
# ===========================================================================

def references():
    s = []
    s.append(chapter("REFERENCES"))
    refs = [
        "Adam Equipment. (2020, June 17). Integrating weighing "
        "equipment to processes. "
        "https://adamequipment.com/content/post/integrating-weighing-"
        "equipment-to-processes/",
        "Ang, C. J. Z. (2022, July 6–8). Barriers and drivers in "
        "adopting e-commerce: The Philippines case [Paper "
        "presentation]. DLSU Research Congress 2022, De La Salle "
        "University, Manila, Philippines. "
        "https://www.dlsu.edu.ph/wp-content/uploads/pdf/conferences/"
        "research-congress-proceedings/2022/EBM-05.pdf",
        "Bukhari, S. T., Amin, A. W., Naveed, M. A., &amp; Abbas, M. R. "
        "(2021). ARC: A vision based automatic retail checkout "
        "system. arXiv. https://arxiv.org/abs/2104.02832",
        "Carmen, J. C. I., Garcia-Cruz, E., Rongon, E. P., Santos, O. "
        "T., &amp; Velarde, R. G. (2022). The public wet market system "
        "of Iloilo City, Philippines. Journal of Public "
        "Administration and Development, 9(2), 112-135. "
        "https://www.ukdr.uplb.edu.ph/cgi/viewcontent.cgi?article=1044"
        "&amp;context=jpad",
        "Carmen, J. C. I., Predo, C. D., &amp; Exconde, E. (2020). The "
        "public wet market system of Iloilo City, Philippines. "
        "Journal of Rural Development and Administration, 51(1), 37–"
        "53. https://www.ukdr.uplb.edu.ph/cgi/viewcontent.cgi?article="
        "1044&amp;context=jpad",
        "Gumasing, M. J. J., &amp; Ardvin, R. (2025). Empirical insights "
        "into ICT use and knowledge management in accounting: A "
        "PRISMA-guided literature review (2020–2025). Applied Journal "
        "of Economics and Research in Networks, 7(4), 99-117. "
        "https://ajernet.net/ojs/index.php/ajernet/article/view/1255",
        "Ilagan, J. J., Benito, S. G., &amp; Dagohoy, R. B. (2024). An "
        "IoT-powered POS System with e-commerce integration for "
        "Iloilo City restaurants. International Journal of Research "
        "in Engineering and Science, 12(12), 150-154. "
        "https://www.ijres.org/papers/Volume-12/Issue-12/"
        "1212150154.pdf",
        "Isharyani, M. E. (2024). Retail technology adaptation in "
        "traditional retailers: A Technology to Performance Chain "
        "perspective. Journal of Open Innovation: Technology, "
        "Market, and Complexity, 10(1), 100204.",
        "Kirumirah, M. H., &amp; Munishi, E. (2024). The effect of "
        "weights and measurements usage in traditional markets. "
        "Philippine EJournals. "
        "https://ejournals.ph/article.php?id=22468",
        "Kumar, A., Banerjee, S., &amp; Desai, R. (2025). From counters "
        "to self-checkouts: A systematic review of factors affecting "
        "operational efficiency in retail automation. IJLTEMAS, "
        "14(9), 221-233. "
        "https://www.ijltemas.in/submission/index.php/online/article/"
        "view/2977",
        "Moreno, J. G., Juanitas, J. A. M., Montales, F. M. L., &amp; "
        "Bauzon, E. S. (2023). Challenges and perception on the "
        "adoption of point-of-sale systems among micro and small "
        "enterprises in Tacurong City, Sultan Kudarat. Journal of "
        "Business and Management Review, 11(3), 45–60. "
        "https://journals.indexcopernicus.com/api/file/"
        "viewByFileId/2351523",
        "Munna, M. S., &amp; Mallick, T. C. (2024). Transforming weight "
        "measurement: A cutting-edge IoT-enabled smart weight machine "
        "for centralized price control of products. International "
        "Journal of Scientific Reports, 10(8), 269–274. "
        "https://doi.org/10.18203/issn.2454-2156.IntJSciRep20241991",
        "Tanaman, M. T., Gasmen, R. C., &amp; Catudio, J. P. (2023). "
        "Web-based inventory management system. International "
        "Journal of Science and Advanced Information Technology, "
        "12(5), 44-48. https://www.warse.org/IJSAIT/static/pdf/file/"
        "ijsait021252023.pdf",
        "Villanueva, M. S., Romero, R., Angeles, D., &amp; Lastimosa, "
        "J. D. (2021). A microcontroller-based automated weight "
        "monitoring system. De La Salle University Animo Repository. "
        "https://animorepository.dlsu.edu.ph/etd_bachelors/11202/",
        "Wei, T. (2022). Research on fresh produce sales optimization "
        "based on new retail context. Proceedings of the 2022 "
        "International Conference on Social Development and Media "
        "Communication (SDMC 2022), 125972583. "
        "https://www.atlantis-press.com/article/125972583.pdf",
        "Wynn, J. (2021). The financial impact of manual inventory "
        "record errors [Doctoral dissertation]. Liberty University "
        "Digital Commons. "
        "https://digitalcommons.liberty.edu/cgi/viewcontent.cgi?"
        "article=4267&amp;context=doctoral",
        "Zhou, X., Wang, J., Wang, J., et al. (2021, May 17). ARC: A "
        "vision-based automatic retail checkout system. arXiv. "
        "https://arxiv.org/pdf/2104.02832.pdf",
    ]
    for r in refs:
        s.append(_ref(r))
    s.append(p(
        "<i>Note. If Chapter 4 ends up citing additional sources "
        "(e.g., Sandler et al., 2018 for MobileNetV2; ISO/IEC "
        "25010:2011), they must be added here in alphabetical order "
        "before binding.</i>",
        NOTE,
    ))
    s.append(page_break())
    return s


# ===========================================================================
# APPENDICES
# ===========================================================================

def appendices():
    s = []
    s.append(chapter("APPENDICES"))
    s.append(p(
        "The appendices are listed in alphabetical order and "
        "physically interleaved with their content in the bound "
        "manuscript. Letter labels follow the standard set agreed "
        "with the Thesis Coordinator; confirm the final labelling "
        "before binding."
    ))
    s.append(page_break())

    # --- A. Letter to the Beneficiaries ---
    s.append(section("A. Letter to the Beneficiaries"))
    s.append(p(
        "The four signed Letters to the Beneficiaries from the "
        "proposal manuscript are reproduced and physically "
        "interleaved here in the final-bound copy. Originals were "
        "addressed to:"
    ))
    s.append(bullet("Mrs. Lorna Abellera — Lorna's Vegetable Store, "
                    "Barangay 4, Balayan, Batangas"))
    s.append(bullet("Mrs. Racquel Amo — Tess Pasno General "
                    "Merchandise Store, Barangay 1, Balayan, Batangas"))
    s.append(bullet("Mrs. Grace Dador — Grace's Store, Barangay 4, "
                    "Balayan, Batangas"))
    s.append(bullet("Mrs. Lorelyn Jolongbayan — Lyn's Store, "
                    "Barangay 4, Balayan, Batangas"))
    s.append(p(
        "All four letters are dated October 29, 2025 and are signed "
        "by Edrian M. Patulot (Group Coordinator), with noted "
        "signatures from Engr. Ranzez Xyryl M. Encarnacion "
        "(Capstone Adviser), Ms. Terranya M. Tiamson (Thesis "
        "Coordinator), Engr. Jay B. Ilagan (BSCpE Program Head), "
        "Engr. Oliver B. Noriega (Academic Head), Mr. Jose Arnel V. "
        "Dimaano (Chief Operating Officer), and Mrs. Ellen Christy "
        "A. Dimaano (School President), and approved by the "
        "respective beneficiary."
    ))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the four signed letters from the "
        "proposal-stage manuscript here, scanned at full page size. "
        "If any letter requires re-signing for the final defense "
        "stage, replace it; otherwise the proposal-stage signatures "
        "remain valid.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- B. Transcript of Interview ---
    s.append(section("B. Transcript of Interview"))
    s.append(p(
        "The five transcribed interviews from the proposal "
        "manuscript are reproduced verbatim in this appendix. "
        "Interviewees: Mrs. Lorna Abellera, Mrs. Racquel Amo, Mr. "
        "Noel Bilog, Mrs. Grace Dador, and Mrs. Lorelyn "
        "Jolongbayan. Each interview consisted of eleven Tagalog "
        "questions covering daily customer volume, peak hours, the "
        "current weighing-and-billing process, slowest step in the "
        "process, price recall, multi-item totaling, receipt "
        "issuance, sales recording, fast/slow-moving products, "
        "desired report output, and the proposed system's required "
        "produce list."
    ))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the verbatim Tagalog Q-and-A "
        "transcripts and the beneficiary's signature page from the "
        "proposal-stage manuscript here. The five transcripts "
        "appear on pages 50–59 of the bound proposal copy.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- C. Letter of Consent / Privacy Notice ---
    s.append(section("C. Letter of Consent / Privacy Notice"))
    s.append(p(
        "The Letter of Consent / Privacy Notice was administered to "
        "every vendor respondent prior to interview or hands-on "
        "field testing. It explains: the purpose of the study, the "
        "voluntary nature of participation, the right to withdraw at "
        "any time, the data-handling and confidentiality "
        "commitments listed in §3.7, and the contact details of the "
        "proponents and the Thesis Adviser."
    ))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the blank consent template (one "
        "page) and the signed consent forms collected during the "
        "field-test phase, each on its own page.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- D. Vendor Usability Survey Instrument ---
    s.append(section("D. Vendor Usability Survey Instrument"))
    s.append(p(
        "Blank vendor-usability questionnaire used in §4.8. Likert "
        "scale 1 (Strongly Disagree) to 5 (Strongly Agree). Items:"
    ))
    s.append(bullet("It was easy to learn how to use SmartPOS."))
    s.append(bullet("It was easy to use SmartPOS during a real sale."))
    s.append(bullet("SmartPOS feels faster than my current manual "
                    "workflow."))
    s.append(bullet("I trust the weight value SmartPOS displays."))
    s.append(bullet("I trust the recognition (auto-identification) "
                    "of items."))
    s.append(bullet("I trust the displayed running total at "
                    "checkout."))
    s.append(bullet("I would adopt SmartPOS for daily use if it were "
                    "available to me."))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the blank instrument (with "
        "Tagalog translation if administered in Tagalog) on its own "
        "page.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- E. ISO/IEC 25010 Evaluation Instrument ---
    s.append(section("E. ISO/IEC 25010 Evaluation Instrument"))
    s.append(p(
        "Software-quality checklist administered alongside the "
        "Vendor Usability Survey. Each ISO/IEC 25010 quality "
        "characteristic carries [PLACEHOLDER: number] sub-items "
        "rated on a Likert 1–5 scale:"
    ))
    s.append(bullet("Functional Suitability"))
    s.append(bullet("Performance Efficiency"))
    s.append(bullet("Compatibility"))
    s.append(bullet("Usability"))
    s.append(bullet("Reliability"))
    s.append(bullet("Security"))
    s.append(bullet("Maintainability"))
    s.append(bullet("Portability"))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the blank ISO/IEC 25010 checklist "
        "actually administered to respondents.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- F. Raw Evaluation Data ---
    s.append(section("F. Raw Evaluation Data"))
    s.append(p(
        "Anonymised raw responses for the Vendor Usability Survey "
        "and the ISO/IEC 25010 checklist used to compute the "
        "weighted means in Tables 7 and 9. Respondents are "
        "identified by R1, R2, …; no personally identifying "
        "information is recorded."
    ))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the raw-response tables — one row "
        "per respondent, one column per item, integer 1–5 "
        "values.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- G. Test Plan and Test Cases ---
    s.append(section("G. Test Plan and Test Cases"))
    s.append(p(
        "The complete Test Plan referenced in §3.3, with one row "
        "per executed test case. The proponents recorded the test "
        "ID, category (recognition / weighing / speed / reliability "
        "/ usability), pre-conditions, steps, expected result, "
        "actual result, pass/fail status, and any attached "
        "screenshot or photograph."
    ))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the populated test-case table — at "
        "minimum, one row per test referenced in Tables 2–9 and the "
        "four scenarios in §4.7.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- H. User / Operator Manual ---
    s.append(section("H. User / Operator Manual"))
    s.append(p(
        "Step-by-step operator's manual for the SmartPOS system, "
        "covering both the Owner and Seller roles. Recommended "
        "structure:"
    ))
    s.append(bullet("Powering on and shutting down."))
    s.append(bullet("Logging in (PIN entry, choosing role)."))
    s.append(bullet("Performing a sale in Auto Mode."))
    s.append(bullet("Performing a sale in Manual Mode."))
    s.append(bullet("Running a Price Inquiry."))
    s.append(bullet("Training a new product (Owner role)."))
    s.append(bullet("Manual Post-Sale Training during a live sale."))
    s.append(bullet("Generating daily, weekly, and custom-range "
                    "reports."))
    s.append(bullet("Handling a printer paper-out condition."))
    s.append(bullet("Recovering from a power interruption."))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the User Manual text and "
        "screenshots here, following the structure above.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- I. Installation Manual ---
    s.append(section("I. Installation Manual"))
    s.append(p(
        "Installation and bring-up procedure for a fresh deployment "
        "unit. Recommended structure:"
    ))
    s.append(bullet("Bill of Materials check (cross-reference "
                    "Table 1)."))
    s.append(bullet("Wiring diagram (cross-reference the revised "
                    "Figure 8 schematic)."))
    s.append(bullet("Operating-system imaging (Raspberry Pi OS) and "
                    "first-boot configuration."))
    s.append(bullet("Python environment setup "
                    "(<i>requirements.txt</i>)."))
    s.append(bullet("Arduino sketch upload "
                    "(<i>SmartScale_Arduino.ino</i> and "
                    "<i>Calibration_Sketch.ino</i> via Arduino IDE)."))
    s.append(bullet("Calibration procedure with a known reference "
                    "weight."))
    s.append(bullet("CUPS configuration for the 58 mm thermal "
                    "printer."))
    s.append(bullet("Camera enumeration check (<i>/dev/v4l/by-id</i>)."))
    s.append(bullet("Optional cloud-sync configuration via the "
                    "<i>.env.supabase</i> template."))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the full installation procedure "
        "with the actual command-line commands and screenshots.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- J. Final Schematic and Wiring Diagram ---
    s.append(section("J. Final Schematic and Wiring Diagram"))
    s.append(p(
        "High-resolution version of the post-change schematic "
        "diagram corresponding to Figure 8 in Chapter 1. Shows "
        "load cell → HX711 → Arduino (D2/D3) → USB-B → Raspberry "
        "Pi 5 USB-A; plus the connections to the 10\" touchscreen "
        "(DSI), 7\" customer display (HDMI), 58 mm thermal "
        "printer (USB), and three USB webcams."
    ))
    s.append(figure_placeholder("J", "Insert full-page high-resolution "
                                "schematic here.", height=6.0 * inch))
    s.append(page_break())

    # --- K. Calibration Log ---
    s.append(section("K. Calibration Log"))
    s.append(p(
        "Documents the calibration session for the load-cell "
        "subsystem. Captures: reference weight used, raw HX711 "
        "value, calibration factor produced by "
        "<i>Calibration_Sketch.ino</i>, the value written into "
        "<i>data/scale_config.txt</i>, and a 10-trial repeatability "
        "check at the same weight."
    ))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the populated calibration log "
        "table with date, technician, raw value, calibration "
        "factor, and signatures.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- L. Source Code Listing or Repository Reference ---
    s.append(section("L. Source Code Listing or Repository Reference"))
    s.append(p(
        "The SmartPOS implementation is approximately "
        "[PLACEHOLDER: number] thousand lines of Python plus a "
        "small Arduino sketch. The repository may be referenced in "
        "either of two equivalent forms:"
    ))
    s.append(bullet("<b>Repository URL with commit hash.</b> "
                    "[PLACEHOLDER: public Git URL] @ "
                    "[PLACEHOLDER: commit hash]."))
    s.append(bullet("<b>Selected key listings.</b> Reproduce the "
                    "full text of: <i>config.py</i>, <i>main.py</i>, "
                    "<i>drivers/scale_driver.py</i>, "
                    "<i>drivers/camera_driver.py</i>, "
                    "<i>drivers/printer_driver.py</i>, "
                    "<i>modules/ai_engine.py</i>, "
                    "<i>modules/db_manager.py</i>, "
                    "<i>modules/cloud_sync.py</i>, and "
                    "<i>SmartScale_Arduino/SmartScale_Arduino.ino</i>."))
    s.append(p(
        "<i>[PLACEHOLDER: Choose one of the two forms above and "
        "include the corresponding content.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- M. Photographs of the Build and Field Test ---
    s.append(section("M. Photographs of the Build and Field Test"))
    s.append(p(
        "Photographic record of the prototype construction and the "
        "field-test phase. Recommended set:"
    ))
    s.append(bullet("Internal wiring close-up (Arduino + HX711 + "
                    "Pi 5)."))
    s.append(bullet("Calibration setup with reference weight on the "
                    "platter."))
    s.append(bullet("Vendor performing a sale at the stall (with "
                    "permission)."))
    s.append(bullet("Customer-facing display showing a running "
                    "total mid-sale."))
    s.append(bullet("Printed receipt next to the SmartPOS unit."))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the photographs above, captioned, "
        "two to four per page.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- N. Updated Calendar of Activities ---
    s.append(section("N. Updated Calendar of Activities (planned vs. "
                     "actual)"))
    s.append(p(
        "Gantt-style table showing the planned schedule from the "
        "proposal manuscript alongside the actual completion dates "
        "for each phase, including the additional Arduino bring-up "
        "and offline-first migration phases that were not in the "
        "original calendar."
    ))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the populated planned-vs-actual "
        "Gantt table.]</i>",
        NOTE,
    ))
    s.append(page_break())

    # --- O. Updated Bill of Materials ---
    s.append(section("O. Updated Bill of Materials (final)"))
    s.append(p(
        "Final post-construction Bill of Materials, identical in "
        "structure to Table 1 (Chapter 3) but with all "
        "[PLACEHOLDER] cells filled in from the proponents' actual "
        "purchase receipts. May also be tagged with a revision "
        "label such as \"BoM Rev B\" for future reference."
    ))
    s.append(p(
        "<i>[PLACEHOLDER: Insert the final populated BoM.]</i>",
        NOTE,
    ))
    s.append(page_break())

    return s


# ===========================================================================
# CURRICULUM VITAE (verbatim from the proposal manuscript)
# ===========================================================================

def curriculum_vitae():
    s = []
    s.append(chapter("CURRICULUM VITAE OF THE PROPONENTS"))

    # --- Lynbir Ace C. Banaag ---
    s.append(p("<b>Curriculum Vitae of</b>", BODY_CENTER))
    s.append(p("<b>LYNBIR ACE C. BANAAG</b>", BODY_CENTER))
    s.append(p("Talisay, Calatagan, Batangas", BODY_CENTER))
    s.append(p("Masteresu0805@gmail.com", BODY_CENTER))
    s.append(p("09916876710", BODY_CENTER))
    s.append(gap(0.2))
    s.append(p("<b>EDUCATIONAL BACKGROUND</b>"))
    rows = [
        ["Level", "Inclusive Dates", "Name of School / Institution"],
        ["Tertiary", "2018 – Present", "STI College Balayan"],
        ["Vocational / Technical", "2016 – 2018", "STI College Balayan"],
        ["High School", "2011 – 2016", "Matabungkay National Highschool"],
        ["Elementary", "2005 – 2011", "Kaytitinga Elementary School"],
    ]
    s.append(make_table(rows, [1.6 * inch, 1.6 * inch, 3.3 * inch]))
    s.append(gap(0.1))
    s.append(p("<b>AFFILIATIONS</b>"))
    rows = [
        ["Inclusive Dates", "Name of Organization", "Position"],
        ["2018 – 2024", "Association of Computer Engineering Students",
         "Member"],
        ["Present", "Association of Computer Engineering Students",
         "Peace Officer"],
    ]
    s.append(make_table(rows, [1.6 * inch, 3.3 * inch, 1.6 * inch]))
    s.append(gap(0.1))
    s.append(p("<b>SKILLS</b>"))
    s.append(bullet("Computer-aided design"))
    s.append(bullet("Networking"))
    s.append(gap(0.1))
    s.append(p("<b>TRAININGS, SEMINARS OR WORKSHOPS ATTENDED</b>"))
    rows = [
        ["Inclusive Dates", "Title of Training, Seminar, or Workshop"],
        ["September 2025",
         "Addressing Modern Day Challenges: Innovative Solutions Through "
         "Computer Engineering"],
    ]
    s.append(make_table(rows, [1.6 * inch, 4.9 * inch]))
    s.append(page_break())

    # --- Edrian M. Patulot ---
    s.append(p("<b>Curriculum Vitae of</b>", BODY_CENTER))
    s.append(p("<b>EDRIAN M. PATULOT</b>", BODY_CENTER))
    s.append(p("Purok 5, Dacanlao, Calaca City, Batangas", BODY_CENTER))
    s.append(p("edrianmonfortepatulot@gmail.com", BODY_CENTER))
    s.append(p("09660855785", BODY_CENTER))
    s.append(gap(0.2))
    s.append(p("<b>EDUCATIONAL BACKGROUND</b>"))
    rows = [
        ["Level", "Inclusive Dates", "Name of School / Institution"],
        ["Tertiary", "2023 – Present", "STI College Balayan"],
        ["Vocational / Technical", "2021 – 2023", "STI College Balayan"],
        ["High School", "2017 – 2021", "Dacanlao, Gregorio, Agoncillo, NHS"],
        ["Elementary", "2010 – 2017", "Dacanlao, Gregorio, Agoncillo, ES"],
    ]
    s.append(make_table(rows, [1.6 * inch, 1.6 * inch, 3.3 * inch]))
    s.append(gap(0.1))
    s.append(p("<b>AFFILIATIONS</b>"))
    rows = [
        ["Inclusive Dates", "Name of Organization", "Position"],
        ["2023 – Present",
         "Association of Computer Engineering Students", "Member"],
    ]
    s.append(make_table(rows, [1.6 * inch, 3.3 * inch, 1.6 * inch]))
    s.append(gap(0.1))
    s.append(p("<b>SKILLS</b>"))
    s.append(bullet("Critical Thinking"))
    s.append(gap(0.1))
    s.append(p("<b>TRAININGS, SEMINARS OR WORKSHOPS ATTENDED</b>"))
    rows = [
        ["Inclusive Dates", "Title of Training, Seminar, or Workshop"],
        ["September 2025",
         "Addressing Modern Day Challenges: Innovative Solutions Through "
         "Computer Engineering"],
        ["March 2024", "National Youth Convention"],
    ]
    s.append(make_table(rows, [1.6 * inch, 4.9 * inch]))
    s.append(page_break())

    # --- Aaron S. Villaluna ---
    s.append(p("<b>Curriculum Vitae of</b>", BODY_CENTER))
    s.append(p("<b>AARON S. VILLALUNA</b>", BODY_CENTER))
    s.append(p("Brgy. 5, R. Vasquez St., Nasugbu, Batangas", BODY_CENTER))
    s.append(p("Villaluna.257377@balayan.sti.edu.ph", BODY_CENTER))
    s.append(p("09567530014", BODY_CENTER))
    s.append(gap(0.2))
    s.append(p("<b>EDUCATIONAL BACKGROUND</b>"))
    rows = [
        ["Level", "Inclusive Dates", "Name of School / Institution"],
        ["Tertiary", "2023 – Present", "STI College Balayan"],
        ["Vocational / Technical", "2021 – 2023", "STI College Balayan"],
        ["High School", "2017 – 2021", "Nasugbu Christian Faith Academy"],
        ["Elementary", "2010 – 2017", "Nasugbu Christian Faith Academy"],
    ]
    s.append(make_table(rows, [1.6 * inch, 1.6 * inch, 3.3 * inch]))
    s.append(gap(0.1))
    s.append(p("<b>AFFILIATIONS</b>"))
    rows = [
        ["Inclusive Dates", "Name of Organization", "Position"],
        ["2023 – Present",
         "Association of Computer Engineering Students", "Member"],
    ]
    s.append(make_table(rows, [1.6 * inch, 3.3 * inch, 1.6 * inch]))
    s.append(gap(0.1))
    s.append(p("<b>SKILLS</b>"))
    s.append(bullet("Communication"))
    s.append(gap(0.1))
    s.append(p("<b>TRAININGS, SEMINARS OR WORKSHOPS ATTENDED</b>"))
    rows = [
        ["Inclusive Dates", "Title of Training, Seminar, or Workshop"],
        ["September 2025",
         "Addressing Modern Day Challenges: Innovative Solutions Through "
         "Computer Engineering"],
    ]
    s.append(make_table(rows, [1.6 * inch, 4.9 * inch]))
    s.append(page_break())

    return s


# ===========================================================================
# ADVISER'S ACCEPTANCE FORM (verbatim form)
# ===========================================================================

def advisers_acceptance():
    s = []
    s.append(p("<b>ADVISER'S ACCEPTANCE FORM</b>", BODY_CENTER))
    s.append(gap(0.25))
    s.append(p(
        "<b>NAME OF PROPONENTS:</b> &nbsp;&nbsp;&nbsp;&nbsp;"
        "Lynbir Ace C. Banaag<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "Edrian M. Patulot<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "Aaron S. Villaluna",
    ))
    s.append(gap(0.15))
    s.append(p(
        "<b>APPROVED RESEARCH TITLE:</b> &nbsp;&nbsp;&nbsp;Inventory "
        "System and POS with Smart Weighing Scale for Fresh Produce",
    ))
    s.append(gap(0.15))
    s.append(p("<b>AREA OF STUDY:</b>"))
    s.append(gap(0.3))
    s.append(p("<b>CONFORME:</b>", BODY_CENTER))
    s.append(gap(0.25))
    s.append(p("<b>Engr. Ranzez Xyryl M. Encarnacion</b>", BODY_CENTER))
    s.append(p("Thesis Adviser", BODY_CENTER))
    s.append(gap(0.25))
    s.append(p("<b>APPROVED BY:</b>", BODY_CENTER))
    s.append(gap(0.25))

    from reportlab.platypus import Table, TableStyle
    rows = [
        [p("<b>Ms. Terranya M. Tiamson</b>", BODY_CENTER),
         p("<b>Date:</b>", BODY_CENTER)],
        [p("Thesis Coordinator", BODY_CENTER), p("", BODY_CENTER)],
    ]
    table = Table(rows, colWidths=[3.0 * inch, 3.0 * inch])
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    s.append(table)
    s.append(gap(0.25))
    s.append(p("<b>NOTED BY:</b>", BODY_CENTER))
    s.append(gap(0.25))
    s.append(p("<b>Engr. Jay B. Ilagan</b>", BODY_CENTER))
    s.append(p("Program Head", BODY_CENTER))
    s.append(page_break())
    return s


def build_back_matter():
    """References + Appendices + CVs + Adviser's Acceptance Form."""
    pages = []
    pages.extend(references())
    pages.extend(appendices())
    pages.extend(curriculum_vitae())
    pages.extend(advisers_acceptance())
    return pages
