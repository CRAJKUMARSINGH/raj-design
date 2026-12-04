"""Shared page geometry for generated engineering PDFs."""

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate


MARGIN_MM = 15
MARGIN_PT = MARGIN_MM * mm
PAGE_W, PAGE_H = PAGE_SIZE = landscape(A4)
CONTENT_WIDTH = PAGE_W - 2 * MARGIN_PT
CONTENT_HEIGHT = PAGE_H - 2 * MARGIN_PT
HEADER_Y = PAGE_H - 16
SUBHEADER_Y = PAGE_H - 29
HEADER_RULE_Y = PAGE_H - 34
FOOTER_Y = 18
INK = colors.HexColor("#18364b")
RULE = colors.HexColor("#d4dfe6")


def page_furniture(canvas, title, *, subtitle=None):
    canvas.saveState()
    canvas.setFillColor(INK)
    canvas.setStrokeColor(RULE)
    canvas.setFont("Helvetica-Bold", 11)
    canvas.drawString(MARGIN_PT, HEADER_Y, title)
    if subtitle:
        canvas.setFont("Helvetica", 8)
        canvas.drawString(MARGIN_PT, SUBHEADER_Y, subtitle)
    canvas.line(MARGIN_PT, HEADER_RULE_Y, PAGE_W - MARGIN_PT, HEADER_RULE_Y)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(MARGIN_PT, FOOTER_Y, "ENGINEERING REVIEW REQUIRED | NOT FOR CONSTRUCTION")
    canvas.drawRightString(PAGE_W - MARGIN_PT, FOOTER_Y, str(canvas.getPageNumber()))
    canvas.restoreState()


def review_document(path, title):
    """Use an unpadded frame so content starts at the exact margin."""
    output = path if hasattr(path, "write") else str(path)
    document = BaseDocTemplate(output, pagesize=PAGE_SIZE, title=title,
                               leftMargin=MARGIN_PT, rightMargin=MARGIN_PT,
                               topMargin=MARGIN_PT, bottomMargin=MARGIN_PT)
    frame = Frame(MARGIN_PT, MARGIN_PT, CONTENT_WIDTH, CONTENT_HEIGHT,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    def decorate(canvas, _document):
        page_furniture(canvas, title)

    document.addPageTemplates(PageTemplate(id="review", frames=[frame], onPage=decorate))
    return document
