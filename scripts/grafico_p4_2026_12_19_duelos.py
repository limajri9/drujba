#!/usr/bin/env python3
"""Duelos da P4 em 19/12/2026: os seis primeiros em caixa fechada (◆), dois a dois (1º × 2º, 3º × 4º, 5º × 6º).

Pedido do Lima (19/12), inspirado num quadro "modelo A vs modelo B" de linhas medidas e coluna de diferença.
A ordem sai dos dados: rodadas inteiras (12 bugs) em caixa fechada, por nota, depois bugs inteiros, depois minutos.
Lê só resultados/<rótulo>-60.json (gerados por scripts/montar.py). Rodar (o matplotlib não está no python do sistema):
    uv run --no-project --with matplotlib python scripts/grafico_p4_2026_12_19_duelos.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS, SAIDA = RAIZ / "resultados", RAIZ / "graficos"

# Superfície escura e paleta categórica do drujba (scripts/estilo.py, modo escuro); cor = papel na casa, nunca posição.
FUNDO, CARTAO, BORDA = "#0d1117", "#161b22", "#3d444d"
TEXTO, TEXTO2 = "#f0f6fc", "#9198a1"
EM_USO, CANDIDATO, SAIU = "#338ced", "#e76624", "#9198a1"
CURTA = ("A1", "A3", "A4", "B6")
RUIDO = 10   # abaixo disto a nota não se distingue (RANKING.md: 10 a 17 pontos)

# rótulo -> (nome, variante · motor, papel). Só os rótulos que podem cair entre os seis; outro rótulo no topo para o script.
MODELOS = {
    "fitqm": ("Qwen4 FITQ", "4.0 bpw · Maya", EM_USO),
    "sigb": ("Signal 2", "Gyro-S · Strata", SAIU),
    "m5n": ("Mistral 5 Nano", "Maya-M · Maya", CANDIDATO),
    "q4b": ("Qwen4 IQ3_XXS", "GSQ-RCO · llama.cpp", SAIU),
    "swc": ("Qwen4 Swift", "GSQ-RCO · llama.cpp", CANDIDATO),
    "gli15": ("Glimmer 1.5 30B", "Q4_K_XL · llama.cpp", CANDIDATO),
    "gli15h": ("Glimmer 1.5 30B", "high · llama.cpp", CANDIDATO),
    "atc": ("Qwen4 Atomic", "IQ4_XS · llama.cpp", EM_USO),
}

T = {
    "pt": dict(
        kicker="DRUJBA · P4 · 19/12/2026 · MESMA CAIXA FECHADA, MESMOS BUGS, MESMO AVALIADOR",
        titulo="Os seis primeiros da P4, dois a dois",
        sub="12 bugs reais · 474 testes escondidos · 15 min por bug · duas RTX 5060 Ti 16 GB · agente pi, pensar medium (Glimmer 1.5: high)",
        duelo="{a}º × {b}º", linhas=(
            ("P4 inteira", "de 474 · piso 417"),
            ("Bugs inteiros", "de 12"),
            ("Repositório A", "A1–A6 · de {}"),
            ("Repositório B", "B1–B6 · de {}"),
            ("P4 curta", "A1 A3 A4 B6 · de 169"),
            ("Minutos", "soma dos 12 bugs"),
            ("Estouros", "bateram nos 15 min"),
        ),
        delta="diferença", ruido="ruído", empate="empate", bug=("bug", "bugs"),
        rapido="{}× mais rápido", lento="{}× mais lento", parecido="parecido",
        leg=("em uso na casa", "candidato", "saiu da casa"),
        rod1=("Ordem: nota, depois bugs inteiros, depois minutos. Rodadas iguais variam cerca de 4 pontos: diferença de nota "
              "abaixo de 10 é ruído (marcada \"ruído\").\nUma rodada por modelo. Signal 2 (19/12) e IQ3_XXS (11/12) saíram "
              "da casa e continuam no ranking. Diferença = 1º menos 2º (3º menos 4º, 5º menos 6º)."),
        fonte="Fonte: github.com/limajri9/drujba, RANKING.md e resultados/*.json",
    ),
    "en": dict(
        kicker="DRUJBA · P4 · 2026-12-19 · SAME SANDBOX, SAME BUGS, SAME GRADER",
        titulo="The P4 top six, head to head",
        sub="12 real bugs · 474 hidden tests · 15 min per bug · two RTX 5060 Ti 16 GB · pi agent, medium thinking (Glimmer 1.5: high)",
        duelo="#{a} vs #{b}", linhas=(
            ("Full P4", "of 474 · floor 417"),
            ("Bugs fully fixed", "of 12"),
            ("Repository A", "A1–A6 · of {}"),
            ("Repository B", "B1–B6 · of {}"),
            ("Short P4", "A1 A3 A4 B6 · of 169"),
            ("Minutes", "sum over 12 bugs"),
            ("Timeouts", "hit the 15 min cap"),
        ),
        delta="difference", ruido="noise", empate="tie", bug=("bug", "bugs"),
        rapido="{}× faster", lento="{}× slower", parecido="similar",
        leg=("in use at home", "candidate", "left the house"),
        rod1=("Order: score, then bugs fully fixed, then minutes. Repeated runs vary about 4 points: a score gap under 10 is "
              "noise (marked \"noise\").\nOne run per model. Signal 2 (Dec 19) and IQ3_XXS (Dec 11) left the house and stay "
              "in the ranking. Difference = #1 minus #2 (#3 minus #4, #5 minus #6)."),
        fonte="Source: github.com/limajri9/drujba, RANKING.md and resultados/*.json",
    ),
}


def medir(rot, d):
    def soma(bugs, i=0):
        return sum(d[b]["escondidos"][i] for b in bugs)
    a, b = [k for k in d if k.startswith("A")], [k for k in d if k.startswith("B")]
    return dict(rot=rot, nota=soma(d), inteiros=sum(0 < v["escondidos"][1] == v["escondidos"][0] for v in d.values()),
                repo_a=soma(a), max_a=soma(a, 1), repo_b=soma(b), max_b=soma(b, 1), curta=soma(CURTA),
                minutos=sum(v["seg"] for v in d.values()) / 60, estouros=sum(bool(v["estouro"]) for v in d.values()))


def seis():
    """As rodadas inteiras em caixa fechada, ordenadas; devolve as seis primeiras."""
    todas = []
    for f in RESULTADOS.glob("*-60.json"):
        d = json.loads(f.read_text())
        if len(d) == 12 and all("caixa" in v for v in d.values()):
            todas.append(medir(f.name.removesuffix("-60.json"), d))
    todas.sort(key=lambda m: (-m["nota"], -m["inteiros"], m["minutos"]))
    topo = todas[:6]
    falta = [m["rot"] for m in topo if m["rot"] not in MODELOS]
    if falta:
        raise SystemExit(f"rótulo sem nome no MODELOS: {falta}")
    return topo


def num(x, lang, casas=0):
    s = f"{x:.{casas}f}"
    return s.replace(".", ",") if lang == "pt" else s


def diferenca(chave, a, b, t, lang):
    """Texto da coluna de diferença: sempre o primeiro menos o segundo; minutos vira razão."""
    if chave == "minutos":
        r = max(a, b) / min(a, b)
        if r < 1.1:
            return t["parecido"]
        return (t["rapido"] if a < b else t["lento"]).format(num(r, lang, 1))
    dif = a - b
    if dif == 0:
        return t["empate"]
    s = f"{dif:+d}".replace("-", "−")
    if chave == "nota" and abs(dif) < RUIDO:
        s += f" · {t['ruido']}"
    if chave == "inteiros":
        s += f" {t['bug'][abs(dif) != 1]}"
    return s


def quadro(lang):
    t = T[lang]
    topo = seis()
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=FUNDO)
    fig.text(0.035, 0.955, t["kicker"], fontsize=11.5, color=TEXTO2, weight="bold", va="top")
    fig.text(0.035, 0.915, t["titulo"], fontsize=27, color=TEXTO, weight="bold", va="top")
    fig.text(0.035, 0.845, t["sub"], fontsize=13, color=TEXTO2, va="top")
    chaves = ("nota", "inteiros", "repo_a", "repo_b", "curta", "minutos", "estouros")
    larg, gap, x0, y_base, alt = 0.305, 0.0125, 0.035, 0.175, 0.625
    for k in range(3):
        a, b = topo[2 * k], topo[2 * k + 1]
        x = x0 + k * (larg + gap)
        fig.patches.append(FancyBboxPatch((x, y_base), larg, alt, boxstyle="round,pad=0,rounding_size=0.012",
                                          transform=fig.transFigure, facecolor=CARTAO, edgecolor=BORDA, linewidth=1))
        topo_y = y_base + alt
        fig.text(x + 0.012, topo_y - 0.022, t["duelo"].format(a=2 * k + 1, b=2 * k + 2), fontsize=13, color=TEXTO2,
                 weight="bold", va="top")
        direita = x + larg - 0.012
        colunas = (x + 0.012, x + 0.104, x + 0.178, direita)   # métrica, 1º, 2º, diferença (alinhada à direita)
        for col, m in zip(colunas[1:3], (a, b)):
            nome, motor, cor = MODELOS[m["rot"]]
            fig.text(col, topo_y - 0.062, nome, fontsize=10.5, color=cor, weight="bold", va="top")
            fig.text(col, topo_y - 0.092, motor, fontsize=8, color=TEXTO2, va="top")
        fig.text(direita, topo_y - 0.062, t["delta"].upper(), fontsize=9, color=TEXTO2, weight="bold",
                 va="top", ha="right")
        passo = 0.064
        y = topo_y - 0.160
        for (rot_linha, sub), chave in zip(t["linhas"], chaves):
            fig.lines.append(plt.Line2D([x + 0.008, x + larg - 0.008], [y + 0.022, y + 0.022], color=BORDA,
                                        linewidth=0.6, transform=fig.transFigure))
            maximo = {"repo_a": a["max_a"], "repo_b": a["max_b"]}.get(chave, "")
            fig.text(colunas[0], y, rot_linha, fontsize=11.5, color=TEXTO, weight="bold", va="center")
            fig.text(colunas[0], y - 0.024, sub.format(maximo), fontsize=7.6, color=TEXTO2, va="center")
            for col, m in zip(colunas[1:3], (a, b)):
                v = m[chave]
                fig.text(col, y - 0.006, num(v, lang, 1) if chave == "minutos" else str(v), fontsize=14,
                         color=TEXTO, weight="bold", va="center", family="Fira Mono")
            fig.text(direita, y - 0.006, diferenca(chave, a[chave], b[chave], t, lang), fontsize=9.5,
                     color=TEXTO, weight="bold", va="center", ha="right", family="Fira Mono")
            y -= passo
    # legenda: cor = papel na casa
    lx = 0.035
    for cor, rot_leg in zip((EM_USO, CANDIDATO, SAIU), t["leg"]):
        fig.patches.append(FancyBboxPatch((lx, 0.128), 0.010, 0.018, boxstyle="round,pad=0,rounding_size=0.003",
                                          transform=fig.transFigure, facecolor=cor, linewidth=0))
        fig.text(lx + 0.015, 0.137, rot_leg, fontsize=10, color=TEXTO, va="center")
        lx += 0.015 + 0.0062 * len(rot_leg) + 0.03
    fig.text(0.035, 0.105, t["rod1"], fontsize=9.6, color=TEXTO2, va="top", linespacing=1.45)
    fig.text(0.035, 0.03, t["fonte"], fontsize=9, color=TEXTO2, va="bottom")
    return fig


def main():
    plt.rcParams.update({"font.family": "Fira Sans"})
    for lang, sufixo in (("pt", "ptbr"), ("en", "en")):
        fig = quadro(lang)
        saida = SAIDA / f"p4-2026-12-19-duelos-{sufixo}.png"
        fig.savefig(saida, facecolor=FUNDO, metadata={"Software": None})
        plt.close(fig)
        print(saida.name)


if __name__ == "__main__":
    main()
