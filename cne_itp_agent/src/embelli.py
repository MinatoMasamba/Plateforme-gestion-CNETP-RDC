# -*- coding: utf-8 -*-
"""Gabarit de mise en page derive du modele fourni : couverture degradee, logo rhombes,
en-tete numerotee, tableaux bleus — applique aux rapports de suivi CNE-ITP."""
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, KeepTogether, NextPageTemplate, PageBreak)

W, H = A4
BLUE = HexColor("#1e3a9a")
LIGHT = HexColor("#e9f0fd")
BORDER = HexColor("#c9d2e6")
RED = HexColor("#d93636")
REDBG = HexColor("#fce7e7")
GRAY = HexColor("#8a8f9c")
TEXT = HexColor("#1f2937")
KICK = HexColor("#2f7de1")
FW = 491.3


def _ech(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _rhombi(c, cx, cy, s):
    hw, hh, pitch = 15.6 * s, 6.2 * s, 11.76 * s
    for k in (-1, 0, 1):
        y = cy - k * pitch
        p = c.beginPath()
        p.moveTo(cx - hw, y)
        p.lineTo(cx, y + hh)
        p.lineTo(cx + hw, y)
        p.lineTo(cx, y - hh)
        p.close()
        c.drawPath(p, fill=1, stroke=0)


def _cover(c, meta):
    n = 220
    top, bot = (0x0f, 0x2a, 0x6e), (0x1b, 0x3c, 0x9f)
    h = H / n
    for i in range(n):
        t = i / (n - 1)
        col = [(top[k] + (bot[k] - top[k]) * t) / 255 for k in range(3)]
        c.setFillColorRGB(*col)
        c.rect(0, H - (i + 1) * h - 0.5, W, h + 1, fill=1, stroke=0)
    cx = W / 2
    c.setStrokeColor(white)
    c.setLineWidth(1.4)
    c.circle(cx, H - 118.8, 37.2, stroke=1, fill=0)
    c.setFillColor(white)
    _rhombi(c, cx, H - 118.8, 1.0)

    def line(txt, y_top, font, size, color=white):
        c.setFillColor(color)
        c.setFont(font, size)
        c.drawCentredString(cx, H - y_top, txt)

    def rule(y_top, x0=167.5, x1=428):
        c.setStrokeColor(HexColor("#8fa6dd"))
        c.setLineWidth(0.7)
        c.line(x0, H - y_top, x1, H - y_top)

    line("COMMISSION NATIONALE D'ELABORATION DES NORMES ITP", 205.1, "Helvetica-Bold", 13)
    rule(213)
    line("COORDINATION · SUIVI DE LA PLATEFORME NUMERIQUE", 232.1, "Helvetica-Bold", 10.5)
    line("Republique Democratique du Congo", 247.0, "Helvetica", 8.5, HexColor("#dce5fa"))

    line(meta["titre1"], 328.3, "Helvetica-Bold", 30)
    line(meta["titre2"], 364.6, "Helvetica-Bold", 30)
    line(meta["sous_titre"], 396.6, "Helvetica-Bold", 13, HexColor("#c9d6f5"))
    line(meta["mention"], 418.6, "Helvetica", 9.6)
    rule(436)

    for i, (lab, val) in enumerate(meta["lignes"]):
        y = 474.0 + 24 * i
        c.setFillColor(HexColor("#9db4e8"))
        c.setFont("Helvetica-Bold", 7)
        c.drawString(96.45, H - y, lab)
        c.setFillColor(white)
        c.setFont("Helvetica", 9)
        c.drawString(221, H - (y - 0.5), val)

    stats = meta["stats"]
    for i, (num, lab) in enumerate(stats):
        x = 100.8 + 130.7 * i
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 26)
        c.drawCentredString(x, H - 720.1, num)
        c.setFillColor(HexColor("#c9d6f5"))
        c.setFont("Helvetica-Bold", 6.0)
        c.drawCentredString(x, H - 733.0, lab)
    c.setStrokeColor(HexColor("#8fa6dd"))
    c.setLineWidth(0.7)
    c.line(59.6, H - 760, 535.6, H - 760)
    c.setFillColor(white)
    c.setFont("Helvetica-Oblique", 9.5)
    c.drawString(59.6, H - 783.5, "EcoSysRDC")
    c.setFont("Helvetica-Bold", 10)
    c.drawRightString(535.6, H - 783.5, meta["signature"])


def _inner(c, meta, pno, total):
    c.setFillColor(BLUE)
    c.roundRect(52, H - 62, 26, 26, 4.6, stroke=0, fill=1)
    c.setFillColor(white)
    _rhombi(c, 65, H - 49, 0.49)
    c.setFillColor(BLUE)
    c.setFont("Helvetica-Bold", 9.5)
    nom = _ech(meta["bandeau_titre"])[:96]
    c.drawString(90.5, H - 46.8, nom)
    c.setFillColor(GRAY)
    c.setFont("Helvetica", 7.2)
    c.drawString(90.5, H - 57.5, meta["bandeau_sous"])
    c.setFont("Helvetica", 8)
    c.drawRightString(543.3, H - 47.0, "Page %d / %d" % (pno - 1, total - 1))
    c.setStrokeColor(BLUE)
    c.setLineWidth(1.2)
    c.line(52, H - 72, 543.3, H - 72)
    c.setFillColor(HexColor("#9aa0ad"))
    c.setFont("Helvetica", 7)
    c.drawCentredString(W / 2, 28.5, "EcoSysRDC · Kinshasa · page %d / %d"
                        % (pno - 1, total - 1))
    c.setFont("Helvetica-Oblique", 7)
    c.drawString(52, 28.5, meta["bandeau_sous"])


def _fabrique_canvas(meta):
    class Canvas(rl_canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._saved = []

        def showPage(self):
            self._saved.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._saved)
            for st in self._saved:
                self.__dict__.update(st)
                pno = self._pageNumber
                if pno == 1:
                    _cover(self, meta)
                else:
                    _inner(self, meta, pno, total)
                super().showPage()
            super().save()
    return Canvas


# ---------------- styles de contenu ----------------
body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.3, leading=14, textColor=TEXT, spaceAfter=7)
cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=7.8, leading=10.4, textColor=TEXT)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold")
head = ParagraphStyle("head", parent=cell, fontName="Helvetica-Bold", textColor=white, fontSize=8)
kick = ParagraphStyle("kick", fontName="Helvetica-Bold", fontSize=8, leading=11, textColor=KICK, spaceAfter=3)
h0 = ParagraphStyle("h0", fontName="Helvetica-Bold", fontSize=21, leading=25, textColor=BLUE, spaceAfter=4)
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=BLUE, spaceBefore=14, spaceAfter=8, keepWithNext=1)
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=9.5, leading=13, textColor=BLUE, spaceBefore=8, spaceAfter=4, keepWithNext=1)
lead = ParagraphStyle("lead", fontName="Helvetica-Oblique", fontSize=10.6, leading=15.5, textColor=BLUE, spaceAfter=10)
boxp = ParagraphStyle("boxp", fontName="Helvetica", fontSize=8.5, leading=12.2, textColor=TEXT)
boxt_b = ParagraphStyle("boxtb", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=BLUE)
boxt_r = ParagraphStyle("boxtr", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=RED)
quote = ParagraphStyle("quote", fontName="Helvetica-Bold", fontSize=11.5, leading=17, textColor=BLUE)


class Doc(BaseDocTemplate):
    pass


def creer_doc(chemin_pdf, meta):
    """Ouvre un document embellui : a completer par ajouter(), puis construire()."""
    doc = Doc(chemin_pdf, pagesize=A4,
              title=meta["bandeau_titre"], author="Coordination CNE-ITP",
              subject=meta["bandeau_sous"],
              leftMargin=52, rightMargin=52, topMargin=84, bottomMargin=50)
    doc.addPageTemplates([PageTemplate(id="cover", frames=[
                              Frame(0, 0, 10, 10, id="cf",
                                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)]),
                          PageTemplate(id="inner", frames=[
                              Frame(52, 50, FW, H - 84 - 50, id="if",
                                    leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)])])
    return doc, _fabrique_canvas(meta)


def demarrer(elements):
    return [Spacer(1, 1), NextPageTemplate("inner"), PageBreak()] + elements


# ---------------- primitives de contenu ----------------
def P(t, st=cell):
    return Paragraph(_ech(t), st)


def PH(t, st=cell):
    return Paragraph(t, st)


def table(rows, widths, bold_first=True):
    data = [[P(x, head) for x in rows[0]]]
    for r in rows[1:]:
        data.append([PH(x if x.startswith("<") else _ech(x),
                        cellb if (bold_first and j == 0) else cell)
                     for j, x in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), BLUE),
          ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("LEFTPADDING", (0, 0), (-1, -1), 6),
          ("RIGHTPADDING", (0, 0), (-1, -1), 6),
          ("TOPPADDING", (0, 0), (-1, -1), 3.4),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 3.4)]
    for i in range(2, len(data), 2):
        st.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(st))
    return t


def box(title, text, red=False):
    inner = [Paragraph(_ech(title), boxt_r if red else boxt_b), Spacer(1, 2),
             Paragraph(_ech(text), boxp)]
    t = Table([[inner]], colWidths=[FW])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), REDBG if red else LIGHT),
        ("LINEBEFORE", (0, 0), (0, -1), 3, RED if red else BLUE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    return t


def callout(text):
    t = Table([[Paragraph(_ech(text), quote)]], colWidths=[FW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, BLUE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 12),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                           ("TOPPADDING", (0, 0), (-1, -1), 9),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
    return t


def B(t):
    return P(t, body)
