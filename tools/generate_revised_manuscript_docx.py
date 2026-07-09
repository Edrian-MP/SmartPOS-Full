"""Generate the revised, final-defense-ready thesis manuscript as a Word
document so the user can edit it directly in Microsoft Word.

Output:
  docs/Inventory System and POS with Smart Weighing Scale for Fresh Produce edmon.docx

The content is identical to the matching PDF: same chapters, same figures,
same tables, same [PLACEHOLDER] markers. The Word file uses Times New Roman
12pt, justified body paragraphs, 1-inch margins, lowercase-Roman page numbers
in front matter, and Arabic numbers (restarting at 1) in the chapter body.

The user opens the .docx in Microsoft Word, runs Find & Replace on the
[PLACEHOLDER: ...] cells, inserts pictures into the [FIGURE N: ...] boxes,
collects panel signatures on the printable forms, then exports to PDF for
binding.
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from docx import Document

from tools.manuscript.docx_translator import (
    Translator,
    add_section,
    configure_document,
    _add_section_footer,
)
from tools.manuscript.front_matter import build_front_matter
from tools.manuscript.chapters_1_to_3 import (
    chapter_1_introduction,
    chapter_2_rrl,
    chapter_3_methodology,
)
from tools.manuscript.chapters_4_to_5 import (
    chapter_4_results,
    chapter_5_conclusions,
)
from tools.manuscript.back_matter import build_back_matter


OUTPUT_NAME = (
    "Inventory System and POS with Smart Weighing Scale for Fresh "
    "Produce edmon.docx"
)
OUTPUT_PATH = os.path.join(BASE_DIR, "docs", OUTPUT_NAME)


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    document = Document()
    configure_document(document)

    # Front-matter section: lowercase Roman page numbers.
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    front_section = document.sections[0]
    sect_pr = front_section._sectPr
    pg_num_type = sect_pr.find(qn("w:pgNumType"))
    if pg_num_type is None:
        pg_num_type = OxmlElement("w:pgNumType")
        sect_pr.append(pg_num_type)
    pg_num_type.set(qn("w:fmt"), "lowerRoman")
    pg_num_type.set(qn("w:start"), "1")
    _add_section_footer(front_section)

    translator = Translator(document)

    # 1) Front matter
    translator.translate(build_front_matter())

    # 2) Switch to a new section with Arabic page numbers, restarting at 1.
    body_section = add_section(document, num_fmt="decimal",
                               restart_numbering=True)
    _add_section_footer(body_section)

    # 3) Chapters 1–5
    translator.translate(chapter_1_introduction())
    translator.translate(chapter_2_rrl())
    translator.translate(chapter_3_methodology())
    translator.translate(chapter_4_results())
    translator.translate(chapter_5_conclusions())

    # 4) Back matter (References, Appendices, CVs, Adviser's Acceptance)
    translator.translate(build_back_matter())

    document.save(OUTPUT_PATH)
    print(f"Wrote: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
