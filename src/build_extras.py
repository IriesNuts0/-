# -*- coding: utf-8 -*-
"""Обложка для магазина и QR-код на Telegram."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, HexColor
import qrcode
from PIL import Image

from theme import (
    PAGE_W, PAGE_H, M_L, M_R, M_T, M_B, CONTENT_W, PAPER, PAPER_DARK, INK,
    INK_SOFT, MUTE, LINE, ACCENT, ACCENT_DARK, DEEP, WHITE, register_fonts, tint,
)
from components import draw_cover, rounded_rect, draw_tracked, circle, text_width
from layout import wrap, Page
from intro import INTRO
from config import TELEGRAM_URL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "extras")
QR_PATH = os.path.join(OUT_DIR, "qr.png")


def make_qr(url, path):
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=12, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#14151A", back_color="#F7F4ED")
    img = img.convert("RGB").resize((760, 760), Image.NEAREST)
    img.save(path)
    return path


def build_cover(path):
    """Обложка 1600×2400 для маркетплейсов (3:4 не нужен — берём A4-пропорции)."""
    register_fonts()
    W, H = 1400, 2000
    c = canvas.Canvas(path, pagesize=(W, H))
    c.setFillColor(INK)
    c.rect(0, 0, W, H, fill=1, stroke=0)

    # лёгкий градиент-подложка через полосы
    steps = 40
    for i in range(steps):
        alpha = 0.030 * (1 - i / steps)
        c.setFillColor(Color(0.12, 0.14, 0.25, alpha))
        c.rect(0, H * i / steps, W, H / steps + 1, fill=1, stroke=0)

    # сетка
    c.setStrokeColor(Color(1, 1, 1, 0.05))
    c.setLineWidth(0.8)
    for gx in (110, 110 + (W - 220) / 3, 110 + 2 * (W - 220) / 3, W - 110):
        c.line(gx, 150, gx, H - 150)

    # геометрия справа
    ax, ay = W - 40, 620
    c.setFillColor(ACCENT)
    arc = c.beginPath()
    arc.moveTo(ax, ay)
    arc.arcTo(ax - 330, ay - 330, ax + 330, ay + 330, 18, 304)
    arc.close()
    c.drawPath(arc, fill=1, stroke=0)
    for r, a in ((420, 0.26), (520, 0.14)):
        c.setStrokeColor(Color(1, 1, 1, a))
        c.setLineWidth(0.9)
        path_arc = c.beginPath()
        import math
        a0 = math.radians(18)
        path_arc.moveTo(ax + r * math.cos(a0), ay + r * math.sin(a0))
        path_arc.arcTo(ax - r, ay - r, ax + r, ay + r, 18, 304)
        c.drawPath(path_arc, fill=0, stroke=1)

    x = 110
    draw_tracked(c, x, H - 92, "PROMPT STUDIO · ПРАКТИЧЕСКОЕ ИЗДАНИЕ", "MonoMed", 15,
                 Color(1, 1, 1, 0.55), tracking=3.4)
    c.setStrokeColor(Color(1, 1, 1, 0.22))
    c.setLineWidth(0.9)
    c.line(x, H - 116, W - x, H - 116)

    c.setFont("Display", 132)
    c.setFillColor(PAPER)
    c.drawString(x, H - 330, "ПРОМПТ-")
    c.drawString(x, H - 480, "СТУДИЯ")

    c.setFillColor(ACCENT)
    c.rect(x, H - 540, 150, 14, fill=1, stroke=0)

    c.setFont("ManropeMed", 33)
    c.setFillColor(Color(1, 1, 1, 0.82))
    c.drawString(x, H - 620, "120 рабочих промптов для контента,")
    c.drawString(x, H - 668, "которые превращают идеи в систему.")

    # плашки цифр
    by = H - 830
    for i, (num, label) in enumerate([("120", "ПРОМПТОВ"), ("10", "РАЗДЕЛОВ"), ("59", "СТРАНИЦ")]):
        bx = x + i * 210
        rounded_rect(c, bx, by, 190, 92, 10, fill=Color(1, 1, 1, 0.06),
                     stroke=Color(1, 1, 1, 0.20), line_width=0.9)
        c.setFont("Display", 40)
        c.setFillColor(ACCENT)
        c.drawString(bx + 18, by + 36, num)
        draw_tracked(c, bx + 20, by + 14, label, "Mono", 10, Color(1, 1, 1, 0.62), tracking=1.4)

    # содержимое справа
    cy = H - 990
    draw_tracked(c, x, cy, "ВНУТРИ КОЛЛЕКЦИИ", "MonoSemi", 13, ACCENT, tracking=2.6)
    cy -= 40
    topics = ["Стратегия и позиционирование", "Контент-план и идеи", "Хуки и заголовки",
              "Посты и тексты", "Видео и сценарии", "Сторис и вовлечение",
              "Продажи и офферы", "Личный бренд", "Редактура", "Email и рассылка"]
    for i, t in enumerate(topics):
        col = i % 2
        row = i // 2
        tx = x + col * 590
        ty = cy - row * 52
        c.setFont("Mono", 14)
        c.setFillColor(ACCENT)
        c.drawString(tx, ty, f"{i+1:02d}")
        c.setFont("ManropeMed", 23)
        c.setFillColor(Color(1, 1, 1, 0.86))
        c.drawString(tx + 48, ty, t)

    # три преимущества
    fy = 620
    feats = [
        ("01", "Экономия времени", "Готовые брифы вместо поиска «как спросить модель»."),
        ("02", "Система, а не набор", "10 разделов по этапам работы: от стратегии до рассылки."),
        ("03", "Работает с любой моделью", "ChatGPT, Claude, Gemini, DeepSeek — без настройки."),
    ]
    fw = (W - 2 * x - 34) / 3
    for i, (num, title, desc) in enumerate(feats):
        bx = x + i * (fw + 17)
        c.setStrokeColor(Color(1, 1, 1, 0.16))
        c.setLineWidth(0.9)
        c.line(bx, fy + 112, bx, fy - 26)
        c.setFont("Mono", 15)
        c.setFillColor(ACCENT)
        c.drawString(bx, fy + 88, num)
        c.setFont("ManropeBold", 22)
        c.setFillColor(PAPER)
        c.drawString(bx, fy + 48, title)
        ty = fy + 22
        for line in wrap(desc, "Golos", 17, fw - 12):
            c.setFont("Golos", 17)
            c.setFillColor(Color(1, 1, 1, 0.58))
            c.drawString(bx, ty, line)
            ty -= 22

    # нижняя плашка
    rounded_rect(c, x, 120, W - 2 * x, 150, 14, fill=Color(1, 1, 1, 0.05),
                 stroke=Color(1, 1, 1, 0.16), line_width=0.9)
    c.setFont("ManropeBold", 27)
    c.setFillColor(PAPER)
    c.drawString(x + 30, 208, "Готовые промпты для ChatGPT, Claude, Gemini")
    c.setFont("Golos", 20)
    c.setFillColor(Color(1, 1, 1, 0.60))
    c.drawString(x + 30, 172, "Подставьте свои данные в [квадратных скобках] — и получите текст, план или сценарий")
    c.setFont("Mono", 14)
    c.setFillColor(Color(1, 1, 1, 0.45))
    c.drawRightString(W - x - 30, 208, "КОЛЛЕКЦИЯ 01 / 2026")
    c.drawRightString(W - x - 30, 180, "PDF · A4 · 59 СТРАНИЦ")

    c.showPage()
    c.save()


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    make_qr(TELEGRAM_URL, QR_PATH)
    build_cover(os.path.join(OUT_DIR, "cover-store.pdf"))
    print("extras built")
