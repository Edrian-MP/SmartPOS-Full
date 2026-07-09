"""Chapters 1, 2, 3 — reproduce original content verbatim where unchanged,
apply the changes from the Manuscript Change Document, and add the new
Chapter 3 subsections (3.3 Test Plan onward) per the Final Defense
Manuscript Additions document."""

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
# CHAPTER 1 — INTRODUCTION (lightly revised: tense + scope)
# ===========================================================================

def chapter_1_introduction():
    s = []
    s.append(chapter("Chapter 1<br/>INTRODUCTION"))
    s.append(p(
        "Traditional fresh produce markets throughout the Philippines are "
        "vital to the economy, providing livelihoods to local vendors and "
        "fresh goods to consumers (Carmen et al., 2022). Despite their "
        "importance, many vendors rely on manual processes that introduce "
        "inefficiencies, calculation errors, and long transaction times. "
        "Vendors typically use digital weighing scales that calculate "
        "individual item prices by multiplying the product's weight by the "
        "entered price per kilogram. However, when customers purchase "
        "multiple items, vendors must manually add each item's price using "
        "separate calculators or mental arithmetic while also maintaining "
        "notebook-based sales records. This practice creates bottlenecks "
        "during busy periods and increases the risk of inaccurate income "
        "tracking. Customers, meanwhile, often experience a lack of "
        "pricing transparency and delays due to manual invoice "
        "preparation."
    ))
    s.append(p(
        "In recent years, digital transformation efforts have sought to "
        "address inefficiencies in open-air markets using digital "
        "weighing scales and advanced Point of Sale (POS) systems. While "
        "digital weighing scales automate per-item pricing, they cannot "
        "accumulate totals for multiple products, requiring manual "
        "addition by vendors. By contrast, many supermarket POS systems "
        "integrate weighing scales with a barcode-scanner workflow. This "
        "process typically happens at a service counter in a department "
        "where a staff member weighs the product, selects the item on a "
        "dedicated scale system, and prints a price-embedded barcode "
        "label. This label is attached to the item, which the customer "
        "then brings to the main checkout. The cashier simply scans this "
        "label just like a pre-packaged item (Zhou et al., 2021). Despite "
        "these benefits, such supermarket-oriented POS setups are often "
        "expensive and complex, making them unsuitable for open-air "
        "fresh-produce environments due to infrastructure requirements "
        "and cost (Carmen et al., 2020)."
    ))

    # ----- Background of the Problem -----
    s.append(section("Background of the Problem"))
    s.append(p(
        "Traditional fresh produce markets in the Philippines are vital "
        "sources of income for many small-scale vendors and provide "
        "fresh and affordable goods to consumers. Vendors typically use "
        "digital or mechanical weighing scales to price perishable "
        "items. However, many of these vendors are held back by the "
        "slow, error-prone, and entirely manual processes. These daily "
        "challenges make it difficult to serve customers quickly and to "
        "accurately track their daily sales."
    ))
    s.append(p(
        "The primary transactional bottleneck is the manual nature of "
        "multi-item sales in fresh produce retail. Most fresh produce "
        "vendors use standalone digital scales that compute per-item "
        "totals from weight and a manually entered price per kilogram, "
        "but the vendor still has to add multiple items using mental "
        "arithmetic or a separate calculator. Under queue pressure, "
        "this step can easily lead to calculation errors, such as "
        "vendors pressing the wrong numbers on the scale. This manual "
        "totaling of multiple items slows down the entire line, which "
        "can cause impatient customers to leave during busy hours."
    ))
    s.append(p(
        "A distinct problem is the constant, manual price entry for "
        "every item. As vendors confirmed in interviews, prices are "
        "highly volatile and do not just change seasonally—they can "
        "change depending on the supply, sometimes even daily. Because "
        "prices are not fixed, vendors must correctly recall and "
        "manually re-enter the new price-per-kilogram for every single "
        "item weighed. This repetitive process adds extra steps to "
        "every transaction and can easily lead to pressing the wrong "
        "digits or applying the wrong price."
    ))
    s.append(p(
        "Another significant challenge is recording sales by hand in "
        "notebooks or logbooks. This makes it hard to track sales and "
        "income, review past transactions, and accurately identify "
        "sales patterns. Without this data, vendors cannot easily see "
        "which products sell the most for restocking, nor can they "
        "identify which products are slow-moving and should be "
        "purchased in smaller quantities to prevent spoilage. Without "
        "digital records, owners have less control and daily totals "
        "are often inaccurate, which makes end-of-day balancing "
        "harder. Many vendors also handwrite invoices for each "
        "transaction, a time-consuming and error-prone practice. "
        "Handwritten invoices increase the risk of inaccuracies, slow "
        "customer service, and reduce the professionalism of the "
        "transaction experience. They are also more difficult to "
        "organize and preserve, increasing the risk of record loss "
        "that complicates dispute resolution and end-of-day reporting."
    ))
    s.append(p(
        "Interviews with local fresh-produce vendors confirmed all "
        "these issues and showed that the current tools they use do not "
        "meet their workflow needs. Vendors expressed strong interest "
        "in a system that can automatically accumulate the prices of "
        "multiple products, display clear running totals, provide a "
        "preloaded product catalog, print invoices, and offer "
        "accessible sales reporting and basic analytics such as "
        "identifying fastest-moving items. Their feedback highlights "
        "the need for a single, integrated solution that reduces "
        "manual work, improves transparency, and supports more "
        "efficient daily operations."
    ))
    s.append(p(
        "This research developed an integrated POS that combines a "
        "digital weighing scale with a touchscreen interface, local "
        "pattern recognition using three integrated cameras to identify "
        "what is on the scale, owner-controlled price-per-kilogram "
        "configuration, automatic calculation of the final total for "
        "multi-item sales, invoice printing, a customer-facing display "
        "for transparent pricing, and basic sales analytics. By "
        "automating product identification at the scale, applying the "
        "correct price per kilogram without repeated manual entry, and "
        "capturing complete digital records at the moment of sale, the "
        "system streamlines operations, reduces arithmetic errors, "
        "shortens queues, and empowers fresh-produce vendors with "
        "tools adapted to their specific context."
    ))

    # ----- Overview of Current State of Technology -----
    s.append(section("Overview of the Current State of Technology"))
    s.append(p(
        "Barcode technology and electronic point-of-sale systems first "
        "emerged in the 1970s and 1980s as solutions for retail "
        "automation. Early POS systems used barcode scanners to read "
        "product codes and retrieve prices from a central database, "
        "reducing transaction time and errors in supermarkets and large "
        "retail stores (Munna et al., 2024). This approach became the "
        "industry standard for packaged goods because it eliminated "
        "manual price entry and product identification. However, "
        "barcode-based systems were designed for pre-packaged items "
        "with standardized codes and could not be applied to loose, "
        "unpackaged fresh produce that varies in weight and has no "
        "barcode."
    ))
    s.append(p(
        "For fresh produce retail, manual digital weighing scales "
        "became the standard solution. These scales allow vendors to "
        "manually enter a price per kilogram and display the calculated "
        "price for that single item. This technology has remained "
        "largely unchanged for several decades in small shops and fresh "
        "produce markets throughout the Philippines. The manual "
        "weighing scale approach was a functional but limited solution "
        "because it required vendors to manually enter the correct "
        "price-per-kilogram for each item and manually add up totals "
        "for multiple items purchased by a single customer."
    ))
    s.append(p(
        "Single-board computers like the Raspberry Pi have also become "
        "more powerful and affordable, enabling basic IoT and computing "
        "applications in resource-limited environments. Integration of "
        "load-cell sensors with the Raspberry Pi for weight "
        "measurement is now well-documented and technically feasible "
        "with standard components, particularly when an Arduino "
        "microcontroller is used as a deterministic intermediary "
        "between the load-cell amplifier and the Raspberry Pi. "
        "Together, these technological developments — affordable "
        "single-board computers, microcontrollers, load-cell sensors, "
        "and cameras — create an opportunity to build automated "
        "produce recognition and weighing systems for small retailers. "
        "Furthermore, an offline-first local database with optional "
        "cloud synchronisation allows for resilient operation under "
        "intermittent connectivity, while still enabling centralised "
        "reporting when the network is available."
    ))

    # ----- Objectives of the Study -----
    s.append(section("Objectives of the Study"))
    s.append(subsec("General Objective"))
    s.append(p(
        "To develop and implement an Inventory System and POS with "
        "Smart Weighing Scale that uses local pattern recognition to "
        "automate product identification, while also streamlining "
        "pricing, sales tracking, and invoicing for small fresh "
        "produce shops."
    ))
    s.append(subsec("Specific Objectives"))
    s.append(p(
        "1. To design a smart weighing system that accurately measures "
        "product weight and transmits the data to the point-of-sale "
        "application."
    ))
    s.append(p(
        "2. To develop a local pattern recognition module that "
        "utilizes three integrated cameras to automatically identify "
        "fresh produce by matching it against a locally stored "
        "database."
    ))
    s.append(p(
        "3. To create a product training module that allows an owner "
        "to build the pattern recognition database by capturing and "
        "saving reference images for new products."
    ))
    s.append(p(
        "4. To develop a point-of-sale module that processes sales "
        "transactions by seamlessly integrating with the pattern "
        "recognition system and automatically applying the correct "
        "price per kilogram to the weighed and recognized product."
    ))
    s.append(p(
        "5. To develop a price inquiry module for checking the "
        "calculated prices of multiple items simultaneously without "
        "initiating a sale."
    ))
    s.append(p(
        "6. To develop an integrated sales tracking system that "
        "records all transaction details to a database and generates "
        "daily reports, such as identifying fastest-moving items by "
        "analyzing both sales frequency (the number of individual "
        "transactions) and total volume (the total quantity sold)."
    ))
    s.append(p(
        "7. To implement multi-user authentication and role-based "
        "access control through a touchscreen interface, ensuring "
        "proper distinction between Owner (access to training and "
        "reports) and Seller (sales-only) accounts."
    ))

    # ----- Scope and Limitations -----
    s.append(section("Scope and Limitations of the Study"))
    s.append(subsec("Hardware Scope"))
    s.append(p("<b>Control Module.</b> This module is the central "
               "processing unit of the system (Raspberry Pi 5). It "
               "handles all application logic, transaction processing, "
               "user interface rendering, and manages communication "
               "with all peripheral devices, including the smart "
               "weighing and pattern-recognition modules."))
    s.append(p("<b>Microcontroller Module.</b> An Arduino Uno (or "
               "Nano-class equivalent) sits between the HX711 "
               "load-cell amplifier and the Raspberry Pi. It performs "
               "the timing-critical bit-banging of the HX711 SCK / "
               "DOUT lines, applies the calibration factor, and "
               "streams calibrated weight values to the Pi over USB "
               "serial. This decouples weight measurement from the "
               "non-real-time Linux scheduler running on the Pi."))
    s.append(p("<b>Produce Recognition Module.</b> This module "
               "consists of three USB webcams that capture images of "
               "produce from multiple angles to support the local "
               "pattern-matching identification process. It ensures "
               "clear, high-resolution visual input to the software "
               "engine for automated product identification."))
    s.append(p("<b>Smart Weighing Module.</b> This module accurately "
               "measures the weight of the produce. It uses a 30 kg "
               "load-cell sensor and an integrated amplifier (HX711) "
               "to convert analog weight signals into stable digital "
               "data. The HX711 is read by the Arduino microcontroller, "
               "which then forwards calibrated readings to the Control "
               "Module for price calculation."))
    s.append(p("<b>Vendor Interface Module.</b> This module uses the "
               "main touchscreen display (DSI connected) to provide "
               "an intuitive interface for the vendor. It supports "
               "transaction management, system administration "
               "(Owner), and access to the price-inquiry feature."))
    s.append(p("<b>Customer Display Module.</b> This module utilizes "
               "a separate display (HDMI connected) to present "
               "transaction transparency to the customer, showing "
               "items, prices, running totals, and weights in real "
               "time during checkout."))
    s.append(p("<b>Invoice Printing Module.</b> This module manages "
               "the printing process. It generates detailed, itemized "
               "invoices containing product descriptions, weights, "
               "prices, and timestamps for every completed "
               "transaction."))

    s.append(subsec("Software Scope"))
    s.append(p("<b>Pattern Recognition Module.</b> This module "
               "contains the core algorithm that processes the images "
               "captured by the three USB webcams. It uses a "
               "MobileNetV2 transfer-learning feature extractor to "
               "convert each frame into a fixed-length feature vector "
               "and a k-Nearest Neighbors (k=3, distance-weighted) "
               "classifier to match the vector against profiles "
               "stored in the local Product Catalog, providing the "
               "corresponding product label to the Sales Transaction "
               "Module."))
    s.append(p("<b>Product Training Module.</b> This administrative "
               "module is used exclusively by the Owner account. It "
               "allows the owner to capture multiple images of a new "
               "item via the three cameras, process those images to "
               "create a recognition profile, and save the profile to "
               "the local recognition-profile store and the Product "
               "Catalog. This is how the system is \"trained\" to "
               "identify new produce."))
    s.append(p("<b>Sales Transaction Module.</b> This module handles "
               "the core sales process. It seamlessly integrates the "
               "recognized product label and the weight data from the "
               "Smart Weighing Module to calculate the final price "
               "per item and accumulate the total bill. This module "
               "ensures accurate price application and communicates "
               "the final total to the Customer Display Module."))
    s.append(p("<b>Price Inquiry Module.</b> This module enables the "
               "vendor to check prices and running totals for "
               "multiple products manually without initiating a "
               "formal sale. This feature provides price transparency "
               "for customers without generating a transaction "
               "record."))
    s.append(p("<b>Product Catalog Module.</b> This module is the "
               "application's interface to both the local SQLite "
               "database and the optional cloud database. It handles "
               "all necessary CRUD (Create, Read, Update, Delete) "
               "operations, ensuring the Sales Transaction Module, "
               "Pattern Recognition Module, and Product Training "
               "Module can reliably access product names, prices, "
               "stock, and recognition profiles. It also manages the "
               "Owner's ability to change prices and add new "
               "products."))
    s.append(p("<b>Reporting &amp; Analytics Module.</b> This module "
               "retrieves transaction history from the local database "
               "(and the cloud database when available), analyses the "
               "sales records, and generates daily summaries. It "
               "focuses on identifying fastest-moving items by "
               "measuring both the total volume sold and the "
               "frequency (number of transactions)."))
    s.append(p("<b>User Account &amp; Security Module.</b> This "
               "module manages access control using PIN-based login. "
               "It authenticates users, distinguishes between the "
               "Owner role (access to Training and Reports) and the "
               "Seller role (access to Sales Transaction and "
               "Inquiry), and ensures every transaction is attributed "
               "to the correct user for accountability."))

    # ----- Block diagram (revised) -----
    s.append(figure_caption("Figure 1. Block Diagram of the Process (revised)"))
    s.append(figure_placeholder(
        1,
        "Revised block diagram. Input devices (30 kg load cell, "
        "vendor 10\" touchscreen, three USB webcams) feed the Smart "
        "Weighing Module. The HX711 load-cell amplifier connects to "
        "an Arduino microcontroller (NEW), which streams calibrated "
        "weight values over USB serial to the Raspberry Pi 5 (NEW; "
        "previously Pi 4). The Pi runs the Application Software Layer "
        "(Tkinter GUI, Sales Transaction Module, Weighing Scale "
        "Interface via pyserial, Pattern Recognition Module using "
        "MobileNetV2 + k-NN, Invoice Printing Module, Reporting & "
        "Analytics Module, Product Catalog Module, User Account & "
        "Security Module, Product Training Module, Price Inquiry "
        "Module). Persistence is offline-first SQLite (data/"
        "smart_pos.db) with an optional Cloud Sync Worker. Output "
        "devices: Customer Display (7\" HDMI), Invoice Printing "
        "Module (USB), Vendor Interface Module (10\" touchscreen). "
        "Storage: 64 GB Micro SD card.",
        height=4.0 * inch,
    ))

    # Functional description (revised)
    s.append(section("Functional Description of the Block Diagram"))
    s.append(subsec("Central Processing Unit (Raspberry Pi 5)"))
    s.append(p("The central controller for the system. It runs the "
               "operating system and application software, manages "
               "communication with all peripheral devices, controls "
               "the receiving and processing of data, and oversees the "
               "complete transaction workflow from weighing to invoice "
               "generation."))
    s.append(subsec("30 kg Load Cell Sensor"))
    s.append(p("A precision sensor used to measure the mass of "
               "products placed on the weighing platform. It generates "
               "analog signals proportional to the weight, essential "
               "for accurate price computation during transactions."))
    s.append(subsec("HX711 Load Cell Amplifier Module"))
    s.append(p("An interface and amplifier for the load-cell sensor. "
               "It converts the analog signal from the load cell into "
               "a stable digital value. In this implementation the "
               "HX711 is read by an Arduino microcontroller (rather "
               "than directly by the Raspberry Pi GPIO) to guarantee "
               "deterministic timing on its SCK and DOUT lines."))
    s.append(subsec("Arduino Microcontroller"))
    s.append(p("An Arduino Uno-class microcontroller sits between "
               "the HX711 and the Raspberry Pi. The Arduino runs a "
               "compiled C++ firmware that performs the time-critical "
               "bit-banging of the HX711, applies the calibration "
               "factor stored in firmware (and/or in "
               "data/scale_config.txt on the Pi), and transmits the "
               "calibrated weight value over USB serial at 9600 baud. "
               "This decouples weight measurement from the "
               "non-real-time Raspberry Pi OS scheduler."))
    s.append(subsec("Multi-Camera System"))
    s.append(p("The input module consisting of three integrated USB "
               "webcams that capture comprehensive visual data of "
               "items for the local pattern-recognition module. The "
               "cameras are discovered through V4L2 and ordered by "
               "stable /dev/v4l/by-id/* paths to ensure the same "
               "physical camera occupies the same logical position "
               "every boot."))
    s.append(subsec("Touchscreen Display"))
    s.append(p("An interactive input/output device that serves as "
               "the main interface for the vendor. It allows users to "
               "input commands, select products, enter transaction "
               "information, and view system notifications and "
               "analytics."))
    s.append(subsec("Application Software Layer"))
    s.append(p("The main software stack running on the Raspberry Pi. "
               "It encompasses the graphical user interface, core "
               "Sales Transaction (POS) Logic, integration of weight "
               "data, Pattern Recognition Module (MobileNetV2 + k-NN), "
               "Product Training Module, Reporting &amp; Analytics, "
               "and the User Account &amp; Security Module."))
    s.append(subsec("Local Database (Offline-First Storage)"))
    s.append(p("An on-device SQLite database (operated in WAL "
               "journal mode) that stores all critical data, including "
               "the Product Catalog, transaction records, sales "
               "history, and user accounts. Because the system "
               "operates offline-first, sales transactions are recorded "
               "locally in real time even when the network is "
               "unavailable."))
    s.append(subsec("Optional Cloud Database (Remote Storage)"))
    s.append(p("A remote, network-accessed database used for "
               "centralised reporting and cross-device data "
               "consolidation. A background sync worker pushes new "
               "transactions to the cloud endpoint with exponential "
               "backoff and retry; the cloud is not on the critical "
               "path of any sale."))
    s.append(subsec("Customer Display (7\" HDMI)"))
    s.append(p("An output device dedicated to customer viewing, "
               "displaying up-to-date transaction details such as "
               "real-time weight, product information, total amount "
               "due, and itemized prices during checkout."))
    s.append(subsec("Invoice Printing Module (USB)"))
    s.append(p("An output device for printing detailed invoices. It "
               "connects via USB and prints essential itemized sale "
               "details, weights, and final prices for customers. A "
               "retry queue ensures that receipts are not lost if the "
               "printer is temporarily unavailable."))
    s.append(subsec("Vendor Touchscreen Display (10\" Display)"))
    s.append(p("The interactive input/output device that serves as "
               "the main interface for the vendor. It allows users to "
               "input commands, manage transactions, access the "
               "Product Training Module, and view sales reports and "
               "analytics."))
    s.append(subsec("64 GB Micro SD Card"))
    s.append(p("A non-volatile storage medium for the operating "
               "system, application files, the SQLite database, "
               "system logs, and daily backups."))

    # Flowcharts (preserve original order with figure placeholders)
    s.append(figure_caption("Figure 2. Seller / Owner Login Process"))
    s.append(figure_placeholder(2, "Login flowchart: Launch login → "
                                "enter PIN → verify credentials → "
                                "valid? → assign role (Owner/Seller) → "
                                "load role-based UI → home dashboard.",
                                height=3.0 * inch))
    s.append(figure_caption("Figure 3. Auto-Recognize Selling Process"))
    s.append(figure_placeholder(3, "Auto Mode flowchart: Mode = Auto → "
                                "item placed on scale → weight stabilised "
                                "→ capture from 3 cameras → MobileNetV2 + "
                                "k-NN → product label → confidence "
                                "thresholds (strict/balanced) → if multiple "
                                "items detected, prompt to weigh "
                                "individually → map label to catalog → "
                                "display item, weight, unit price, line "
                                "total → add to cart → checkout & print.",
                                height=4.0 * inch))
    s.append(figure_caption("Figure 4. Manual Mode Selling Process"))
    s.append(figure_placeholder(4, "Manual Mode flowchart: Seller taps "
                                "Manual Mode → item placed → weight "
                                "stabilised → seller selects product from "
                                "catalog/search → fetch price/kg → "
                                "compute line total = weight × price/kg → "
                                "display & add to cart → checkout & print.",
                                height=4.0 * inch))
    s.append(figure_caption("Figure 5. Automated Price Inquiry Process"))
    s.append(figure_placeholder(5, "Price Inquiry flowchart: Open Inquiry "
                                "→ items on scale → stabilise → capture "
                                "from 3 cameras → recognise → retrieve "
                                "price/kg from catalog → display all "
                                "identified items and unit prices "
                                "(no total, no transaction).",
                                height=3.6 * inch))
    s.append(figure_caption("Figure 6. Product Training Process"))
    s.append(figure_placeholder(6, "Training flowchart: Owner login → "
                                "open Training → enter product name & "
                                "price → place item on scale → stabilise → "
                                "capture from 3 cameras → MobileNetV2 "
                                "feature extraction → save profile to "
                                "recognition_profiles.pkl + Product "
                                "Catalog → confirm → train another? → end.",
                                height=4.0 * inch))
    s.append(figure_caption("Figure 7. Daily Sales Report Generation Process"))
    s.append(figure_placeholder(7, "Reporting flowchart: Owner login → "
                                "open Reports → choose report type "
                                "(daily/weekly/custom) → choose date range "
                                "→ query local database (and cloud when "
                                "available) → aggregate totals and "
                                "fastest-moving items → display report.",
                                height=3.4 * inch))

    s.append(figure_caption("Figure 8. Schematic Diagram of the Digital "
                            "Weighing Scale (revised)"))
    s.append(figure_placeholder(8, "Revised schematic. Load cell wires "
                                "(red, black, white, blue, shield) connect "
                                "to the HX711 amplifier. The HX711 SCK "
                                "and DOUT lines connect to Arduino digital "
                                "pins D2 and D3 respectively. The Arduino "
                                "powers the HX711 from its 5V rail and "
                                "shares ground. The Arduino's USB-B port "
                                "connects to a USB-A port on the "
                                "Raspberry Pi 5. The 10\" touchscreen "
                                "connects to the Pi via DSI; the 7\" "
                                "customer display connects via HDMI; the "
                                "thermal printer and three USB webcams "
                                "use USB.",
                                height=4.5 * inch))
    s.append(p("<b>Design of the Digital Weighing Scale</b>"))
    s.append(figure_caption("Figure 9. Isometric View of the Digital "
                            "Weighing Scale"))
    s.append(figure_placeholder(9, "Isometric rendering of the assembled "
                                "unit (carry over from proposal manuscript).",
                                height=3.6 * inch))
    s.append(figure_caption("Figure 10. Front View of the Digital "
                            "Weighing Scale"))
    s.append(figure_placeholder(10, "Front-view rendering (carry over "
                                "from proposal manuscript).",
                                height=3.6 * inch))
    s.append(figure_caption("Figure 11. Back View of the Digital "
                            "Weighing Scale"))
    s.append(figure_placeholder(11, "Back-view rendering (carry over "
                                "from proposal manuscript).",
                                height=3.6 * inch))
    s.append(figure_caption("Figure 12. Dimensions of the Digital "
                            "Weighing Scale (cm)"))
    s.append(figure_placeholder(12, "Dimensioned rendering: 50 × 42 × "
                                "52.5 cm (carry over from proposal "
                                "manuscript).",
                                height=3.6 * inch))

    # Limitations (revised: offline-first)
    s.append(subsec("Limitations"))
    s.append(p(
        "<b>Restriction to Loose Produce Support.</b> The system is "
        "designed specifically for loose, unpackaged vegetables and "
        "fruits sold by weight and does not support pre-packaged or "
        "bagged produce."
    ))
    s.append(p(
        "<b>Cloud Connectivity for Reporting Only.</b> The system "
        "operates offline-first: sales transactions, product training, "
        "and price inquiries function fully without internet access "
        "because all critical data is stored locally in an SQLite "
        "database. Continuous internet connectivity is only required "
        "for cross-device cloud reporting; if connectivity is lost, "
        "sales continue to be recorded locally and are pushed to the "
        "cloud automatically when the network returns."
    ))
    s.append(p(
        "<b>Absence of Integrated Payment Processing.</b> The system "
        "calculates the total amount due but does not actively process "
        "payments. While it displays a static QR code (with an explicit "
        "GCash / QR button on checkout), the vendor must still manually "
        "verify on their personal phone that a digital payment was "
        "successfully received."
    ))
    s.append(p(
        "<b>Hardware Vulnerability to Environmental Conditions.</b> "
        "Environmental challenges in market settings such as dust, "
        "moisture, temperature fluctuations, and direct sunlight may "
        "affect hardware durability and camera image quality, and are "
        "beyond the proponents' direct control."
    ))
    s.append(p(
        "<b>Risk of Data Loss due to Power Interruption.</b> Power "
        "interruptions without backup solutions risk transaction "
        "disruption. Any transaction that is in progress at the moment "
        "of the outage will be lost, requiring the vendor to restart "
        "the sale; however, completed transactions are durable thanks "
        "to SQLite's WAL journaling."
    ))
    s.append(p(
        "<b>Limitation on Multilingual Support.</b> The user interface "
        "is designed in English only and currently lacks multilingual "
        "support."
    ))

    s.append(page_break())
    return s


# ===========================================================================
# CHAPTER 2 — REVIEW OF RELATED LITERATURE (verbatim, light synthesis edit)
# ===========================================================================

def chapter_2_rrl():
    s = []
    s.append(chapter("Chapter 2<br/>REVIEW OF RELATED LITERATURE,<br/>"
                     "STUDIES, AND SYSTEMS"))

    s.append(section("Foreign Literature"))
    s.append(subsec("Retail technology adaptation in traditional retailers: "
                    "A technology-to-performance chain perspective"))
    s.append(p(
        "According to Isharyani (2024), traditional retailers in "
        "emerging markets achieve better results when adopting "
        "simplified, locally appropriate POS systems instead of "
        "complex, all-encompassing enterprise solutions. Through a "
        "technology-to-performance chain analysis, the author shows "
        "that aligning the POS features, data collection, and "
        "workflows with staff skills and market environments results "
        "in more sustainable improvements in inventory tracking, "
        "sales reporting, and checkout speed. Isharyani's review "
        "reveals that many large-scale retail systems overlook the "
        "limitations and cultural practices of traditional shops, "
        "making a flexible, adaptive approach crucial."
    ))
    s.append(p(
        "The proponents used this literature to support their "
        "decision to focus on a POS and weighing scale solution that "
        "is directly responsive to the resource limitations, skills, "
        "and workflow of market vendors in the Philippines, rather "
        "than simply adapting a supermarket-style enterprise system."
    ))

    s.append(subsec("Integrating weighing equipment to processes"))
    s.append(p(
        "Adam Equipment (2020) details engineering best practices for "
        "linking electronic weighing equipment to business systems, "
        "emphasizing calibration, stable data transmission, and "
        "careful environmental consideration to maintain weighing "
        "accuracy in everyday use. The resource distinguishes among "
        "physical interfaces (e.g., RS-232, USB, Ethernet) and "
        "explains the challenges of integrating scales into "
        "transactional applications for both retail and distribution "
        "settings."
    ))
    s.append(p(
        "The proponents used this literature to guide their technical "
        "implementation of scale hardware within the POS, ensuring "
        "robust calibration, appropriate connectivity (USB serial via "
        "the Arduino intermediary), and minimised error as weighing "
        "data moves from scale to digital record and invoice."
    ))

    s.append(subsec("Vision-based automatic retail checkout systems"))
    s.append(p(
        "Bukhari et al. (2021) study the use of camera-driven "
        "identification with convolutional neural networks (CNNs) in "
        "retail checkout, offering an alternative to manual entry for "
        "speeding up item identification and reducing cashier "
        "workload. Their findings suggest that computer vision can "
        "reliably assist checkout processes when integrated with "
        "store POS workflows, improving operational efficiency for "
        "loose, non-barcoded products."
    ))
    s.append(p(
        "The proponents used this literature to support the "
        "integration of a camera module and automatic produce "
        "recognition, allowing the system to identify common loose "
        "items and apply the correct price-per-kilogram without "
        "extra taps, retaining vendor oversight where needed."
    ))

    s.append(section("Local Literature"))
    s.append(subsec("Microcontroller-Based Automated Weight Monitoring System"))
    s.append(p(
        "Villanueva et al. (2021) describe the development of a "
        "microcontroller-based automated weight monitoring system "
        "specifically designed for local applications in the "
        "Philippines. The system used a microcontroller as its main "
        "processor and incorporated sensors to provide real-time and "
        "precise measurements for weight monitoring. Their work "
        "demonstrated how integrating microcontroller technology "
        "enhances measurement accuracy, data logging, and "
        "automation in weighing processes for small-scale and "
        "commercial settings."
    ))
    s.append(p(
        "The proponents used this literature to justify using "
        "microcontroller integration — specifically, an Arduino sitting "
        "between the HX711 amplifier and the Raspberry Pi — for "
        "reliable weight capture, automation, and real-time data "
        "handling in the POS and inventory system for fresh-produce "
        "vendors."
    ))

    s.append(subsec("An IoT-Powered POS System with E-Commerce "
                    "Integration for Iloilo City Restaurants"))
    s.append(p(
        "Ilagan et al. (2024) developed and assessed a web-based "
        "IoT-powered Smart Restaurant POS system specifically "
        "designed for the Iloilo City restaurant industry. The system "
        "integrates inventory management, QR code ordering, and "
        "real-time data insights to address challenges common to "
        "traditional POS setups—such as data loss, human error, and "
        "operational inefficiencies. Feedback from Iloilo restaurants "
        "demonstrated that the solution was affordable, easily "
        "adopted, and significantly improved operational efficiency "
        "and business decision-making through its use of cloud "
        "computing, IoT devices, and Agile development methods."
    ))
    s.append(p(
        "The proponents used this literature to support the "
        "feasibility and transformative benefits of modern, "
        "cloud-enabled POS systems with integrated weighing and "
        "inventory for local small business environments."
    ))

    s.append(subsec("Barriers and Drivers in Adopting E-commerce "
                    "Among Philippine MSMEs"))
    s.append(p(
        "The DLSU Research Congress (2022) identifies that, even as "
        "small business owners are aware of potential benefits from "
        "POS systems and e-commerce (i.e., sales visibility, digital "
        "invoices, analytics), persistent barriers remain. Among "
        "these are the upfront cost of hardware, difficulty in "
        "finding relevant training, and—most crucially—a preference "
        "for simple interfaces due to time and personnel "
        "constraints. The Congress proceedings recommend phased "
        "implementations, ongoing training, and affordable solutions "
        "as key drivers of successful adoption."
    ))
    s.append(p(
        "The proponents used this local literature to shape their "
        "deployment strategy, emphasizing a system that is quick to "
        "learn, affordable to install, and easy to operate, with "
        "training modules and documentation for vendors who are new "
        "to digital tools."
    ))

    s.append(section("Foreign Studies"))
    s.append(subsec("Research on Fresh Produce Sales Optimization "
                    "Based on New Retail Context"))
    s.append(p(
        "Wei et al. (2022) analyzed fresh produce sales across three "
        "major retail channels—supermarkets, online e-commerce, and "
        "traditional vegetable markets—examining operational "
        "challenges specific to fresh produce. The research "
        "identified critical optimization methods including customer "
        "consumption analysis, supply chain logistics improvement, "
        "and enhanced shopping experience design. Key findings "
        "revealed that fresh supermarkets leveraging integrated "
        "warehousing, logistics, and Internet applications "
        "significantly improved inventory management and supply "
        "optimization. The study highlighted that modern fresh "
        "produce retail requires integrated systems combining IoT "
        "applications, supply chain coordination, and data-driven "
        "consumer insights to address the perishability and "
        "variability challenges inherent in fresh food sales."
    ))
    s.append(p(
        "The proponents used this literature to validate the "
        "importance of supply-chain integration, real-time inventory "
        "tracking, and customer-centric design in their POS system "
        "for fresh produce markets."
    ))

    s.append(subsec("The Financial Impact of Manual Inventory Record Errors"))
    s.append(p(
        "According to Wynn (2021), the use of manual inventory "
        "management systems creates significant inefficiencies in "
        "small private companies, resulting in excess waste and "
        "increased labor costs. The dissertation documented how "
        "handwritten records, paper-based transaction logs, and "
        "manual calculations harm operational efficiency and "
        "financial accuracy. Wynn's research demonstrated that "
        "manual record-keeping leads to data entry errors, "
        "difficulty in tracking inventory levels, and challenges in "
        "generating accurate financial reports. The study emphasized "
        "that small businesses without automated systems experience "
        "higher error rates in sales tracking and inventory "
        "valuation, directly impacting profitability and "
        "decision-making capabilities."
    ))
    s.append(p(
        "The proponents used this study to establish the empirical "
        "evidence for the consequences of non-digitized "
        "record-keeping systems, which is the exact problem "
        "identified in traditional fresh-produce markets."
    ))

    s.append(subsec("The Effect of Weights and Measurements Usage in "
                    "Traditional Markets"))
    s.append(p(
        "According to Kirumirah et al. (2024), this study "
        "investigated the accuracy and trust issues surrounding "
        "weighing and measurement practices in traditional market "
        "settings. The research examined how manual weighing without "
        "integrated pricing and invoice systems affects "
        "vendor-customer relationships and transaction "
        "transparency. The study documented that discrepancies in "
        "weight measurements and pricing calculations lead to "
        "customer mistrust and disputes, particularly in markets "
        "where vendors manually calculate prices after weighing. "
        "Findings revealed that transparent, automated weighing and "
        "pricing systems significantly improve customer confidence "
        "and reduce transaction-related conflicts."
    ))
    s.append(p(
        "The proponents used this study to support the integration "
        "of customer-facing displays in their system design, "
        "ensuring that both vendors and customers can view real-time "
        "weight and price information simultaneously."
    ))

    s.append(section("Local Studies"))
    s.append(subsec("The Public Wet Market System of Iloilo City, "
                    "Philippines"))
    s.append(p(
        "According to Carmen et al. (2020), wet markets in Iloilo "
        "City remain heavily reliant on manual record-keeping, "
        "informal bookkeeping, and non-digitized weighing and "
        "pricing tools. The study notes that 94% of stallholders use "
        "manual ledgers and only 3% have introduced any form of "
        "digital equipment such as cash registers. Carmen et al. "
        "attribute low technology adoption to both financial "
        "limitations and a lack of targeted, user-friendly systems. "
        "The paper highlights how such inefficiencies contribute to "
        "slow transaction times, mistakes, and poor sales reporting."
    ))
    s.append(p(
        "The proponents used this literature to validate the need "
        "for a digital system specifically adapted to the real "
        "working conditions of local market vendors."
    ))

    s.append(subsec("Challenges and Perception on the Adoption of "
                    "Point-of-Sale Systems Among Micro and Small "
                    "Enterprises in Tacurong City, Sultan Kudarat"))
    s.append(p(
        "According to Moreno et al. (2023), MSME owners widely "
        "acknowledge that POS systems can improve accuracy, "
        "record-keeping, and managerial visibility, yet adoption "
        "remains constrained by upfront costs, limited technical "
        "knowledge, and perceived complexity of setup and use. The "
        "authors document that while interest in automated invoices "
        "and sales logs is high, many businesses hesitate without "
        "accessible training, trustworthy local support, and a clear "
        "path to recover investment through faster transactions and "
        "better control. The study recommends low-cost, simplified "
        "POS solutions aligned to micro-retail workflows with "
        "staged onboarding, hands-on training, and localized "
        "after-sales assistance to raise adoption likelihood."
    ))
    s.append(p(
        "The proponents used this study to keep system minimal, "
        "interfaces intuitive, and training embedded in the rollout, "
        "pairing a basic vendor manual with quick-start flows so "
        "market sellers can adopt the system without specialized IT "
        "support."
    ))

    s.append(subsec("Web-Based Inventory Management System for Small "
                    "Business Enterprise in Pagadian City"))
    s.append(p(
        "Tanaman et al. (2023) developed a web-based inventory "
        "management system for a small business enterprise with "
        "multiple branches and a mobile store operating in Pagadian "
        "City, Zamboanga del Sur, Philippines. The system addressed "
        "significant operational challenges including data "
        "inaccuracy from paper-based manual recording and process "
        "inefficiency in inventory distribution. The web-based "
        "solution enabled electronic data recording and processing "
        "across four branches and a mobile store, with automated "
        "report generation replacing manual approaches."
    ))
    s.append(p(
        "The proponents used this literature as it identifies the "
        "same core challenges found in fresh-produce markets and "
        "supported the offline-first plus optional cloud-sync design "
        "actually adopted in the implementation."
    ))

    s.append(section("Synthesis"))
    s.append(p(
        "The reviewed literature and studies collectively highlight "
        "the critical need for digital transformation in traditional "
        "retail sectors, specifically within fresh produce markets. "
        "A recurring theme across both foreign and local studies is "
        "the inefficiency of manual record-keeping. Research by "
        "Carmen et al. (2020) and Wynn (2021) establishes that "
        "reliance on manual ledgers and calculations leads to "
        "significant data errors, slow transaction times, and "
        "financial inaccuracies."
    ))
    s.append(p(
        "Furthermore, the literature supports the technical "
        "feasibility of the implemented solution. Villanueva et al. "
        "(2021) directly motivates the Arduino-mediated weighing "
        "stack used in this work; the deterministic timing of a "
        "dedicated microcontroller resolves the real-time "
        "limitations of reading the HX711 directly from a "
        "Linux-based single-board computer. Ilagan et al. (2024) "
        "and Bukhari et al. (2021) provide a strong foundation for "
        "the integration of cloud reporting and camera-based "
        "recognition."
    ))
    s.append(p(
        "However, a critical gap exists in the current landscape. "
        "Isharyani (2024) and the DLSU Research Congress (2022) "
        "emphasize that complex, supermarket-style solutions often "
        "fail in small markets due to high costs and steep learning "
        "curves. Local vendors require simplified, affordable "
        "interfaces that match their workflow limitations (Moreno "
        "et al., 2023); Tanaman et al. (2023) further demonstrates "
        "that resilient, locally hosted systems significantly "
        "improve operational efficiency for distributed retail "
        "units — directly motivating the offline-first SQLite "
        "design adopted in this study."
    ))
    s.append(p(
        "Therefore, the implemented \"Inventory System and POS with "
        "Smart Weighing Scale\" fills this specific gap. It "
        "synthesizes the accuracy of digital weighing (Adam "
        "Equipment, 2020), the deterministic timing of microcontroller "
        "integration (Villanueva et al., 2021), and the efficiency "
        "of vision-based recognition (Bukhari et al., 2021) into a "
        "simplified, locally appropriate platform (Moreno et al., "
        "2023) that addresses the unique perishability and "
        "variability challenges of fresh produce retail (Wei et al., "
        "2022). By combining these technologies into a single, "
        "user-friendly unit, the proponents replaced manual logbooks "
        "with automated, transparent, and data-driven sales "
        "tracking."
    ))
    s.append(page_break())
    return s


# ===========================================================================
# CHAPTER 3 — METHODOLOGY (revised + new subsections)
# ===========================================================================

def chapter_3_methodology():
    s = []
    s.append(chapter("Chapter 3<br/>METHODOLOGY"))

    # 3.1 Engineering Methodology
    s.append(section("3.1 Engineering Methodology"))
    s.append(figure_caption("Figure 13. Engineering Design Process Model"))
    s.append(figure_placeholder(13, "Engineering Design Process diagram "
                                "(Ask, Research, Imagine, Plan, Create, "
                                "Test, Improve) — carry over from the "
                                "proposal manuscript.",
                                height=3.4 * inch))
    s.append(p(
        "The engineering design process is a systematic approach "
        "utilized by the proponents to address real-world challenges "
        "and deliver effective solutions. This methodology ensured "
        "that all critical aspects of a system were considered, "
        "refined, and validated to meet end-user requirements. By "
        "following the engineering design process, the development "
        "team for the POS system with integrated smart weighing scale "
        "was able to design, implement, and enhance a platform that "
        "streamlines weighing and sales transactions for fresh "
        "produce market vendors. This structured process supported "
        "the creation of a reliable and efficient system tailored to "
        "the operational needs and constraints of fresh produce "
        "retail settings."
    ))

    s.append(subsec("Ask: Identify the Need &amp; Constraints"))
    s.append(p(
        "The proponents gathered input to understand current "
        "weighing and sales workflows. The team gathered input "
        "regarding pain points, transaction bottlenecks, and "
        "recurrent problems confirmed by interviews, such as manual "
        "calculation errors, slow multi-item totaling using "
        "calculators, and time-consuming handwritten sales tracking "
        "in notebooks. The insights helped define the core needs: "
        "automated multi-item total computation, automatic invoice "
        "printing, and digital sales reporting."
    ))
    s.append(subsec("Research the Problem"))
    s.append(p(
        "The proponents researched existing POS systems, weighing "
        "technologies, and pattern recognition systems and "
        "multi-camera data acquisition techniques applicable to "
        "fresh produce markets. Sources included product datasheets, "
        "academic studies, and vendor testimonials. This research "
        "phase enabled the developers to analyze available weighing "
        "modules, compare hardware/software architectures, and "
        "evaluate requirements for robust, affordable transaction "
        "systems suitable for fresh produce retail environments."
    ))
    s.append(subsec("Imagine: Develop Possible Solutions"))
    s.append(p(
        "Multiple system concepts were brainstormed and mapped, "
        "considering trade-offs among cost, reliability, "
        "flexibility, and user familiarity. The proponents explored "
        "different models for integrating load cells, touchscreen "
        "displays, and invoice printing mechanisms. Design options "
        "were assessed for their ability to satisfy vendor needs and "
        "comply with budgetary limitations."
    ))
    s.append(subsec("Plan: Select a Promising Solution"))
    s.append(p(
        "Detailed system specifications, workflow diagrams, and "
        "development milestones were laid out. The proponents chose "
        "a solution based on a Raspberry Pi 5 platform, combining "
        "HX711-based digital weighing with an Arduino microcontroller "
        "as a deterministic intermediary, local pattern recognition "
        "using three USB cameras with MobileNetV2 + k-NN, dual "
        "displays for vendor and customer, and USB invoice printing. "
        "The planning process established hardware choices, software "
        "stack (including the offline-first SQLite database with "
        "optional cloud sync), and calibration plans, along with "
        "resource schedules for prototype construction and testing."
    ))
    s.append(subsec("Create: Build a Prototype"))
    s.append(p(
        "A working prototype was engineered using the selected "
        "hardware: load cell, HX711 amplifier, Arduino microcontroller, "
        "Raspberry Pi 5, three USB webcams, touchscreen interface, and "
        "peripherals assembled and programmed as a cohesive POS unit. "
        "The proponents implemented measurement, product selection, "
        "transaction processing, and invoice generation features, "
        "while applying best practices in modular coding and system "
        "integration."
    ))
    s.append(subsec("Test and Evaluate Prototype"))
    s.append(p(
        "Extensive field-testing of the system prototype was carried "
        "out in live market settings. Functional tests verified "
        "accurate weighing, correct price computation, smooth "
        "transaction logging, and reliable printing. Feedback from "
        "real vendors was collected to refine usability, optimize "
        "response times, and validate system stability and data "
        "integrity. Specific test categories — recognition accuracy, "
        "weighing accuracy, transaction speed, reliability/recovery, "
        "and ISO/IEC 25010 usability — are reported in Chapter 4."
    ))
    s.append(subsec("Improve: Redesign as Needed"))
    s.append(p(
        "Based on test results and user feedback, adjustments were "
        "made to the hardware enclosures and touchscreen interface "
        "layouts. Calibration routines and error handling were "
        "strengthened, the analytics module was refined, and overall "
        "reliability and database data integrity were enhanced. A "
        "Manual Post-Sale Training mode was introduced as a direct "
        "outcome of this iteration, enabling the seller to capture "
        "additional reference frames during a live transaction when "
        "recognition confidence was low. These iterative improvements "
        "ensured the system met stakeholders' needs and industry "
        "standards."
    ))

    # 3.2 Hardware/Software (revised)
    s.append(section("3.2 Hardware and Software"))
    s.append(subsec("Hardware"))

    s.append(p("<b>Raspberry Pi 5.</b>"))
    s.append(figure_caption("Figure 14. Raspberry Pi 5"))
    s.append(figure_placeholder(14, "Photograph of the Raspberry Pi 5 "
                                "single-board computer.",
                                height=2.4 * inch))
    s.append(p(
        "The Raspberry Pi 5 is a compact, energy-efficient "
        "single-board computer that serves as the central controller "
        "of the POS system. It runs the operating system, application "
        "logic, and user interface while managing communication with "
        "connected peripherals. Featuring multiple USB ports and GPIO "
        "pins, plus improved CPU and I/O bandwidth over the "
        "Raspberry Pi 4, it enables seamless integration with the "
        "Arduino-mediated weighing scale, three USB webcams, invoice "
        "printer, touchscreen displays, and other modules necessary "
        "for market transactions."
    ))

    s.append(p("<b>30 kg Digital Weighing Scale with Load Cell and "
               "HX711 Module.</b>"))
    s.append(figure_caption("Figure 15. 30 kg Digital Weighing Scale with "
                            "Load Cell and HX711 Module"))
    s.append(figure_placeholder(15, "Photograph of the 30 kg load-cell "
                                "sensor and the HX711 amplifier breakout "
                                "board.",
                                height=2.2 * inch))
    s.append(p(
        "The primary weighing device consists of a 30 kg capacity "
        "digital scale equipped with a load-cell sensor and an HX711 "
        "amplifier module. The load cell converts the weight of "
        "produce into an analog electrical signal. The HX711 "
        "amplifier digitizes this analog signal. In this "
        "implementation the HX711 is read by an Arduino microcontroller "
        "(see Figure 16), which forwards calibrated weight values to "
        "the Raspberry Pi 5 over USB serial."
    ))

    s.append(p("<b>Arduino Uno (microcontroller layer).</b>"))
    s.append(figure_caption("Figure 16. Arduino Uno (microcontroller "
                            "layer)"))
    s.append(figure_placeholder(16, "Photograph of an Arduino Uno board.",
                                height=2.0 * inch))
    s.append(p(
        "An Arduino Uno (or Nano-class equivalent) sits between the "
        "HX711 amplifier and the Raspberry Pi. The Arduino runs a "
        "C++ firmware (SmartScale_Arduino.ino) that bit-bangs the "
        "HX711 SCK and DOUT lines on digital pins D2 and D3, applies "
        "the calibration factor, and streams weight values over USB "
        "serial at 9600 baud. This decouples weight measurement from "
        "the non-real-time Raspberry Pi OS scheduler. Calibration is "
        "performed using a separate Calibration_Sketch.ino routine "
        "that prints the calibration factor to the Arduino IDE serial "
        "monitor."
    ))

    s.append(p("<b>10-inch Capacitive Touchscreen Display.</b>"))
    s.append(figure_caption("Figure 17. 10-inch Capacitive Touchscreen "
                            "Display"))
    s.append(figure_placeholder(17, "Photograph of a 10.1-inch capacitive "
                                "touchscreen display.",
                                height=2.0 * inch))
    s.append(p(
        "The 10-inch capacitive touchscreen serves as the main "
        "vendor interface. Connected to the Raspberry Pi via the "
        "Display Serial Interface (DSI), it allows direct finger "
        "input for intuitive product selection, transaction "
        "management, and system configuration. The touchscreen "
        "enhances user experience by supporting fast, "
        "error-minimized operation. A custom on-screen virtual "
        "keyboard widget supports PIN entry and product-name input "
        "in the absence of a physical keyboard."
    ))

    s.append(p("<b>58 mm USB Thermal Invoice Printer.</b>"))
    s.append(figure_caption("Figure 18. 58 mm USB Thermal Invoice Printer"))
    s.append(figure_placeholder(18, "Photograph of a 58 mm thermal "
                                "receipt printer.",
                                height=2.0 * inch))
    s.append(p(
        "A USB-connected thermal printer is used for rapid printing "
        "of legible customer invoices and transaction documentation. "
        "It employs thermal paper, requiring minimal maintenance, "
        "and supports efficient checkout processes critical in busy "
        "market settings. A retry queue with exponential backoff "
        "ensures that receipts are not lost when the printer is "
        "temporarily unavailable."
    ))

    s.append(p("<b>7-inch HDMI Customer-Facing Display.</b>"))
    s.append(figure_caption("Figure 19. 7-inch HDMI Customer-Facing "
                            "Display"))
    s.append(figure_placeholder(19, "Photograph of a 7-inch HDMI "
                                "customer-facing display.",
                                height=2.0 * inch))
    s.append(p(
        "This secondary display presents ongoing transaction details "
        "such as product names, weights, prices, and running totals "
        "in real time to customers. Connectivity is via HDMI. The "
        "display fosters transparency and builds trust between "
        "vendors and buyers during the checkout process. It also "
        "displays the static GCash QR code during the payment phase."
    ))

    s.append(p("<b>64 GB Class 10 Micro SD Card.</b>"))
    s.append(figure_caption("Figure 20. 64 GB Class 10 Micro SD Card"))
    s.append(figure_placeholder(20, "Photograph of a 64 GB Class 10 "
                                "microSD card.",
                                height=1.6 * inch))
    s.append(p(
        "The MicroSD card serves as primary storage for the "
        "Raspberry Pi, housing the operating system, application "
        "files, the SQLite database, and system logs. A Class 10 "
        "card ensures fast read/write performance suitable for "
        "continuous POS operation."
    ))

    s.append(p("<b>5V 3A USB-C Power Supply.</b>"))
    s.append(figure_caption("Figure 21. 5V 3A USB-C Power Supply"))
    s.append(figure_placeholder(21, "Photograph of a 5V 3A USB-C power "
                                "supply.",
                                height=1.6 * inch))
    s.append(p(
        "A stable 5V 3A power supply provides sufficient current to "
        "the Raspberry Pi 5 and connected peripherals, ensuring "
        "reliable and uninterrupted operation, especially critical "
        "during peak market activities."
    ))

    s.append(p("<b>USB Webcams (3 units).</b>"))
    s.append(figure_caption("Figure 22. USB Webcams (3 units)"))
    s.append(figure_placeholder(22, "Photograph of the three USB webcams "
                                "used for the multi-camera recognition "
                                "system.",
                                height=2.0 * inch))
    s.append(p(
        "Three generic 1080p USB webcams are mounted on the scale "
        "stand to capture comprehensive multi-angle visual data of "
        "items placed on the platter. The cameras are discovered "
        "through the V4L2 stack and are ordered by stable "
        "/dev/v4l/by-id/* paths, ensuring the same physical camera "
        "occupies the same logical position every boot. MJPEG "
        "hardware compression is enabled to reduce CPU load. USB "
        "webcams were chosen over CSI Pi-Camera modules to support "
        "three simultaneous cameras (the Raspberry Pi has only one "
        "to two CSI ports), and to allow field replacement without "
        "disassembly."
    ))

    s.append(p("<b>Additional Peripherals.</b>"))
    s.append(figure_caption("Figure 23. Additional Peripherals"))
    s.append(figure_placeholder(23, "Photograph of HDMI cables, USB "
                                "cables, GPIO jumper wires, and "
                                "rugged enclosures.",
                                height=1.8 * inch))
    s.append(p(
        "Standard connective and protective accessories include "
        "HDMI cables, USB cables, GPIO jumper wires, and rugged "
        "enclosures. These components secure hardware connections "
        "and shield devices from environmental factors like dust and "
        "moisture common in fresh produce market conditions."
    ))

    s.append(subsec("Software"))
    s.append(p("<b>Raspberry Pi OS.</b>"))
    s.append(figure_caption("Figure 24. Raspberry Pi OS"))
    s.append(figure_placeholder(24, "Screenshot of the Raspberry Pi OS "
                                "imager / desktop.",
                                height=1.8 * inch))
    s.append(p(
        "A Debian-based Linux distribution tailored for Raspberry Pi "
        "hardware. It provides essential system drivers, stable "
        "background services, and the platform for running the POS "
        "application and supporting all connected devices."
    ))

    s.append(p("<b>Python 3.9+.</b>"))
    s.append(figure_caption("Figure 25. Python 3.9+"))
    s.append(figure_placeholder(25, "Python 3 logo / interpreter screen.",
                                height=1.8 * inch))
    s.append(p(
        "The primary programming language for the POS software, "
        "selected for its readable syntax, rapid prototyping, and "
        "comprehensive libraries supporting database management, "
        "peripheral integration (e.g., serial, printers), and "
        "hardware control."
    ))

    s.append(p("<b>Tkinter GUI Framework.</b>"))
    s.append(figure_caption("Figure 26. Tkinter GUI Framework"))
    s.append(figure_placeholder(26, "Tkinter / Tcl-Tk documentation "
                                "screenshot.",
                                height=1.8 * inch))
    s.append(p(
        "The built-in Python library for constructing the vendor "
        "touchscreen interface. Tkinter supports touch-friendly, "
        "responsive layouts and interactive input controls optimized "
        "for quick product selection and transaction management. A "
        "custom on-screen virtual-keyboard widget is layered on top "
        "of Tkinter to support PIN and text entry without a "
        "physical keyboard."
    ))

    s.append(p("<b>Bogdan Necula's HX711 Arduino Library.</b>"))
    s.append(figure_caption("Figure 27. Bogdan Necula's HX711 Arduino "
                            "Library"))
    s.append(figure_placeholder(27, "GitHub repository screenshot of the "
                                "bogde/HX711 Arduino library.",
                                height=1.8 * inch))
    s.append(p(
        "A specialized C++ library used by the Arduino sketch for "
        "interfacing with the HX711 analog-to-digital converter. It "
        "enables accurate calibration and stable real-time weight "
        "reading. On the Raspberry Pi side, the corresponding "
        "Python-side dependency is pyserial (no Python HX711 library "
        "is required because the Pi no longer talks to the HX711 "
        "directly)."
    ))

    s.append(p("<b>MobileNetV2 + scikit-learn k-NN.</b>"))
    s.append(p(
        "The recognition pipeline uses a MobileNetV2 transfer-"
        "learning feature extractor (loaded from "
        "tensorflow.keras.applications, with ImageNet pretrained "
        "weights) to convert each captured frame into a fixed-length "
        "feature vector, followed by a scikit-learn "
        "KNeighborsClassifier (k=3, distance-weighted) that matches "
        "the vector against profiles persisted in "
        "recognition_profiles.pkl. Two operator-tunable recognition "
        "profiles — strict and balanced — are exposed via "
        "configuration variables governing thresholds for "
        "confidence, vote count, lock-hold time, and weight-"
        "transition windows."
    ))

    s.append(p("<b>SQLite (offline-first persistence).</b>"))
    s.append(p(
        "Persistence is provided by an on-device SQLite database "
        "(data/smart_pos.db) opened in WAL journal mode for "
        "concurrent reads. A separate cloud-sync worker batches new "
        "transactions and pushes them to a configurable cloud "
        "endpoint (e.g., Supabase) when the network is reachable, "
        "with exponential backoff and jitter on retry. Cloud sync is "
        "opt-in via SMARTPOS_CLOUD_SYNC_ENABLED."
    ))

    s.append(p("<b>CUPS (Common Unix Printing System).</b>"))
    s.append(figure_caption("Figure 28. CUPS (Common Unix Printing "
                            "System)"))
    s.append(figure_placeholder(28, "CUPS logo or admin interface.",
                                height=1.6 * inch))
    s.append(p(
        "Manages the thermal printer, handling print jobs, "
        "formatting, queue management, and device communication. A "
        "Python-side retry queue layered on top of CUPS ensures "
        "reliable invoice generation even under intermittent "
        "printer disconnections."
    ))

    s.append(p("<b>Matplotlib / Plotly.</b>"))
    s.append(figure_caption("Figure 29. Matplotlib / Plotly"))
    s.append(figure_placeholder(29, "Matplotlib and Plotly logos.",
                                height=1.6 * inch))
    s.append(p(
        "Provides data visualization tools for the analytics "
        "dashboard, enabling clear displays of daily sales summaries, "
        "product popularity, and trend graphs to guide business "
        "decisions through intuitive visuals."
    ))

    s.append(p("<b>Development Tools (Git, pip, VS Code, Arduino IDE).</b>"))
    s.append(figure_caption("Figure 30. Development Tools (Git, pip, "
                            "VS Code, Arduino IDE)"))
    s.append(figure_placeholder(30, "Logos of Git, pip, VS Code, and "
                                "Arduino IDE.",
                                height=1.6 * inch))
    s.append(p(
        "Facilitate collaborative coding, dependency tracking, code "
        "review, and efficient debugging throughout the POS "
        "system's development lifecycle. The Arduino IDE is used to "
        "compile and upload the firmware "
        "(SmartScale_Arduino.ino, Calibration_Sketch.ino)."
    ))

    # 3.3 Test Plan and Test Cases (NEW)
    s.append(section("3.3 Test Plan and Test Cases"))
    s.append(p(
        "The proponents executed a formal test plan during the Test "
        "and Evaluate phase of the engineering design process. The "
        "plan covers five categories of tests, each tied to one or "
        "more Specific Objectives:"
    ))
    s.append(bullet("<b>Recognition accuracy tests</b> — per-class "
                    "trials over a curated test set; objective #2."))
    s.append(bullet("<b>Weighing accuracy and stability tests</b> — "
                    "certified reference weights across the load "
                    "range plus a repeatability test; objective #1."))
    s.append(bullet("<b>Transaction speed tests</b> — multi-item sales "
                    "timed against a manual baseline; speaks to the "
                    "Background of the Problem."))
    s.append(bullet("<b>Reliability and recovery tests</b> — Wi-Fi "
                    "disconnect, printer disconnect, continuous run, "
                    "and power-cycle scenarios; supports objectives "
                    "#4, #6 and the offline-first design."))
    s.append(bullet("<b>Usability tests</b> — vendor field trials with "
                    "a Likert-scale survey and an ISO/IEC 25010 "
                    "checklist; supports objectives #4–#7."))
    s.append(p(
        "The full Test Plan and Test Cases — with expected vs. "
        "actual results, pass/fail status, and screenshots — is "
        "documented in <b>Appendix G</b>. Quantitative results are "
        "presented in Chapter 4."
    ))

    # 3.4 Evaluation Instruments (NEW)
    s.append(section("3.4 Evaluation Instruments"))
    s.append(p(
        "Two written instruments were administered to vendor "
        "respondents: (a) a <b>Vendor Usability Survey</b> (Likert 1–5) "
        "covering ease of learning, ease of use, perceived speed, "
        "perceived accuracy, and trust in the displayed totals; and "
        "(b) an <b>ISO/IEC 25010 Software Quality Checklist</b> "
        "covering Functional Suitability, Performance Efficiency, "
        "Compatibility, Usability, Reliability, Security, "
        "Maintainability, and Portability. Both instruments were "
        "administered after a hands-on session in which each "
        "respondent completed at least one full sale, one price "
        "inquiry, and one product training cycle. Blank instruments "
        "are reproduced in <b>Appendix D</b> (Vendor Usability "
        "Survey) and <b>Appendix E</b> (ISO/IEC 25010 Checklist); "
        "raw responses are tabulated in <b>Appendix F</b>."
    ))

    # 3.5 Respondents (NEW)
    s.append(section("3.5 Respondents"))
    s.append(p(
        "[PLACEHOLDER: Total number] fresh-produce vendors based in "
        "Balayan, Batangas participated in the field-test phase. "
        "All respondents are sole proprietors or stallholders who "
        "currently use a manual digital weighing scale and a "
        "handwritten logbook; all sell loose, unpackaged vegetables "
        "and fruits sold by weight. The five vendors who took part "
        "in the requirements interview phase (Mrs. Lorna Abellera, "
        "Mrs. Racquel Amo, Mr. Noel Bilog, Mrs. Grace Dador, and "
        "Mrs. Lorelyn Jolongbayan) were invited first; "
        "[PLACEHOLDER: number of] additional vendors were recruited "
        "through referral. Inclusion criteria: at least one year of "
        "active stall operation, willingness to use the prototype "
        "for at least [PLACEHOLDER: duration], and informed consent "
        "(see <b>Appendix C</b>). No personally identifying "
        "information was collected beyond stall name and consent "
        "signature."
    ))

    # 3.6 Statistical Treatment (NEW)
    s.append(section("3.6 Statistical Treatment of Data"))
    s.append(p(
        "Quantitative data from the Vendor Usability Survey and the "
        "ISO/IEC 25010 checklist were treated using <b>frequency "
        "counts</b>, <b>percentage distributions</b>, and the "
        "<b>weighted arithmetic mean</b>. The weighted mean for each "
        "Likert item was computed as:"
    ))
    s.append(p("<i>WM = (Σ f<sub>i</sub> × w<sub>i</sub>) / N</i>", BODY_CENTER))
    s.append(p(
        "where <i>f<sub>i</sub></i> is the frequency of responses "
        "for option <i>i</i>, <i>w<sub>i</sub></i> is the weight (1 "
        "to 5), and <i>N</i> is the total number of responses for "
        "that item. The resulting weighted means are interpreted "
        "verbally using the scale presented in Table 8 of Chapter 4 "
        "(4.21–5.00 = Excellent, 3.41–4.20 = Very Satisfactory, "
        "2.61–3.40 = Satisfactory, 1.81–2.60 = Fair, 1.00–1.80 = "
        "Poor)."
    ))
    s.append(p(
        "For recognition accuracy, weighing accuracy, and transaction "
        "time, the proponents reported <b>mean</b>, <b>standard "
        "deviation</b>, and where applicable <b>percentage "
        "improvement</b> against the manual baseline. Recognition "
        "performance is also visualised as a <b>confusion matrix</b> "
        "(Figure 44)."
    ))

    # 3.7 Ethical Considerations (NEW)
    s.append(section("3.7 Ethical Considerations"))
    s.append(p(
        "The proponents observed the following ethical safeguards "
        "throughout requirement interviews and field testing:"
    ))
    s.append(bullet("<b>Voluntary participation.</b> Respondents were "
                    "informed that participation was voluntary and "
                    "that they could withdraw at any time without "
                    "consequence."))
    s.append(bullet("<b>Informed consent.</b> Each respondent signed a "
                    "Letter of Consent / Privacy Notice (<b>Appendix "
                    "C</b>) before any interview or field test "
                    "session."))
    s.append(bullet("<b>Confidentiality.</b> Stall names appear in the "
                    "Letter to the Beneficiaries (<b>Appendix A</b>) "
                    "and the Transcript of Interview (<b>Appendix "
                    "B</b>) only with the explicit written consent of "
                    "each beneficiary; raw evaluation responses "
                    "(<b>Appendix F</b>) are anonymised."))
    s.append(bullet("<b>Secure data handling.</b> Recorded sales "
                    "transactions captured during field tests were "
                    "stored locally in the test unit and were not "
                    "transmitted to any cloud service that the vendor "
                    "did not control."))
    s.append(bullet("<b>No commercial use.</b> All data collected was "
                    "used solely for academic evaluation and the "
                    "preparation of this thesis."))

    # 3.8 Calendar of Activities (verbatim)
    s.append(section("3.8 Calendar of Activities"))
    s.append(p(
        "The project began with gathering requirements and "
        "conducting interviews with fresh produce vendors to "
        "identify current problems and user needs. This step aimed "
        "for a clear understanding of the challenges faced by "
        "vendors, such as manual price calculations and the "
        "difficulties of record keeping. The proponents, thesis "
        "adviser, and target vendors worked together, making use of "
        "interview forms as their main resource."
    ))
    s.append(p(
        "Next, the proponents performed research and a review of "
        "related literature and existing technologies to guide the "
        "design decisions. They studied academic papers, product "
        "datasheets, and market reports, relying on access to "
        "academic databases, libraries, and online research "
        "materials throughout this phase."
    ))
    s.append(p(
        "Following the literature review, system design and planning "
        "took place. With guidance from the adviser, the proponents "
        "drafted the system architecture, workflow diagrams, and "
        "selected suitable hardware components — including the "
        "Raspberry Pi, Arduino, digital weighing scales, USB "
        "webcams, thermal printers, and displays. This stage "
        "clarified the project's scope, expected features, and "
        "timeline for development."
    ))
    s.append(p(
        "The creation phase then involved building the prototype "
        "system by integrating the weighing scale, touchscreen "
        "interface, invoice printer, and all necessary software "
        "modules. Both software development and hardware assembly "
        "activities were conducted, using development tools, "
        "programming environments, and various hardware devices."
    ))
    s.append(p(
        "Testing and evaluation were performed through field trials "
        "in real market settings with selected vendors. The main "
        "goal was to validate the system's accuracy, usability, and "
        "transaction speed, while also gathering vendor feedback "
        "for improvements. Required resources included the prototype "
        "unit, access to market sites, and feedback forms."
    ))
    s.append(p(
        "Based on the field evaluation, the proponents refined and "
        "redesigned the system to resolve identified issues. This "
        "step involved software debugging, hardware adjustments, "
        "and user-interface enhancements aimed at increasing "
        "stability and vendor satisfaction. The most notable "
        "iteration introduced a Manual Post-Sale Training mode, "
        "allowing the seller to capture additional reference frames "
        "during a live transaction when recognition confidence was "
        "low."
    ))
    s.append(p(
        "Finally, the documentation and thesis writing phase "
        "compiled all findings, system descriptions, and results "
        "into a formal manuscript. The proponents prepared the "
        "final draft with proper formatting and citation standards, "
        "using word-processing software and integrating their "
        "adviser's feedback throughout the process."
    ))
    s.append(p(
        "Throughout the project, regular meetings with the thesis "
        "adviser and coordinator were maintained to track progress "
        "and ensure quality. Resources such as communication tools, "
        "meeting venues, and administrative support were essential "
        "for coordination and timely completion. The full planned "
        "vs. actual Calendar of Activities is presented in "
        "<b>Appendix N</b>."
    ))

    # 3.9 Budgetary Estimate (revised)
    s.append(section("3.9 Budgetary Estimate"))
    s.append(p(
        "Table 1 presents the revised final Bill of Materials. "
        "Compared to the proposal-stage estimate, three line items "
        "have been adjusted: the Raspberry Pi 4 Model B was upgraded "
        "to the Raspberry Pi 5 (for CPU and USB-bandwidth headroom); "
        "an Arduino Uno was added to the BoM as the deterministic "
        "intermediary between the HX711 and the Pi; and the three "
        "Raspberry Pi Camera V2 modules were replaced by three "
        "generic USB webcams (because a stock Raspberry Pi cannot "
        "drive three CSI cameras simultaneously, and USB webcams are "
        "cheaper and field-replaceable)."
    ))
    s.append(table_caption("Table 1. Final Bill of Materials"))
    rows = [
        ["Quantity", "Specifics", "Approximate Cost"],
        ["1", "Raspberry Pi 5 (4–8 GB)", "[PLACEHOLDER: actual ₱]"],
        ["1", "Arduino Uno (or Nano-class equivalent)",
         "[PLACEHOLDER: actual ₱]"],
        ["1", "30 kg Load Cell Sensor", "₱434.00"],
        ["1", "10\" Capacitive Touch Screen", "₱2,031.00"],
        ["1", "7\" HDMI LCD", "₱600.00"],
        ["1", "64 GB Micro SD Card", "₱223.00"],
        ["1", "5V 3A Power Supply Adapter USB Type C", "₱114.00"],
        ["1", "HDMI Mini to HDMI Cable", "₱79.00"],
        ["1", "USB Printer Type A to Type B Cable", "₱27.00"],
        ["1", "GPIO Wires Female to Female", "₱136.00"],
        ["1", "Cooling Fan", "₱492.00"],
        ["1", "Tubular Steel", "₱400.00"],
        ["1", "Stainless Steel Tray", "₱60.00"],
        ["1", "HX711 Module", "₱61.00"],
        ["1", "Adjustable Stainless-Steel Leg", "₱26.00"],
        ["1", "Aluminum Plate", "₱900.00"],
        ["1", "58 mm Thermal Invoice Printer", "₱759.00"],
        ["3", "USB Webcams (1080p, MJPEG)", "[PLACEHOLDER: actual ₱]"],
        ["", "Total", "[PLACEHOLDER: revised ₱]"],
    ]
    s.append(make_table(rows, [0.9 * inch, 3.4 * inch, 2.1 * inch],
                        first_col_center=True, total_row=True))
    s.append(p(
        "<i>Note. The cost of the Pi 5, Arduino Uno, and three USB "
        "webcams should be filled in with the proponents' actual "
        "purchase receipts. The proposal-stage total was "
        "₱14,886.00.</i>",
        NOTE,
    ))

    s.append(page_break())
    return s
