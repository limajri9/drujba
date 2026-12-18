#!/usr/bin/env python3
"""Atualiza as caixas de texto da ilustração "a subida do estúdio" (desenho da equipe, 25/11) para o top 7 da régua atual (17/12/2026; revisto em 18/12 com o Mistral 5 Nano).

O desenho fica; as caixas são redesenhadas por cima, no estilo do original (creme, tinta preta, vermelho do ж, Fira Sans
Condensed). Em pt-BR só mudam o pelotão, o "foram ficando" e o rodapé; em inglês também o título, o DSQ e o laço, que vêm
desenhados em português. Lê o original guardado em graficos/subida-2026-11-25.png e grava subida.png e subida-en.png.
    uv run --no-project --with pillow python scripts/subida_17_12.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from estilo import curto, top7

G = Path(__file__).resolve().parent.parent / "graficos"
FONTES = Path("/usr/share/fonts/opentype/fira")
CREME, TINTA, VERMELHO, CINZA, FAIXA = "#fbf7ef", "#111111", "#d7262e", "#5a5a5a", "#141414"

T = {
    "pt": dict(
        pelotao=("1º PELOTÃO", "· top 7 na caixa fechada"), uma="placa", dsh_pi=" · PI",
        ficando=("FORAM FICANDO", [("Ling-3.2-air (1 placa)", "445", "115 min"),
                                   ("DeepSeek Maya-XS · PI", "435", "136 min"),
                                   ("Hy4-Flash (parou: CPU 91 °C)", "10/12", "bugs")]),
        rodape=("amizade é amizade, mas o tabaco é separado · Fonte: RANKING.md deste repositório (18/12/2026) · "
                "top 7 com agente em caixa fechada, 1 rodada cada",
                "Régua: 75% de pico (80–85% anotado) · 1 modelo nas placas por vez · ruído ~4 pontos: 463, 462, 462 e 460 "
                "empatam · Ryū (dragão), a prova oficial de criação: Mistral 5 Nano 100/100 na régua · ilustração da equipe drujba"),
        saida="subida.png", traduzir=False,
    ),
    "en": dict(
        pelotao=("1ST PELOTON", "· top 7, sandboxed agent"), uma="GPU", dsh_pi=" · PI",
        ficando=("DROPPED BACK", [("Ling-3.2-air (1 GPU)", "445", "115 min"),
                                  ("DeepSeek Maya-XS · PI", "435", "136 min"),
                                  ("Hy4-Flash (stopped: CPU 91 °C)", "10/12", "bugs")]),
        rodape=("friendship is friendship, but tobacco is separate · Source: RANKING.md in this repo (Dec 18 2026) · "
                "top 7 with a sandboxed agent, 1 run each",
                "Rules: 75% peak (80–85% noted) · 1 model on the GPUs at a time · noise ~4 points: 463, 462, 462 and 460 "
                "are a tie · Ryū (the dragon), the official creative test: Mistral 5 Nano 100/100 under the rules · art by the drujba team"),
        titulo=("THE STUDIO CLIMB", "P4 · 12 real bugs · hidden tests · 15 min per bug · max 474"),
        dsq=("DSQ", "MAXWELL", "short 146 · Ryū 55×2 · weights deleted"),
        laco=("THE LOOP — low thinking", "27B Q5 no LoRA · pi and Hermes", "417",
              "0 full fixes · 180 min · no edits", "reads → fills 64K → summarizes → restarts"),
        saida="subida-en.png", traduzir=True,
    ),
}


def fonte(peso, tam):
    return ImageFont.truetype(str(FONTES / f"FiraSansCondensed-{peso}.otf"), tam)


def caixa(d, x0, y0, x1, y1, borda=TINTA, sombra=True):
    if sombra:
        d.rectangle((x0 + 7, y0 + 7, x1 + 7, y1 + 7), fill=TINTA)
    d.rectangle((x0, y0, x1, y1), fill=CREME, outline=borda, width=3)


def girada(im, w, h, centro, angulo, desenhar):
    """Desenha uma placa w×h numa camada própria, gira e cola centrada em `centro` (como as placas tortas do original)."""
    camada = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    desenhar(ImageDraw.Draw(camada), w, h)
    camada = camada.rotate(angulo, resample=Image.BICUBIC, expand=True)
    im.paste(camada, (centro[0] - camada.width // 2, centro[1] - camada.height // 2), camada)


def pelotao(d, t):
    x0, y0, x1, y1 = 985, 560, 1565, 872
    caixa(d, x0, y0, x1, y1)
    a, b = t["pelotao"]
    d.text((x0 + 14, y0 + 10), a, font=fonte("ExtraBold", 27), fill=TINTA)
    d.text((x0 + 14 + d.textlength(a + " ", font=fonte("ExtraBold", 27)), y0 + 10), b, font=fonte("ExtraBold", 27), fill=VERMELHO)
    d.line((x0 + 14, y0 + 48, x1 - 14, y0 + 48), fill=TINTA, width=2)
    y = y0 + 58
    for r in top7():
        nome = curto(r).upper().replace("DEEPSEEK MAYA-XS", "DEEPSEEK")
        nome += t["dsh_pi"] if nome == "DEEPSEEK" else ""
        motor = r["motor"].split(" (")[0].replace("Project ", "")
        d.text((x0 + 14, y), nome, font=fonte("Bold", 22), fill=TINTA)
        d.text((x0 + 22 + d.textlength(nome, font=fonte("Bold", 22)), y + 5), f"({motor})", font=fonte("Medium", 16), fill=CINZA)
        d.text((x1 - 90, y), f"{float(r['media']):g}", font=fonte("ExtraBold", 22), fill=TINTA, anchor="ra")
        d.text((x1 - 14, y + 4), f"{r['minutos']} min", font=fonte("Medium", 17), fill=TINTA, anchor="ra")
        y += 34


def ficando(d, t):
    x0, y0, x1, y1 = 55, 252, 488, 402
    caixa(d, x0, y0, x1, y1)
    titulo, linhas = t["ficando"]
    d.text((x0 + 14, y0 + 10), titulo, font=fonte("ExtraBold", 26), fill=TINTA)
    d.line((x0 + 14, y0 + 46, x1 - 14, y0 + 46), fill=TINTA, width=2)
    for i, (nome, nota, sub) in enumerate(linhas):
        y = y0 + 56 + i * 30
        d.text((x0 + 14, y), nome, font=fonte("Bold", 21), fill=TINTA)
        d.text((x1 - 70, y), nota, font=fonte("ExtraBold", 21), fill=TINTA, anchor="ra")
        d.text((x1 - 14, y + 3), sub, font=fonte("Medium", 16), fill=TINTA, anchor="ra")


def rodape(d, w, h, t):
    um, dois = t["rodape"]
    d.rectangle((0, 895, w, h), fill=FAIXA)
    d.text((24, 917), "ж", font=fonte("ExtraBold", 21), fill=VERMELHO)
    d.text((44, 917), um, font=fonte("Bold", 19), fill="#f2f2f2")
    d.text((24, 948), dois, font=fonte("Medium", 16), fill="#b8b8b8")


def titulo_en(im, t):
    sub, linha = t["titulo"]

    def desenhar(d, w, h):
        caixa(d, 0, 0, w, h)
        d.text((14, 6), "DRUJBA", font=fonte("Heavy", 62), fill=TINTA)
        d.text((14 + d.textlength("DRUJBA ", font=fonte("Heavy", 62)), 6), "ж", font=fonte("Heavy", 62), fill=VERMELHO)
        d.text((16, 80), sub, font=fonte("ExtraBold", 30), fill=TINTA)
        d.text((16, 120), linha, font=fonte("Bold", 18), fill=TINTA)
    girada(im, 492, 150, (298, 111), 2, desenhar)


def dsq_en(im, t):
    grande, nome, linha = t["dsq"]

    def desenhar(d, w, h):
        d.rectangle((0, 0, w, h), fill="#ffffff", outline=VERMELHO, width=5)
        d.rectangle((9, 9, w - 9, h - 9), outline=VERMELHO, width=2)
        d.text((w / 2, 16), grande, font=fonte("Heavy", 58), fill=VERMELHO, anchor="ma")
        d.text((w / 2, 82), nome, font=fonte("ExtraBold", 19), fill=TINTA, anchor="ma")
        d.text((w / 2, 107), linha, font=fonte("Medium", 13), fill=TINTA, anchor="ma")
    girada(im, 250, 134, (170, 494), 9, desenhar)


def laco_en(d, t):
    titulo, quem, nota, l1, l2 = t["laco"]
    x0, y0, x1, y1 = 563, 731, 955, 868
    caixa(d, x0, y0, x1, y1, sombra=False)
    d.text((x0 + 14, y0 + 10), "@", font=fonte("ExtraBold", 28), fill=VERMELHO)
    d.text((x0 + 44, y0 + 12), titulo, font=fonte("ExtraBold", 25), fill=TINTA)
    d.line((x0 + 14, y0 + 48, x1 - 14, y0 + 48), fill=TINTA, width=2)
    d.text((x0 + 14, y0 + 58), quem, font=fonte("Bold", 20), fill=TINTA)
    d.text((x1 - 14, y0 + 56), nota, font=fonte("ExtraBold", 22), fill=TINTA, anchor="ra")
    d.text((x0 + 14, y0 + 84), l1, font=fonte("Bold", 20), fill=TINTA)
    d.text((x0 + 14, y0 + 111), l2, font=fonte("Medium", 16), fill=TINTA)


def gerar(lang, original):
    t = T[lang]
    im = Image.open(original).convert("RGB")
    if t["traduzir"]:
        titulo_en(im, t)
        dsq_en(im, t)
    d = ImageDraw.Draw(im)
    if t["traduzir"]:
        laco_en(d, t)
    pelotao(d, t)
    ficando(d, t)
    rodape(d, *im.size, t)
    im.save(G / t["saida"], optimize=True)
    return t["saida"]


def main():
    original = G / "subida-2026-11-25.png"
    if not original.exists():
        original.write_bytes((G / "subida.png").read_bytes())
    print("ok:", ", ".join(gerar(lang, original) for lang in T))


if __name__ == "__main__":
    main()
