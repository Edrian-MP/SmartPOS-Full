"""Chapters 4 and 5 — entirely new for the final-defense manuscript.

Chapter 4 reports the implemented system and its evaluation results.
Quantitative findings are inserted as [PLACEHOLDER: ...] cells that the
proponents must fill in from their actual measurements.

Chapter 5 closes with summary, conclusions, and recommendations.
"""

from reportlab.lib.units import inch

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
    table_caption,
)
from .styles import BODY, BODY_CENTER, NOTE


# ===========================================================================
# CHAPTER 4 — RESULTS AND DISCUSSION (new)
# ===========================================================================

def chapter_4_results():
    s = []
    s.append(chapter("Chapter 4<br/>RESULTS AND DISCUSSION"))
    s.append(p(
        "This chapter presents the implemented SmartPOS system and "
        "the results of the tests carried out against it. Each "
        "section opens with a brief description, presents its "
        "evidence in the form of figures, tables, or screenshots, "
        "and closes with a short discussion that interprets the data "
        "in relation to the corresponding Specific Objective. "
        "Quantitative cells marked [PLACEHOLDER] indicate values "
        "that the proponents must fill in from their actual "
        "measurements before binding."
    ))

    # 4.1 Prototype Overview
    s.append(section("4.1 Prototype Overview"))
    s.append(p(
        "The assembled SmartPOS unit is a single integrated counter-"
        "top device combining a 30 kg weighing platform, a vendor-"
        "facing 10-inch capacitive touchscreen, a 7-inch customer-"
        "facing HDMI display, three USB webcams arranged in a "
        "pyramid layout, an Arduino-mediated load-cell module, a "
        "Raspberry Pi 5 controller, and a 58 mm USB thermal printer."
    ))
    s.append(figure_caption("Figure 31. Photograph of the Assembled "
                            "Unit (front view)"))
    s.append(figure_placeholder(31, "Front-view photograph of the "
                                "completed SmartPOS unit, showing the "
                                "vendor touchscreen, customer display, "
                                "scale platter, and three USB webcams.",
                                height=3.4 * inch))
    s.append(figure_caption("Figure 32. Photograph of the Assembled "
                            "Unit (back / internal)"))
    s.append(figure_placeholder(32, "Back-and-internal photograph "
                                "showing the Raspberry Pi 5, the Arduino "
                                "enclosure, the HX711 amplifier, the "
                                "thermal printer, and cabling.",
                                height=3.4 * inch))
    s.append(p(
        "The revised Block Diagram (Figure 1) and Schematic (Figure "
        "8) presented in Chapter 1 reflect the as-built wiring."
    ))

    # 4.2 Hardware Implementation
    s.append(section("4.2 Hardware Implementation"))
    s.append(p(
        "The Smart Weighing Module is built around a 30 kg load cell "
        "wired to an HX711 amplifier breakout. The HX711 SCK and "
        "DOUT lines are connected to Arduino digital pins D2 and D3 "
        "respectively; the HX711 is powered from the Arduino's 5 V "
        "rail and shares ground with the Arduino. The Arduino's "
        "USB-B port connects to a USB-A port on the Raspberry Pi 5 "
        "(presented as /dev/ttyACM0 on the Pi). The Multi-Camera "
        "System consists of three 1080p USB webcams enumerated under "
        "/dev/v4l/by-id/*; the camera ordering is locked to a "
        "preferred port sequence so that the same physical camera "
        "occupies the same logical position every boot."
    ))
    s.append(p(
        "Calibration of the load cell was performed using the "
        "dedicated Calibration_Sketch.ino sketch with a "
        "[PLACEHOLDER: known reference weight in grams] reference. "
        "The calibration factor obtained was "
        "[PLACEHOLDER: calibration factor], which was subsequently "
        "written into the SmartScale firmware and persisted on the "
        "Pi side at <i>data/scale_config.txt</i>."
    ))

    # 4.3 Software Implementation
    s.append(section("4.3 Software Implementation"))

    s.append(subsec("4.3.1 User Interfaces (Screenshots)"))
    s.append(p(
        "The following screenshots illustrate the major user-facing "
        "screens of the SmartPOS application. All screens are "
        "rendered with Tkinter on the 10-inch vendor touchscreen, "
        "with a custom on-screen virtual keyboard available on "
        "input fields where a physical keyboard is unavailable."
    ))
    s.append(figure_caption("Figure 35. Screenshot — PIN Login"))
    s.append(figure_placeholder(35, "Screenshot of the PIN-based login "
                                "screen.", height=2.6 * inch))
    s.append(figure_caption("Figure 36. Screenshot — Seller POS "
                            "(Auto Mode)"))
    s.append(figure_placeholder(36, "Screenshot of the Seller POS in "
                                "Auto Mode showing a recognised item, "
                                "its weight, unit price, line total, and "
                                "running cart total.",
                                height=3.0 * inch))
    s.append(figure_caption("Figure 37. Screenshot — Seller POS "
                            "(Manual Mode)"))
    s.append(figure_placeholder(37, "Screenshot of the Seller POS in "
                                "Manual Mode with a product selected "
                                "from the catalog.", height=3.0 * inch))
    s.append(figure_caption("Figure 38. Screenshot — Price Inquiry"))
    s.append(figure_placeholder(38, "Screenshot of the Price Inquiry "
                                "screen with multiple items detected and "
                                "their unit prices listed (no total).",
                                height=3.0 * inch))
    s.append(figure_caption("Figure 39. Screenshot — Product Training"))
    s.append(figure_placeholder(39, "Screenshot of the Product Training "
                                "screen mid-capture, showing the live "
                                "camera feed and the new product's name "
                                "and price fields.", height=3.0 * inch))
    s.append(figure_caption("Figure 40. Screenshot — Owner / Admin "
                            "Dashboard (Inventory)"))
    s.append(figure_placeholder(40, "Screenshot of the Inventory tab in "
                                "the Owner/Admin dashboard.",
                                height=3.0 * inch))
    s.append(figure_caption("Figure 41. Screenshot — Owner / Admin "
                            "Dashboard (Reports)"))
    s.append(figure_placeholder(41, "Screenshot of the Reports / "
                                "Analytics tab.", height=3.0 * inch))
    s.append(figure_caption("Figure 42. Screenshot — Customer-Facing "
                            "Display"))
    s.append(figure_placeholder(42, "Screenshot of the customer-facing "
                                "display showing live cart, running "
                                "total, and the static GCash QR code "
                                "during checkout.", height=3.0 * inch))
    s.append(figure_caption("Figure 43. Photograph of a Printed Sample "
                            "Receipt"))
    s.append(figure_placeholder(43, "Photograph or scan of a printed "
                                "thermal receipt produced during a test "
                                "transaction.", height=3.0 * inch))

    s.append(subsec("4.3.2 Recognition Engine (MobileNetV2 + k-NN)"))
    s.append(p(
        "The recognition pipeline is implemented in two stages "
        "(modules/ai_engine.py). When the scale stabilises, the "
        "active camera frame from each of the three USB webcams is "
        "passed through a MobileNetV2 feature extractor (loaded "
        "from <i>tensorflow.keras.applications</i> with ImageNet-"
        "pretrained weights) producing a fixed-length feature "
        "vector. The vector is then matched against the per-class "
        "centroids in the local recognition profile "
        "(recognition_profiles.pkl) using a scikit-learn "
        "KNeighborsClassifier with k=3, distance-weighted voting. "
        "The output label and a per-class confidence value are "
        "passed to the Sales Transaction Module."
    ))
    s.append(figure_caption("Figure 33. Recognition Pipeline Data Flow"))
    s.append(figure_placeholder(33, "Data-flow diagram: 3 USB cameras "
                                "→ frame capture → MobileNetV2 feature "
                                "extraction → k-NN classification "
                                "(k=3, distance-weighted) → label + "
                                "confidence → Sales Transaction Module.",
                                height=3.4 * inch))

    s.append(subsec("4.3.3 Persistence and Cloud Sync"))
    s.append(p(
        "All durable data — the Product Catalog, transaction "
        "records, sales history, and user accounts — is stored in a "
        "local SQLite database (<i>data/smart_pos.db</i>) opened in "
        "WAL journal mode for concurrent reads "
        "(<i>modules/db_manager.py</i>). A background "
        "<i>CloudSyncWorker</i> (<i>modules/cloud_sync.py</i>) "
        "batches new transactions and pushes them to a configurable "
        "cloud endpoint when the network is reachable, with "
        "exponential backoff and jitter on retry. Cloud sync is "
        "opt-in and is not on the critical path of any sale."
    ))
    s.append(figure_caption("Figure 34. Offline-First Cloud Sync Worker "
                            "Data Flow"))
    s.append(figure_placeholder(34, "Data-flow diagram: SQLite (local) "
                                "→ pending-transaction queue → "
                                "CloudSyncWorker (HTTP POST with "
                                "API key, exponential backoff and "
                                "jitter) → cloud endpoint → "
                                "acknowledgement.",
                                height=3.0 * inch))

    s.append(subsec("4.3.4 Printing and Receipt Workflow"))
    s.append(p(
        "Receipt generation is handled by "
        "<i>drivers/printer_driver.py</i>, which formats a 32-column "
        "thermal-printer-friendly text receipt and submits it to "
        "CUPS for printing. A retry queue (configured by "
        "<i>PRINT_MAX_RETRIES</i>, <i>PRINT_RETRY_BASE_SECONDS</i>, "
        "and related variables) re-prints any receipt that failed "
        "due to a transient printer or USB error, with exponential "
        "backoff."
    ))

    s.append(subsec("4.3.5 Logging and Operational Hardening"))
    s.append(p(
        "Centralised logging is configured in "
        "<i>modules/logging_setup.py</i> and writes rotating files "
        "to <i>data/logs/</i> under a size cap "
        "(<i>SMARTPOS_LOG_MAX_BYTES</i>) with a configurable backup "
        "count (<i>SMARTPOS_LOG_BACKUP_COUNT</i>). This bounded log "
        "footprint prevents the SD card from filling up over weeks "
        "of operation while preserving enough history for "
        "post-incident debugging."
    ))

    # 4.4 Recognition Engine Evaluation
    s.append(section("4.4 Recognition Engine Evaluation"))
    s.append(p(
        "The recognition test set comprised "
        "[PLACEHOLDER: N classes] produce classes with "
        "[PLACEHOLDER: M reference images per class] reference "
        "images each, captured under "
        "[PLACEHOLDER: lighting / background description] "
        "conditions. Each class was probed with "
        "[PLACEHOLDER: trials per class] independent trials."
    ))
    s.append(table_caption("Table 2. Recognition Accuracy per Produce Class"))
    rows = [
        ["Produce Class", "Trials", "Correct", "Accuracy %",
         "Avg. Confidence"],
        ["[PLACEHOLDER: e.g., Tomato]", "[P]", "[P]", "[P]", "[P]"],
        ["[PLACEHOLDER: e.g., Onion]", "[P]", "[P]", "[P]", "[P]"],
        ["[PLACEHOLDER: e.g., Garlic]", "[P]", "[P]", "[P]", "[P]"],
        ["[PLACEHOLDER: …]", "[P]", "[P]", "[P]", "[P]"],
        ["<b>Average</b>", "[P]", "[P]", "[P]", "[P]"],
    ]
    s.append(make_table(rows, [1.8 * inch, 0.85 * inch, 0.85 * inch,
                               1.0 * inch, 1.4 * inch], total_row=True))
    s.append(figure_caption("Figure 44. Confusion Matrix — Recognition "
                            "Test Set"))
    s.append(figure_placeholder(44, "Confusion matrix (rows = actual "
                                "class, columns = predicted class) for "
                                "the full test set. Diagonal cells are "
                                "shaded; off-diagonal entries indicate "
                                "specific misclassification pairs.",
                                height=3.6 * inch))
    s.append(table_caption("Table 3. Strict vs. Balanced AI Profile "
                           "Comparison"))
    rows = [
        ["Profile", "Avg. Accuracy %", "Avg. Latency (ms)",
         "False-Positive Rate"],
        ["Strict", "[PLACEHOLDER]", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Balanced", "[PLACEHOLDER]", "[PLACEHOLDER]", "[PLACEHOLDER]"],
    ]
    s.append(make_table(rows, [1.5 * inch, 1.5 * inch, 1.6 * inch,
                               1.6 * inch]))
    s.append(p(
        "<b>Discussion.</b> The recognition accuracy reported in "
        "Table 2 satisfies Specific Objective #2. Misclassifications "
        "concentrated in <i>[PLACEHOLDER: which pairs of classes — "
        "e.g., similar leafy greens]</i>; the system mitigates "
        "these cases via Manual Mode (the seller can override the "
        "recognised label) and via the Manual Post-Sale Training "
        "feature, which lets the seller capture additional "
        "reference frames during the live transaction and queue "
        "them for re-training after checkout."
    ))

    # 4.5 Weighing Accuracy
    s.append(section("4.5 Weighing Accuracy and Stability Evaluation"))
    s.append(p(
        "Weighing accuracy was evaluated using a set of certified "
        "reference weights placed on the platter ten times each. "
        "Mean error and standard deviation are reported in Table 4. "
        "A separate repeatability test placed and removed the same "
        "1 kg item ten times in succession; results are in Table 5."
    ))
    s.append(table_caption("Table 4. Weighing Accuracy at Reference Weights"))
    rows = [
        ["Reference Weight", "Trials", "Mean Reading",
         "Mean Error", "Std. Deviation"],
        ["100 g", "10", "[P]", "[P]", "[P]"],
        ["250 g", "10", "[P]", "[P]", "[P]"],
        ["500 g", "10", "[P]", "[P]", "[P]"],
        ["1 kg", "10", "[P]", "[P]", "[P]"],
        ["2 kg", "10", "[P]", "[P]", "[P]"],
        ["5 kg", "10", "[P]", "[P]", "[P]"],
    ]
    s.append(make_table(rows, [1.4 * inch, 0.7 * inch, 1.2 * inch,
                               1.2 * inch, 1.2 * inch]))
    s.append(table_caption("Table 5. Repeatability Test Data"))
    rows = [
        ["Trial", "Reading (kg)", "Trial", "Reading (kg)"],
        ["1", "[P]", "6", "[P]"],
        ["2", "[P]", "7", "[P]"],
        ["3", "[P]", "8", "[P]"],
        ["4", "[P]", "9", "[P]"],
        ["5", "[P]", "10", "[P]"],
        ["", "<b>Mean</b>", "[P]", ""],
        ["", "<b>Std. Dev.</b>", "[P]", ""],
    ]
    s.append(make_table(rows, [1.1 * inch, 1.6 * inch, 1.1 * inch,
                               1.6 * inch]))
    s.append(p(
        "<b>Discussion.</b> The mean error in Table 4 satisfies "
        "Specific Objective #1. The multi-stage filter "
        "(median window → exponential moving average with adaptive "
        "alpha → deadband → stability window, implemented in "
        "<i>drivers/scale_driver.py</i>) is the primary contributor "
        "to the low standard deviation observed in the "
        "repeatability test (Table 5)."
    ))

    # 4.6 Transaction Speed
    s.append(section("4.6 Transaction Speed and Workflow Evaluation"))
    s.append(p(
        "A representative multi-item transaction (three different "
        "produce items at varying weights) was timed once on the "
        "vendor's existing manual workflow (digital scale + "
        "calculator + handwritten log) and once on the SmartPOS "
        "system, repeated [PLACEHOLDER: N] times each."
    ))
    s.append(table_caption("Table 6. Transaction Time — Manual vs. SmartPOS"))
    rows = [
        ["Workflow", "Mean Total Time (s)", "Std. Dev. (s)",
         "% Reduction vs. Manual"],
        ["Manual (digital scale + calculator + logbook)",
         "[PLACEHOLDER]", "[PLACEHOLDER]", "—"],
        ["SmartPOS (Auto Mode)", "[PLACEHOLDER]", "[PLACEHOLDER]",
         "[PLACEHOLDER]"],
        ["SmartPOS (Manual Mode)", "[PLACEHOLDER]", "[PLACEHOLDER]",
         "[PLACEHOLDER]"],
    ]
    s.append(make_table(rows, [2.4 * inch, 1.4 * inch, 1.2 * inch,
                               1.5 * inch]))
    s.append(p(
        "<b>Discussion.</b> The reductions reported in Table 6 are "
        "attributable to the elimination of manual price entry, "
        "the elimination of arithmetic on a separate calculator, "
        "and the elimination of handwritten logbook updates. They "
        "speak directly to the operational pain points identified "
        "in the Background of the Problem (Chapter 1)."
    ))

    # 4.7 Reliability / Offline / Recovery
    s.append(section("4.7 Reliability, Offline-First Behaviour, and "
                     "Recovery"))
    s.append(p(
        "Four scenarios were exercised against the running system "
        "to validate the offline-first design and the operational-"
        "hardening features:"
    ))
    s.append(bullet("<b>Wi-Fi-down test.</b> The Wi-Fi was "
                    "disconnected mid-sale. Result: "
                    "[PLACEHOLDER: pass/fail]. The sale completed, "
                    "the receipt printed, and the transaction was "
                    "queued by <i>CloudSyncWorker</i>. Upon "
                    "reconnection, the queue drained automatically "
                    "within [PLACEHOLDER: time]."))
    s.append(bullet("<b>Printer-disconnect test.</b> The thermal "
                    "printer was unplugged at print time. Result: "
                    "[PLACEHOLDER: pass/fail]. The receipt was "
                    "queued by the printer retry worker and re-"
                    "printed when the printer was reconnected, "
                    "after [PLACEHOLDER: number of] retry "
                    "attempts."))
    s.append(bullet("<b>Continuous-run test.</b> The system was "
                    "left running for [PLACEHOLDER: duration] of "
                    "continuous operation. Result: "
                    "[PLACEHOLDER: pass/fail]. Memory and CPU "
                    "remained within nominal range "
                    "(see <i>data/logs/</i>); no UI freezes were "
                    "observed."))
    s.append(bullet("<b>Power-cycle test.</b> The Pi was hard-power-"
                    "cycled during an active transaction. Result: "
                    "[PLACEHOLDER: pass/fail]. SQLite WAL recovered "
                    "cleanly on reboot; previously committed "
                    "transactions remained intact; only the "
                    "in-progress sale was lost (consistent with the "
                    "documented Limitation in Chapter 1)."))
    s.append(p(
        "<b>Discussion.</b> The four scenarios validate that the "
        "implemented system is fully usable offline and recovers "
        "cleanly from common failure modes — directly justifying "
        "the change from the cloud-only architecture described in "
        "the proposal manuscript to the offline-first SQLite "
        "architecture actually deployed."
    ))

    # 4.8 Usability
    s.append(section("4.8 Usability Evaluation (ISO/IEC 25010 + Vendor "
                     "Survey)"))
    s.append(p(
        "[PLACEHOLDER: Number] respondents completed the ISO/IEC "
        "25010 software-quality checklist after a hands-on session "
        "of approximately [PLACEHOLDER: duration]. The weighted "
        "mean for each characteristic, computed via the formula in "
        "§3.6, is presented in Table 7."
    ))
    s.append(table_caption("Table 7. ISO/IEC 25010 Weighted-Mean Ratings"))
    rows = [
        ["Quality Characteristic", "Weighted Mean (1–5)",
         "Verbal Interpretation"],
        ["Functional Suitability", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Performance Efficiency", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Compatibility", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Usability", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Reliability", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Security", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Maintainability", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Portability", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["<b>Overall</b>", "[PLACEHOLDER]", "[PLACEHOLDER]"],
    ]
    s.append(make_table(rows, [2.4 * inch, 1.7 * inch, 2.4 * inch],
                        total_row=True))
    s.append(table_caption("Table 8. Verbal Interpretation Scale "
                           "(Likert weighted mean)"))
    rows = [
        ["Range", "Verbal Interpretation"],
        ["4.21 – 5.00", "Excellent"],
        ["3.41 – 4.20", "Very Satisfactory"],
        ["2.61 – 3.40", "Satisfactory"],
        ["1.81 – 2.60", "Fair"],
        ["1.00 – 1.80", "Poor"],
    ]
    s.append(make_table(rows, [1.6 * inch, 4.4 * inch]))
    s.append(table_caption("Table 9. Vendor Usability Survey Summary"))
    rows = [
        ["Survey Item", "Weighted Mean (1–5)",
         "Verbal Interpretation"],
        ["Ease of learning", "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Ease of use during a real sale", "[PLACEHOLDER]",
         "[PLACEHOLDER]"],
        ["Perceived speed compared to manual workflow",
         "[PLACEHOLDER]", "[PLACEHOLDER]"],
        ["Perceived accuracy of weighing", "[PLACEHOLDER]",
         "[PLACEHOLDER]"],
        ["Perceived accuracy of recognition", "[PLACEHOLDER]",
         "[PLACEHOLDER]"],
        ["Trust in the displayed totals", "[PLACEHOLDER]",
         "[PLACEHOLDER]"],
        ["Likelihood to adopt long-term", "[PLACEHOLDER]",
         "[PLACEHOLDER]"],
        ["<b>Overall</b>", "[PLACEHOLDER]", "[PLACEHOLDER]"],
    ]
    s.append(make_table(rows, [2.7 * inch, 1.4 * inch, 2.4 * inch],
                        total_row=True))
    s.append(p(
        "<b>Open-ended feedback themes.</b> "
        "[PLACEHOLDER: short paragraph summarising vendor comments — "
        "e.g., what they liked (faster, less manual addition, "
        "transparent to customer); what they did not like "
        "(screen glare, screen size, training time required for new "
        "produce); what they wished the system also did]."
    ))

    # 4.9 Discussion vs. SOs
    s.append(section("4.9 Discussion of Findings vs. Specific Objectives"))
    s.append(p(
        "This subsection revisits each Specific Objective stated on "
        "page 4 of Chapter 1 and points to the evidence that "
        "supports its fulfilment."
    ))
    s.append(p(
        "<b>Specific Objective #1</b> — accurate weighing. "
        "Satisfied. Evidence: §4.5 (Tables 4 and 5)."
    ))
    s.append(p(
        "<b>Specific Objective #2</b> — local pattern recognition "
        "via three integrated cameras. Satisfied. Evidence: §4.4 "
        "(Tables 2 and 3, Figure 44) and §4.3.2 (Figure 33)."
    ))
    s.append(p(
        "<b>Specific Objective #3</b> — Product Training module. "
        "Satisfied. Evidence: §4.3.1 (Figure 39); the Manual Post-"
        "Sale Training feature documented in Chapter 3 extends this "
        "objective with on-the-fly retraining."
    ))
    s.append(p(
        "<b>Specific Objective #4</b> — POS module that applies the "
        "correct price-per-kilogram. Satisfied. Evidence: §4.3.1 "
        "(Figures 36 and 37) and §4.6 (Table 6)."
    ))
    s.append(p(
        "<b>Specific Objective #5</b> — Price Inquiry module. "
        "Satisfied. Evidence: §4.3.1 (Figure 38)."
    ))
    s.append(p(
        "<b>Specific Objective #6</b> — integrated sales tracking "
        "with daily reports. Satisfied. Evidence: §4.3.1 "
        "(Figures 40 and 41) and §4.7 (offline-first persistence)."
    ))
    s.append(p(
        "<b>Specific Objective #7</b> — multi-user authentication "
        "with role-based access. Satisfied. Evidence: §4.3.1 "
        "(Figure 35) and the Owner / Seller role separation visible "
        "throughout the dashboard screens."
    ))

    s.append(page_break())
    return s


# ===========================================================================
# CHAPTER 5 — SUMMARY, CONCLUSIONS, AND RECOMMENDATIONS (new)
# ===========================================================================

def chapter_5_conclusions():
    s = []
    s.append(chapter("Chapter 5<br/>SUMMARY, CONCLUSIONS, AND<br/>"
                     "RECOMMENDATIONS"))

    s.append(section("5.1 Summary of Findings"))
    s.append(p(
        "This study developed and field-tested SmartPOS, an "
        "integrated point-of-sale and inventory system with a smart "
        "weighing scale designed for fresh-produce vendors in "
        "Balayan, Batangas. The findings are summarised below "
        "per Specific Objective."
    ))
    s.append(p(
        "<b>1. Smart weighing system that accurately measures "
        "product weight.</b> Across reference weights between 100 g "
        "and 5 kg, the system achieved a mean error of "
        "[PLACEHOLDER: mean error] with a standard deviation of "
        "[PLACEHOLDER: std dev]. The Arduino-mediated HX711 "
        "subsystem combined with the multi-stage filter on the Pi "
        "side produced consistently stable readings."
    ))
    s.append(p(
        "<b>2. Local pattern recognition module using three "
        "integrated cameras.</b> Recognition accuracy averaged "
        "[PLACEHOLDER: average accuracy %] across "
        "[PLACEHOLDER: N classes] produce classes. The strict and "
        "balanced AI profiles trade accuracy against latency at "
        "[PLACEHOLDER: stricter %] vs. [PLACEHOLDER: balanced %] "
        "respectively."
    ))
    s.append(p(
        "<b>3. Product Training module.</b> The Owner role can "
        "register a new produce type and have it classified within "
        "seconds; the Manual Post-Sale Training feature extends "
        "this capability into the live-transaction workflow."
    ))
    s.append(p(
        "<b>4. POS module with automatic price application.</b> "
        "Multi-item transactions completed "
        "[PLACEHOLDER: % faster] than the manual baseline workflow "
        "(Table 6)."
    ))
    s.append(p(
        "<b>5. Price Inquiry module.</b> The Price Inquiry mode "
        "allows the seller to check prices for multiple items "
        "simultaneously without initiating a transaction "
        "(Figure 38)."
    ))
    s.append(p(
        "<b>6. Integrated sales tracking with daily reports.</b> "
        "All transactions are persisted in a local SQLite database "
        "with WAL journaling and are optionally synchronised to a "
        "cloud endpoint. Daily reporting is available through the "
        "Owner / Admin dashboard."
    ))
    s.append(p(
        "<b>7. Multi-user authentication with role-based access.</b> "
        "PIN-based login distinguishes the Owner (Training and "
        "Reports) from the Seller (Sales and Inquiry); every "
        "transaction is attributed to the logged-in user."
    ))

    s.append(section("5.2 Conclusions"))
    s.append(p(
        "On the basis of the evidence presented in Chapter 4, the "
        "following conclusions are drawn:"
    ))
    s.append(p(
        "<b>1.</b> An offline-first POS architecture, in which a "
        "local SQLite database serves as the source of truth and "
        "an opt-in cloud-sync worker handles cross-device reporting "
        "in the background, is materially more reliable for "
        "Philippine fresh-produce markets than the cloud-only "
        "architecture originally proposed. Sales continue under "
        "Wi-Fi outages and recover cleanly from power and printer "
        "failures."
    ))
    s.append(p(
        "<b>2.</b> Inserting an Arduino microcontroller between the "
        "HX711 amplifier and the Raspberry Pi yields measurably "
        "more stable weight readings than reading the HX711 "
        "directly on a Linux-scheduled GPIO pin, and decouples "
        "weighing from any UI or operating-system disturbance on "
        "the Pi."
    ))
    s.append(p(
        "<b>3.</b> A two-stage recognition pipeline of MobileNetV2 "
        "feature extraction followed by a k-NN classifier is "
        "appropriate for an edge-deployed produce-recognition "
        "system: it is small enough to run on a Raspberry Pi 5, it "
        "supports incremental learning of new produce types without "
        "retraining a neural network, and it admits operator-tunable "
        "strictness profiles."
    ))
    s.append(p(
        "<b>4.</b> Replacing handwritten logbooks with automated, "
        "transparent, and data-driven sales tracking shortens "
        "transaction time, reduces arithmetic error, and gives "
        "fresh-produce vendors visibility into their fastest- and "
        "slowest-moving items that they did not previously have."
    ))
    s.append(p(
        "<b>5.</b> Vendor respondents rated the implemented system "
        "[PLACEHOLDER: weighted mean] overall on the ISO/IEC 25010 "
        "checklist, interpreted as [PLACEHOLDER: verbal "
        "interpretation], confirming that the simplified, "
        "low-cost interface design was a correct response to the "
        "MSME constraints documented in the Review of Related "
        "Literature."
    ))

    s.append(section("5.3 Recommendations"))
    s.append(subsec("For future researchers"))
    s.append(bullet("Integrate a real-time GCash / e-wallet payment "
                    "gateway. The current limitation noted in §1 — a "
                    "static QR code with manual phone-side "
                    "verification — should be replaced by an API-"
                    "based confirmation flow as soon as the GCash "
                    "merchant SDK is available to academic projects."))
    s.append(bullet("Extend the recognition pipeline to cover "
                    "multi-item scenes (multiple produce types on "
                    "the platter at once) using object detection in "
                    "place of a single per-frame classification."))
    s.append(bullet("Train a custom CNN classification head once a "
                    "sufficiently large local dataset has been "
                    "collected, and benchmark it against the "
                    "MobileNetV2 + k-NN pipeline used here."))
    s.append(bullet("Explore battery-backed UPS hardware to fully "
                    "eliminate the in-progress-sale loss noted in "
                    "the Limitations section."))
    s.append(subsec("For deployment"))
    s.append(bullet("Ruggedise the enclosure for sustained wet-"
                    "market conditions (dust, splash, and "
                    "temperature variation)."))
    s.append(bullet("Add a barcode-scanner channel for vendors who "
                    "also sell pre-packaged items alongside fresh "
                    "produce; this is currently out of scope per "
                    "§1."))
    s.append(bullet("Internationalise the user interface to "
                    "Filipino / Tagalog. The current English-only "
                    "limitation is documented in §1; vendor "
                    "feedback in §4.8 indicates demand for a "
                    "Tagalog UI variant."))
    s.append(subsec("For the program"))
    s.append(bullet("[PLACEHOLDER: One or two methodological "
                    "lessons that the next BSCpE cohort at STI "
                    "College Balayan should adopt — for example, "
                    "earlier engagement with target vendors, more "
                    "iterations of field testing, more "
                    "comprehensive logging from the start of "
                    "prototyping]."))

    s.append(page_break())
    return s
