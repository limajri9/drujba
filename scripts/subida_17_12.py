#!/usr/bin/env python3
"""Atualiza as caixas de texto da ilustração graficos/subida.png (desenho da equipe, 25/11) para o top 7 de 17/12/2026.

O desenho fica; só o quadro do pelotão, o "foram ficando" e a faixa de rodapé são redesenhados por cima, no estilo do
original (creme, tinta preta, vermelho do ж, Fira Sans Condensed). Lê o original guardado em graficos/subida-2026-11-25.png.
    uv run --no-project --with pillow python scripts/subida_17_12.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from estilo import top7, curto

G = Path(__file__).resolve().parent.parent / "graficos"
FONTES = Path("/usr/share/fonts/opentype/fira")
CREME, TINTA, VERMELHO, CINZA, FAIXA = "#fbf7ef", "#111111", "#d7262e", "#5a5a5a", "#141414"


def fonte(peso, tam):
    return ImageFont.truetype(str(FONTES / f"FiraSansCondensed-{peso}.otf"), tam)


def caixa(d, x0, y0, x1, y1):
    d.rectangle((x0 + 7, y0 + 7, x1 + 7, y1 + 7), fill=TINTA)       # sombra dura
    d.rectangle((x0, y0, x1, y1), fill=CREME, outline=TINTA, width=3)


def pelotao(d):
    x0, y0, x1, y1 = 985, 560, 1565, 872
    caixa(d, x0, y0, x1, y1)
    d.text((x0 + 14, y0 + 10), "1º PELOTÃO", font=fonte("ExtraBold", 27), fill=TINTA)
    titulo = d.textlength("1º PELOTÃO ", font=fonte("ExtraBold", 27))
    d.text((x0 + 14 + titulo, y0 + 10), "· top 7 na caixa fechada", font=fonte("ExtraBold", 27), fill=VERMELHO)
    d.line((x0 + 14, y0 + 48, x1 - 14, y0 + 48), fill=TINTA, width=2)
    y = y0 + 58
    for r in top7():
        nome = curto(r).replace("Qwen4 ", "QWEN4 ").upper().replace("DEEPSEEK MAYA-XS", "DEEPSEEK")
        nome += " · PI" if nome == "DEEPSEEK" else ""
        extra = r["motor"].split(" (")[0].replace("Project ", "")
        d.text((x0 + 14, y), nome, font=fonte("Bold", 22), fill=TINTA)
        largura = d.textlength(nome, font=fonte("Bold", 22))
        d.text((x0 + 22 + largura, y + 5), f"({extra})", font=fonte("Medium", 16), fill=CINZA)
        d.text((x1 - 90, y), f"{float(r['media']):g}", font=fonte("ExtraBold", 22), fill=TINTA, anchor="ra")
        d.text((x1 - 14, y + 4), f"{r['minutos']} min", font=fonte("Medium", 17), fill=TINTA, anchor="ra")
        y += 34


def ficando(d):
    x0, y0, x1, y1 = 55, 252, 488, 402
    caixa(d, x0, y0, x1, y1)
    d.text((x0 + 14, y0 + 10), "FORAM FICANDO", font=fonte("ExtraBold", 26), fill=TINTA)
    d.line((x0 + 14, y0 + 46, x1 - 14, y0 + 46), fill=TINTA, width=2)
    linhas = [("Ling-3.2-air (1 placa)", "445", "115 min"), ("Hy4-Flash (parou: CPU 91 °C)", "10/12", "bugs"),
              ("Guardião 27B (Xid 8)", "8/12", "bugs")]
    for i, (nome, nota, sub) in enumerate(linhas):
        y = y0 + 56 + i * 30
        d.text((x0 + 14, y), nome, font=fonte("Bold", 21), fill=TINTA)
        d.text((x1 - 70, y), nota, font=fonte("ExtraBold", 21), fill=TINTA, anchor="ra")
        d.text((x1 - 14, y + 3), sub, font=fonte("Medium", 16), fill=TINTA, anchor="ra")


def rodape(d, w, h):
    d.rectangle((0, 895, w, h), fill=FAIXA)
    d.text((24, 917), "ж", font=fonte("ExtraBold", 21), fill=VERMELHO)
    d.text((44, 917), "amizade é amizade, mas o tabaco é separado · Fonte: RANKING.md deste repositório (17/12/2026) · "
           "top 7 com agente em caixa fechada, 1 rodada cada", font=fonte("Bold", 19), fill="#f2f2f2")
    d.text((24, 948), "Régua: 75% de pico (80–85% anotado) · 1 modelo nas placas por vez · ruído ~4 pontos: 463, 462 e 460 "
           "empatam · Ryū (dragão) é a prova oficial de criação: DeepSeek 100/100 · ilustração da equipe drujba",
           font=fonte("Medium", 16), fill="#b8b8b8")


def main():
    original = G / "subida-2026-11-25.png"
    if not original.exists():
        original.write_bytes((G / "subida.png").read_bytes())
    im = Image.open(original).convert("RGB")
    d = ImageDraw.Draw(im)
    pelotao(d)
    ficando(d)
    rodape(d, *im.size)
    im.save(G / "subida.png", optimize=True)
    print("ok: graficos/subida.png (original em graficos/subida-2026-11-25.png)")


if __name__ == "__main__":
    main()
