# -*- coding: utf-8 -*-
"""Генерация QR-кодов для контактов."""
import os
import qrcode
from PIL import Image


def make_qr(url, path, color="#14151A", back="#F7F4ED", size=760):
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M,
                       box_size=12, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=color, back_color=back).convert("RGB")
    img = img.resize((size, size), Image.NEAREST)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    return path
