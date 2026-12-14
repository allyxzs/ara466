#!/usr/bin/env python3
"""Gera assets/demo.gif e assets/print.png (820×460) da saída real."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "src"))
from grafia.core import ROTULOS, demo
from PIL import Image, ImageDraw, ImageFont

L, A = 820, 460
MADEIRA = (74, 47, 24)
MADEIRA_CLARA = (122, 82, 48)
PAPEL = (247, 239, 219)
TINTA = (46, 28, 13)
VERMELHO = (140, 29, 24)
CHUMBO = (207, 210, 214)


def fonte(tamanho, negrito=False):
    candidatos = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf"
        % ("-Bold" if negrito else ""),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
        % ("-Bold" if negrito else ""),
    ]
    for caminho in candidatos:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def cena(r, revelados):
    img = Image.new("RGB", (L, A), MADEIRA)
    d = ImageDraw.Draw(img)
    for x in range(0, L, 92):
        d.line([(x, 0), (x, A)], fill=(58, 36, 18), width=3)
    # Gaveta de tipos à esquerda.
    d.rectangle([24, 24, 330, 436], fill=MADEIRA_CLARA,
                outline=(30, 18, 8), width=5)
    d.text((42, 38), "CAIXA DE TIPOS", font=fonte(19, True),
           fill=(243, 233, 210))
    glifos = ["Ã©", "á", "␣", "⇄", "а", "§", "¶", "⇥", "“”"]
    for i, glifo in enumerate(glifos):
        cx = 42 + (i % 3) * 96
        cy = 76 + (i // 3) * 112
        d.rectangle([cx, cy, cx + 84, cy + 98], fill=(76, 48, 24),
                    outline=(30, 18, 8), width=3)
        d.rectangle([cx + 6, cy + 6, cx + 78, cy + 92],
                    outline=(0, 0, 0), width=1)
        d.text((cx + 42, cy + 44), glifo, font=fonte(34, True),
               fill=CHUMBO, anchor="mm")
    # Prova impressa à direita.
    d.rectangle([356, 24, 796, 436], fill=PAPEL,
                outline=(201, 177, 131), width=2)
    d.line([(392, 24), (392, 436)], fill=(192, 133, 82), width=2)
    d.text((410, 40), "ARA 466 GRAFIA", font=fonte(27, True), fill=TINTA)
    d.text((410, 76), "Cada caractere, no seu lugar",
           font=fonte(16), fill=(107, 74, 38))
    d.text((410, 102),
           "%d achados · nota %d/100 · risco %s"
           % (len(r.achados), r.nota, r.risco),
           font=fonte(17, True), fill=VERMELHO)
    y = 140
    for a in r.achados[:revelados]:
        cor = VERMELHO if a.severidade == "alto" else (154, 91, 18) \
            if a.severidade == "medio" else (67, 96, 58)
        d.rectangle([410, y, 478, y + 20], outline=cor, width=2)
        d.text((444, y + 10), a.severidade.upper(), font=fonte(11, True),
               fill=cor, anchor="mm")
        d.text((488, y + 2), "%s:%d:%d" % (a.arquivo, a.linha, a.coluna),
               font=fonte(14, True), fill=TINTA)
        d.text((488, y + 20), ROTULOS[a.tipo][:44], font=fonte(13),
               fill=(107, 74, 38))
        y += 42
        if y > 392:
            break
    d.text((410, 406), "127.0.0.1:4660 · 100% local",
           font=fonte(14), fill=(107, 74, 38))
    return img


def main():
    r = demo()
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "assets")
    os.makedirs(destino, exist_ok=True)
    cena(r, 6).save(os.path.join(destino, "print.png"))
    quadros = [cena(r, n) for n in (1, 2, 3, 4, 5, 6, 6)]
    quadros[0].save(os.path.join(destino, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=650, loop=0)
    print("assets gerados: print.png e demo.gif (820x460)")


if __name__ == "__main__":
    main()
