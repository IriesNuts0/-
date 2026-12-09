"""Графические примитивы: сетки, чипы, обложка, декоративные элементы."""
import math
import re
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.colors import Color
from reportlab.lib.colors import HexColor
from theme import (
    PAGE_W, PAGE_H, PAPER, PAPER_DARK, INK, INK_SOFT, MUTE, LINE,
    ACCENT, ACCENT_DARK, DEEP, WHITE, tint,
)


def draw_background(c):
    c.setFillColor(PAPER)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)


def text_width(text, font, size, tracking=0):
    w = stringWidth(text, font, size)
    if tracking:
        w += tracking * max(0, len(text) - 1)
    return w


def draw_tracked(c, x, y, text, font, size, color, tracking=0, anchor="left"):
    """Текст с межбуквенным интервалом (для надзаголовков)."""
    c.setFont(font, size)
    c.setFillColor(color)
    total = text_width(text, font, size, tracking)
    if anchor == "center":
        x -= total / 2
    elif anchor == "right":
        x -= total
    cx = x
    for ch in text:
        c.drawString(cx, y, ch)
        cx += stringWidth(ch, font, size) + tracking
    return total


def fit_text(text, font, max_width, start_size, min_size=7):
    size = start_size
    while size > min_size and stringWidth(text, font, size) > max_width:
        size -= 0.5
    return size


def draw_paragraph_right(c, x_right, y, text, font, size, color):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawRightString(x_right, y, text)


def rounded_rect(c, x, y, w, h, r, fill=None, stroke=None, line_width=0.8):
    if fill is not None:
        c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke)
        c.setLineWidth(line_width)
    c.roundRect(x, y, w, h, r, fill=1 if fill is not None else 0,
                stroke=1 if stroke is not None else 0)


def rule(c, x, y, w, color=LINE, thickness=0.7):
    c.setStrokeColor(color)
    c.setLineWidth(thickness)
    c.line(x, y, x + w, y)


def half_circle(c, cx, cy, r, color, top=True):
    c.setFillColor(color)
    p = c.beginPath()
    start = 0 if top else 180
    p.arc(cx - r, cy - r, cx + r, cy + r, start, 180)
    p.close()
    c.drawPath(p, fill=1, stroke=0)


def circle(c, cx, cy, r, fill=None, stroke=None, line_width=1):
    if fill is not None:
        c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke)
        c.setLineWidth(line_width)
    c.circle(cx, cy, r, fill=1 if fill is not None else 0,
             stroke=1 if stroke is not None else 0)


def _cover_card(c, x, y, w, h, angle=0, lines=None, tag_text="", accent_bar=True):
    """Карточка-превью промпта с наклоном."""
    c.saveState()
    c.translate(x, y)
    c.rotate(angle)
    rounded_rect(c, 0, 0, w, h, 10, fill=HexColor("#21222A"), stroke=Color(1, 1, 1, 0.14), line_width=0.8)
    if accent_bar:
        c.setFillColor(ACCENT)
        c.rect(0, h - 4, w, 4, fill=1, stroke=0)
    c.setFont("MonoMed", 7.2)
    c.setFillColor(Color(1, 1, 1, 0.42))
    c.drawString(14, h - 22, tag_text.upper())
    yy = h - 42
    for kind, text in lines:
        if kind == "label":
            c.setFont("Mono", 6.6)
            c.setFillColor(ACCENT)
            c.drawString(14, yy, text)
            yy -= 13
        elif kind == "code":
            c.setFont("Mono", 7.6)
            c.setFillColor(Color(1, 1, 1, 0.78))
            c.drawString(14, yy, text)
            yy -= 12.5
        else:
            c.setFont("ManropeMed", 8.4)
            c.setFillColor(Color(1, 1, 1, 0.60))
            c.drawString(14, yy, text)
            yy -= 13.5
    c.restoreState()


def draw_cover(c, title_lines, subtitle, kicker, count, count_label, footer_left,
               footer_right, badge, sample=None):
    """Обложка: крупная типографика, карточка-превью, акцентная геометрия."""
    c.setFillColor(INK)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    mm = 2.8346456693
    x = 24 * mm
    right = PAGE_W - 24 * mm

    # фоновые вертикальные линии-колонки
    c.setStrokeColor(Color(1, 1, 1, 0.055))
    c.setLineWidth(0.6)
    for gx in (x, x + (right - x) / 3, x + 2 * (right - x) / 3, right):
        c.line(gx, 60, gx, PAGE_H - 60)

    # концентрические дуги — акцентная геометрия справа
    ax, ay = PAGE_W - 74, 296
    c.setFillColor(ACCENT)
    filled = c.beginPath()
    filled.moveTo(ax, ay)
    filled.arcTo(ax - 96, ay - 96, ax + 96, ay + 96, 20, 300)
    filled.close()
    c.drawPath(filled, fill=1, stroke=0)
    for r, alpha, lw in ((118, 0.30, 0.8), (148, 0.17, 0.8), (180, 0.10, 0.8)):
        c.setStrokeColor(Color(1, 1, 1, alpha))
        c.setLineWidth(lw)
        path = c.beginPath()
        a0 = math.radians(20)
        path.moveTo(ax + r * math.cos(a0), ay + r * math.sin(a0))
        path.arcTo(ax - r, ay - r, ax + r, ay + r, 20, 300)
        c.drawPath(path, fill=0, stroke=1)
    # мелкие точки-«пиксели» над дугами
    c.setFillColor(Color(1, 1, 1, 0.35))
    for i in range(3):
        for j in range(3):
            c.circle(ax + 40 + i * 13, ay + 130 + j * 13, 1.0, fill=1, stroke=0)

    # верхняя строка
    draw_tracked(c, x, PAGE_H - 30 * 1.0, kicker.upper(), "MonoMed", 7.6,
                 Color(1, 1, 1, 0.55), tracking=1.9)
    draw_tracked(c, right, PAGE_H - 30, "2026 / RU",
                 "MonoMed", 7.6, Color(1, 1, 1, 0.55), tracking=1.9, anchor="right")
    c.setStrokeColor(Color(1, 1, 1, 0.20))
    c.setLineWidth(0.7)
    c.line(x, PAGE_H - 41, right, PAGE_H - 41)

    # заголовок
    y = PAGE_H - 118
    for i, line in enumerate(title_lines):
        size = 50 if len(line) <= 12 else 39
        c.setFont("Display", size)
        c.setFillColor(PAPER)
        c.drawString(x, y, line.upper())
        y -= size + 5

    # акцентная черта
    c.setFillColor(ACCENT)
    c.rect(x, y + 10, 56, 5, fill=1, stroke=0)

    # подзаголовок
    c.setFont("ManropeMed", 12.6)
    c.setFillColor(Color(1, 1, 1, 0.80))
    ty = y - 13
    for line in subtitle:
        c.drawString(x, ty, line)
        ty -= 17.5

    # карточка-превью промпта
    if sample:
        _cover_card(c, x + 4, 300, 250, 168, angle=-2.2,
                    lines=sample["lines"], tag_text=sample["tag"])
        _cover_card(c, x + 24, 268, 250, 168, angle=1.6,
                    lines=sample["lines2"], tag_text=sample["tag2"])

    # бейдж «120 промптов»
    by = 196
    rounded_rect(c, x, by, 196, 62, 8, fill=None, stroke=Color(1, 1, 1, 0.26), line_width=0.8)
    c.setFont("Display", 33)
    c.setFillColor(ACCENT)
    c.drawString(x + 14, by + 21, count)
    draw_tracked(c, x + 14 + text_width(count, "Display", 33) + 10, by + 24,
                 count_label.upper(), "Mono", 7.4, Color(1, 1, 1, 0.66), tracking=1.3)

    # бейдж издания
    rounded_rect(c, x, by - 31, 196, 23, 5, fill=Color(1, 1, 1, 0.07))
    draw_tracked(c, x + 10, by - 23.5, badge.upper(), "MonoMed", 6.8, Color(1, 1, 1, 0.66),
                 tracking=1.0)

    # футер
    c.setFont("Mono", 7.4)
    c.setFillColor(Color(1, 1, 1, 0.42))
    c.drawString(x, 32, footer_left)
    c.drawRightString(right, 32, footer_right)

    # вертикальная надпись справа
    c.saveState()
    c.translate(PAGE_W - 13, 520)
    c.rotate(90)
    draw_tracked(c, 0, 0, "PROMPT STUDIO  ·  КОЛЛЕКЦИЯ 01", "Mono", 7.2,
                 Color(1, 1, 1, 0.32), tracking=2.3)
    c.restoreState()


def draw_prompt_icon(c, x, y, s, color=ACCENT):
    """Мини-иконка «>_» для маркеров."""
    c.setFillColor(color)
    c.setFont("MonoSemi", s)
    c.drawString(x, y, ">_")


def draw_number_badge(c, x, y, number, size=9, fill=INK, color=PAPER, padx=5, h=14, font="MonoMed"):
    label = str(number)
    w = stringWidth(label, font, size) + padx * 2
    rounded_rect(c, x, y - 3, w, h, 3, fill=fill)
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawCentredString(x + w / 2, y + 1, label)
    return w


def accent_asterisk(c, cx, cy, r, color=ACCENT, arms=6, weight=2.4):
    c.setStrokeColor(color)
    c.setLineWidth(weight)
    c.setLineCap(1)
    for i in range(arms):
        a = math.pi * 2 * i / arms + math.pi / 6
        c.line(cx - math.cos(a) * r, cy - math.sin(a) * r,
               cx + math.cos(a) * r, cy + math.sin(a) * r)


def draw_tag(c, x, y, text, font="MonoMed", size=7.4, color=INK_SOFT,
             border=LINE, fill=None, tracking=1.0, padx=6, h=15):
    w = stringWidth(text, font, size) + tracking * max(0, len(text) - 1) + padx * 2
    if fill is not None or border is not None:
        rounded_rect(c, x, y - 3, w, h, 3, fill=fill, stroke=border, line_width=0.6)
    draw_tracked(c, x + padx, y + 1, text, font, size, color, tracking=tracking)
    return w
