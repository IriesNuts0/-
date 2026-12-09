"""Внутренние страницы: шапка, подвал, теоретические развороты, карточки промптов."""
import math
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.colors import Color, HexColor
from theme import (
    PAGE_W, PAGE_H, M_L, M_R, M_T, M_B, CONTENT_W, PAPER, PAPER_DARK, INK,
    INK_SOFT, MUTE, LINE, ACCENT, ACCENT_DARK, DEEP, WHITE, tint,
)
from components import (
    circle, rounded_rect, rule, draw_tracked, text_width, half_circle,
    accent_asterisk, draw_tag, draw_background,
)

TEXT_W = CONTENT_W


class Page:
    def __init__(self, c, chapter, number, title, section="", dark=False):
        self.c = c
        self.chapter = chapter
        self.number = number
        self.title = title
        self.section = section
        self.dark = dark

    def begin(self):
        c = self.c
        draw_background(c)
        if self.dark:
            c.setFillColor(DEEP)
            c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
        self._header()
        return self

    # ---------- служебные элементы ----------
    def _header(self):
        c = self.c
        ink = PAPER if self.dark else INK
        mute = Color(1, 1, 1, 0.55) if self.dark else MUTE
        right = PAGE_W - M_R
        y = PAGE_H - M_T + 16

        draw_tracked(c, M_L, y, self.chapter.upper(), "MonoMed", 7.2, mute, tracking=2.0)
        draw_tracked(c, right, y, f"{self.number:03d}", "MonoMed", 7.2, mute,
                     tracking=2.0, anchor="right")
        c.setStrokeColor(Color(1, 1, 1, 0.16) if self.dark else LINE)
        c.setLineWidth(0.6)
        c.line(M_L, y - 11, right, y - 11)

    def footer(self, note=""):
        c = self.c
        ink = PAPER if self.dark else INK
        mute = Color(1, 1, 1, 0.45) if self.dark else MUTE
        y = M_B - 12
        draw_tracked(c, M_L, y, "ПРОМПТ-СТУДИЯ", "Mono", 6.8, mute, tracking=1.8)
        if note:
            c.setFont("Mono", 6.8)
            c.setFillColor(mute)
            c.drawCentredString(PAGE_W / 2, y, note)
        c.setFont("Mono", 6.8)
        c.setFillColor(mute)
        c.drawRightString(PAGE_W - M_R, y, str(self.number))

    def eyebrow(self, text, y, color=ACCENT):
        draw_tracked(self.c, M_L, y, text.upper(), "MonoSemi", 7.8, color, tracking=2.2)

    def display(self, lines, y, size=27, leading=8, color=None):
        c = self.c
        color = color or (PAPER if self.dark else INK)
        for line in lines:
            c.setFont("Display", size)
            c.setFillColor(color)
            c.drawString(M_L, y, line)
            y -= size + leading
        return y

    def body(self, text, y, size=9.8, leading=15, color=None, width=None, font="Golos"):
        """Абзац с переносами; возвращает y после текста."""
        c = self.c
        color = color or (INK_SOFT if not self.dark else Color(1, 1, 1, 0.78))
        width = width or TEXT_W
        for para in text:
            for line in wrap(para, font, size, width):
                c.setFont(font, size)
                c.setFillColor(color)
                c.drawString(M_L, y, line)
                y -= leading
            y -= 3
        return y

    def big_number(self, x, y, value, label, color=ACCENT, size=46):
        c = self.c
        c.setFont("Display", size)
        c.setFillColor(color)
        c.drawString(x, y, value)
        w = stringWidth(value, "Display", size)
        c.setFont("Mono", 7.2)
        c.setFillColor(MUTE if not self.dark else Color(1, 1, 1, 0.5))
        c.drawString(x, y - 11, label)
        return w


def wrap(text, font, size, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if stringWidth(trial, font, size) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def bullets(c, x, y, items, width, font="Golos", size=9.6, leading=14, color=INK_SOFT,
            marker_color=ACCENT, gap=7, marker="—"):
    for item in items:
        c.setFont(font, size)
        c.setFillColor(marker_color)
        c.drawString(x, y, marker)
        for i, line in enumerate(wrap(item, font, size, width - 14)):
            c.setFont(font, size)
            c.setFillColor(color)
            c.drawString(x + 14, y, line)
            y -= leading
        y -= gap
    return y


def numbered(c, x, y, items, width, size=9.6, leading=14, color=INK_SOFT,
             number_color=ACCENT, gap=8, start=1):
    for i, item in enumerate(items):
        n = f"{start + i:02d}"
        c.setFont("MonoSemi", 7.8)
        c.setFillColor(number_color)
        c.drawString(x, y + 2, n)
        for line in wrap(item, "Golos", size, width - 26):
            c.setFont("Golos", size)
            c.setFillColor(color)
            c.drawString(x + 26, y, line)
            y -= leading
        y -= gap
    return y


def callout(c, x, y, w, title, text, accent=ACCENT, size=9.2, pad=12):
    lines = wrap(text, "GolosMed", size, w - pad * 2)
    h = 26 + len(lines) * (size + 4) + pad - 4
    rounded_rect(c, x, y - h, w, h, 6, fill=PAPER_DARK)
    c.setFillColor(accent)
    c.rect(x, y - h, 3, h, fill=1, stroke=0)
    draw_tracked(c, x + pad, y - 15, title.upper(), "MonoSemi", 7, accent, tracking=1.6)
    ty = y - 30
    for line in lines:
        c.setFont("GolosMed", size)
        c.setFillColor(INK)
        c.drawString(x + pad, ty, line)
        ty -= size + 4
    return y - h


def card(c, x, y, w, h, fill_color=None, stroke_color=LINE, r=7, accent_top=None):
    rounded_rect(c, x, y, w, h, r, fill=fill_color if fill_color else PAPER_DARK,
                 stroke=stroke_color, line_width=0.6)
    if accent_top:
        c.setFillColor(accent_top)
        c.roundRect(x, y + h - 12, w, 12, r, fill=1, stroke=0)
        c.rect(x, y + h - 12, w, 7, fill=1, stroke=0)
