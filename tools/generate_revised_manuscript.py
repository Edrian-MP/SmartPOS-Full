"""Generate the revised, final-defense-ready thesis manuscript.

Produces:
  docs/Inventory System and POS with Smart Weighing Scale for Fresh Produce edmon.pdf

The output is the proposal manuscript with:
  (a) every documented change from Manuscript_Change_Document.pdf applied,
  (b) every addition listed in Final_Defense_Manuscript_Additions.pdf
      added in the position the additions document specifies,
  (c) original layout conventions preserved (centred chapter headings,
      label/value rows on signature pages, two-column noted-by blocks,
      Times-style serif body, "STI College Balayan" + page-number footer,
      lowercase Roman page numbers in front matter and Arabic in the body).

Quantitative values that must come from the proponents' actual
measurements are inserted as [PLACEHOLDER: ...] cells the user can find
and replace in Word.
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from reportlab.platypus import PageBreak

from tools.manuscript.styles import build_doc, NextPageTemplate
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
    "Produce edmon.pdf"
)
OUTPUT_PATH = os.path.join(BASE_DIR, "docs", OUTPUT_NAME)


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc = build_doc(
        OUTPUT_PATH,
        title="Inventory System and POS with Smart Weighing Scale "
              "for Fresh Produce (revised, edmon)",
        author="Lynbir Ace C. Banaag, Edrian M. Patulot, "
               "Aaron S. Villaluna",
    )

    story = []

    # Front matter uses the "front" template (Roman page numbers).
    story.extend(build_front_matter())

    # Switch to the body template (Arabic page numbers, restart at 1).
    # NextPageTemplate takes effect on the *next* page boundary, so we
    # follow it with a PageBreak to force the Chapter-1 page onto the
    # body template.
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())

    # Chapters.
    story.extend(chapter_1_introduction())
    story.extend(chapter_2_rrl())
    story.extend(chapter_3_methodology())
    story.extend(chapter_4_results())
    story.extend(chapter_5_conclusions())

    # Back matter.
    story.extend(build_back_matter())

    doc.build(story)
    print(f"Wrote: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
