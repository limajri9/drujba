#!/usr/bin/env python3
"""Grade da P4 de 15/12/2026: campeão, DeepSeek Maya-XS e DeepSeek UD-IQ1_M.

Lê só resultados/ deste repositório. No B1 o arquivo conta 22 testes; a régua é 27,
e teste que não rodou conta como falha (casos/p4-2026-12-15.md).
"""
import json
from html import escape
from pathlib import Path

from estilo import FONTE_DADOS, SAIDA

BUGS = ("A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2", "B3", "B4", "B5", "B6")
TOTAIS = {"A1": 24, "A2": 19, "A3": 86, "A4": 12, "A5": 28, "A6": 49,
          "B1": 27, "B2": 3, "B3": 92, "B4": 24, "B5": 63, "B6": 47}
LINHAS = (
    ("fitqm-60.json", "Qwen4 FITQ 4.0 bpw", "Qwen4 FITQ 4.0 bpw"),
    ("dsm-60.json", "DeepSeek Maya-XS", "DeepSeek Maya-XS"),
    ("dsuc-60.json", "DeepSeek UD-IQ1_M", "DeepSeek UD-IQ1_M"),
)
FUNDO, TEXTO, TEXTO2, LINHA = "#ffffff", "#1f2328", "#59636e", "#d1d9e0"
FALHAS = (("#e8f2fb", 0), ("#c5ddf6", 1), ("#7eb6ea", 4), ("#3d7ed6", 8), ("#1a4f99", 99))
ROOT = Path(__file__).resolve().parent.parent


def cor(faltas):
    for tinta, teto in FALHAS:
        if faltas <= teto:
            return tinta
    return FALHAS[-1][0]


def ler(nome):
    bruto = json.loads((ROOT / "resultados" / nome).read_text())
    saida = {}
    for bug in BUGS:
        acertos = bruto[bug]["escondidos"][0]
        total = TOTAIS[bug]
        saida[bug] = (acertos, total, total - acertos)
    return saida


CEL_W, CEL_H, PASSO = 74, 52, 82
CARTAO_W = 448


def celula(s, x, y, acertos, total, faltas):
    tinta = cor(faltas)
    letra = "#ffffff" if faltas >= 5 else TEXTO
    s.append(f'<rect x="{x}" y="{y}" width="{CEL_W}" height="{CEL_H}" rx="6" fill="{tinta}"/>')
    s.append(f'<text x="{x + CEL_W / 2}" y="{y + 22}" font-size="16" font-weight="700" text-anchor="middle" fill="{letra}">{acertos}</text>')
    s.append(f'<text x="{x + CEL_W / 2}" y="{y + 40}" font-size="11" text-anchor="middle" fill="{letra}">/{total}</text>')


def cartao(s, x, y, titulo, corpo, titulo_cor=TEXTO):
    s.append(f'<rect x="{x}" y="{y}" width="{CARTAO_W}" height="108" rx="8" fill="#f6f8fa" stroke="{LINHA}"/>')
    s.append(f'<text x="{x + 16}" y="{y + 24}" font-size="14" font-weight="700" fill="{titulo_cor}">{escape(titulo)}</text>')
    for i, linha in enumerate(corpo):
        s.append(f'<text x="{x + 16}" y="{y + 48 + i * 18}" font-size="12.5" fill="{TEXTO2}">{escape(linha)}</text>')


def figura(idioma, series):
    pt = idioma == "pt"
    titulo = "P4 de 15/12: dois DeepSeek contra o campeão" if pt else "P4 of 15 Dec: two DeepSeek runs against the champion"
    sub = ("12 bugs, 474 testes escondidos, 15 min por bug. Célula clara: o bug fechou."
           if pt else "12 bugs, 474 hidden tests, 15 min each. A light cell closed the bug.")
    w, h = 1720, 640
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {FONTE_DADOS}>',
         f'<title>{escape(titulo)}</title>',
         f'<rect width="{w}" height="{h}" fill="{FUNDO}"/>',
         f'<text x="40" y="44" font-size="26" font-weight="700" fill="{TEXTO}">{escape(titulo)}</text>',
         f'<text x="40" y="70" font-size="15" fill="{TEXTO2}">{escape(sub)}</text>']
    x0, y0 = 220, 108
    for i, bug in enumerate(BUGS):
        s.append(f'<text x="{x0 + i * PASSO + CEL_W / 2}" y="{y0 - 14}" font-size="13" font-weight="600" text-anchor="middle" fill="{TEXTO2}">{bug}</text>')
    for r, (_, rotulo, _) in enumerate(LINHAS):
        y = y0 + r * 68
        s.append(f'<text x="{x0 - 12}" y="{y + 30}" font-size="14" text-anchor="end" fill="{TEXTO}">{escape(rotulo)}</text>')
        for i, bug in enumerate(BUGS):
            acertos, total, faltas = series[r][bug]
            celula(s, x0 + i * PASSO, y, acertos, total, faltas)
    lx, ly = 40, 330
    s.append(f'<text x="{lx}" y="{ly}" font-size="13" fill="{TEXTO2}">{"testes que faltaram" if pt else "tests missed"}</text>')
    marcas = ((0, "0"), (1, "1"), (3, "2–4"), (6, "5–8"), (12, "9+"))
    for i, (faltas, nome) in enumerate(marcas):
        x = lx + i * 92
        s.append(f'<rect x="{x}" y="{ly + 12}" width="22" height="16" rx="3" fill="{cor(faltas)}"/>')
        s.append(f'<text x="{x + 28}" y="{ly + 25}" font-size="12" fill="{TEXTO2}">{nome}</text>')
    if pt:
        cartao(s, 1232, 108, "Campeão, 463 de 474",
               ("Qwen4-35B-A3B FITQ, Maya 1.2.11, pensar medium.",
                "8 bugs inteiros, 29 min, nenhum estouro.",
                "A diferença que separa continua acima de 17 pontos."))
        cartao(s, 1232, 228, "Maya-XS, 435 de 474",
               ("DeepSeek-V4.1-Flash-1214, Maya 1.2.18, pensar high.",
                "5 bugs inteiros, 136 min. 28 abaixo do campeão.",
                "No B1, 21 de 27: cinco testes nem rodaram."))
        cartao(s, 1232, 348, "UD-IQ1_M, 417 de 474",
               ("O piso: 12 estouros, 0 linhas, 180 min.",
                "Engram no SSD e cache de experts nas duas placas.",
                "No Ryū, 55 de 100: nenhum dragão, 45 min."))
    else:
        cartao(s, 1232, 108, "Champion, 463 of 474",
               ("Qwen4-35B-A3B FITQ, Maya 1.2.11, medium thinking.",
                "8 bugs closed, 29 min, no timeout.",
                "A gap under 17 points stays inside the noise."))
        cartao(s, 1232, 228, "Maya-XS, 435 of 474",
               ("DeepSeek-V4.1-Flash-1214, Maya 1.2.18, high thinking.",
                "5 bugs closed, 136 min. 28 behind the champion.",
                "B1 is 21 of 27: five tests never started."))
        cartao(s, 1232, 348, "UD-IQ1_M, 417 of 474",
               ("The floor: 12 timeouts, 0 lines, 180 min.",
                "Engram on the SSD, expert cache on both GPUs.",
                "Ryū score 55 of 100: no dragon, 45 min."))
    fonte = "Fonte: resultados/fitqm-60.json, resultados/dsm-60.json, resultados/dsuc-60.json e casos/p4-2026-12-15.md" if pt \
        else "Source: resultados/fitqm-60.json, resultados/dsm-60.json, resultados/dsuc-60.json and casos/p4-2026-12-15.md"
    s.append(f'<text x="40" y="610" font-size="13" fill="{TEXTO2}">{escape(fonte)}</text>')
    s.append("</svg>")
    return "\n".join(s)


def main():
    series = [ler(nome) for nome, _, _ in LINHAS]
    for idioma in ("pt", "en"):
        nome = "p4-2026-12-15-desafios-ptbr.svg" if idioma == "pt" else "p4-2026-12-15-desafios-en.svg"
        (SAIDA / nome).write_text(figura(idioma, series))
        print(nome)


if __name__ == "__main__":
    main()
