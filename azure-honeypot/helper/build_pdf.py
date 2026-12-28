"""Builds KQL-Helper-List.pdf from helpers.json. Needs: pip install reportlab"""
import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer

here = Path(__file__).parent
items = json.loads((here / "helpers.json").read_text())
title = S("t", fontName="Helvetica-Bold", fontSize=20, leading=26)
body = S("b", fontName="Helvetica", fontSize=11, leading=15, spaceAfter=6)
head = S("h", fontName="Helvetica-Bold", fontSize=13, leading=18, spaceBefore=14, spaceAfter=3, keepWithNext=1)
code = S("c", fontName="Courier", fontSize=9.5, leading=13, backColor=HexColor("#f1f3f5"), borderPadding=8, leftIndent=8, rightIndent=8, spaceBefore=6, spaceAfter=12)

story = [Paragraph("KQL helper list", title),
         Paragraph("Azure honeypot, VM corp-na01-fs02. Karthikey Nori.", body), Spacer(1, 6)]
for n, i in enumerate(items, 1):
    story += [Paragraph(f"{n}. {escape(i['title'])}", head), Paragraph(escape(i["note"]), body),
              Preformatted(i["query"], code, maxLineLength=84, newLineChars="")]

def footer(c, d):
    c.setFont("Helvetica", 9)
    c.drawRightString(A4[0] - 50, 30, f"Page {d.page}")

SimpleDocTemplate(str(here / "KQL-Helper-List.pdf"), pagesize=A4, leftMargin=50, rightMargin=50, topMargin=50,
                  bottomMargin=50, title="KQL helper list", author="Karthikey Nori").build(story, onFirstPage=footer, onLaterPages=footer)
