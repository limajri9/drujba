#!/usr/bin/env python3
"""Placar da P4 inteira em 17/12/2026: os 7 melhores na régua atual (caixa fechada ◆), em pt-BR e em inglês.

Mesmo desenho do placar de 11/12 (barra do piso 417, bugs inteiros, minutos). Lê só resultados/<rótulo>-60.json
(gerados por scripts/montar.py). Rodar (o matplotlib não está no python do sistema):
    uv run --no-project --with matplotlib python scripts/grafico_p4_2026_12_17.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS, SAIDA = RAIZ / "resultados", RAIZ / "graficos"

# Superfície clara e paleta categórica do drujba (scripts/estilo.py), as mesmas do placar de 11/12.
FUNDO, TEXTO, TEXTO2, GRADE = "#ffffff", "#1f2328", "#59636e", "#d1d9e0"
EM_USO, CANDIDATO, APOSENTADO = "#257de0", "#f47230", "#8c959f"
PISO, MAXIMO = 417, 474

plt.rcParams.update({"font.family": "Fira Sans", "font.size": 10, "text.color": TEXTO, "axes.edgecolor": GRADE,
                     "axes.labelcolor": TEXTO2, "xtick.color": TEXTO2, "ytick.color": TEXTO, "figure.dpi": 200})

# rótulo -> (nome curto, papel). Ordem: nota, depois bugs inteiros, depois minutos (calculada abaixo).
MODELOS = {
    "fitqm": ("Qwen4 35B-A3B FITQ 4.0 bpw · Maya", EM_USO),
    "sigb": ("Signal 2 Flash Gyro-S · Strata", EM_USO),
    "q4b": ("Qwen4 35B-A3B IQ3_XXS · llama.cpp", APOSENTADO),
    "swc": ("Qwen4 35B-A3B Swift · llama.cpp", CANDIDATO),
    "atc": ("Qwen4 35B-A3B Atomic {unc} · llama.cpp", EM_USO),
    "dshm2": ("DeepSeek V4.1 Flash Maya-XS · {dsh}", CANDIDATO),
    "dsm": ("DeepSeek V4.1 Flash Maya-XS · {pi}", CANDIDATO),
}

T = {
    "pt": dict(
        unc="sem censura", dsh="agente DSH", pi="agente pi",
        t1="P4 de 17/12/2026: os 7 melhores na régua atual",
        s1="12 bugs reais de dois repositórios · 474 testes escondidos · 15 min por bug · agente em caixa fechada\n"
           "duas RTX 5060 Ti 16 GB · um modelo por vez · agente pi (DeepSeek também no DSH), pensar medium (DeepSeek: high)",
        p_nota="Testes escondidos que passaram\n(a barra começa no piso, 417)",
        p_int="Bugs resolvidos\npor inteiro (de 12)", p_min="Minutos\n(soma dos bugs)",
        leg=("em uso na casa", "candidato", "substituído pelo FITQ"),
        ruido="Ruído medido: cerca de 4 pontos por rodada. 463, 462 e 460 estão empatados; cada configuração rodou uma vez.",
        nota="Todas na caixa fechada (desde 03/12). Fora do gráfico: rodadas antes de 24/11 (outras condições), parciais e as que travaram no piso.",
        fonte="Fonte: github.com/limajri9/drujba, RANKING.md e resultados/*.json",
    ),
    "en": dict(
        unc="uncensored", dsh="DSH agent", pi="pi agent",
        t1="P4, Dec 17 2026: the top 7 under the current rules",
        s1="12 real bugs from two repositories · 474 hidden tests · 15 min per bug · sandboxed agent\n"
           "two RTX 5060 Ti 16 GB · one model at a time · pi agent (DeepSeek also on DSH), medium thinking (DeepSeek: high)",
        p_nota="Hidden tests passed\n(bars start at the 417 floor)",
        p_int="Bugs fully fixed\n(of 12)", p_min="Minutes\n(sum over bugs)",
        leg=("in use at home", "candidate", "replaced by FITQ"),
        ruido="Measured noise: about 4 points per run. 463, 462 and 460 are a tie; each setup ran once.",
        nota="All in the sandbox (since Dec 3). Not shown: runs before Nov 24 (other conditions), partial runs and runs stuck at the floor.",
        fonte="Source: github.com/limajri9/drujba, RANKING.md and resultados/*.json",
    ),
}


def ler(rot):
    d = json.loads((RESULTADOS / f"{rot}-60.json").read_text())
    if len(d) != 12:
        raise ValueError(f"{rot}: {len(d)} bugs, o placar só aceita rodadas inteiras")
    return dict(nota=sum(v["escondidos"][0] for v in d.values()),
                inteiros=sum(0 < v["escondidos"][1] == v["escondidos"][0] for v in d.values()),
                minutos=sum(v["seg"] for v in d.values()) / 60)


def decimal(x, lang):
    s = f"{x:.1f}"
    return s.replace(".", ",") if lang == "pt" else s


def eixo_limpo(ax, n):
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRADE, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks([])


def placar(lang):
    t = T[lang]
    linhas = [dict(nome=nome.format(**t), cor=cor, **ler(rot)) for rot, (nome, cor) in MODELOS.items()]
    linhas.sort(key=lambda l: (-l["nota"], -l["inteiros"], l["minutos"]))
    fig = plt.figure(figsize=(8, 4.5), facecolor=FUNDO)
    fig.text(0.03, 0.95, t["t1"], fontsize=15, weight="bold", va="top")
    fig.text(0.03, 0.885, t["s1"], fontsize=8.2, color=TEXTO2, va="top", linespacing=1.35)
    eixos = [fig.add_axes([x, 0.22, w, 0.50]) for x, w in zip((0.335, 0.65, 0.825), (0.26, 0.15, 0.16))]
    for ax in eixos:
        eixo_limpo(ax, len(linhas))
    for y, l in zip(range(len(linhas) - 1, -1, -1), linhas):
        estilo = dict(color=l["cor"], height=0.56, linewidth=0)
        eixos[0].text(-0.03, y, l["nome"], ha="right", va="center", transform=eixos[0].get_yaxis_transform(),
                      fontsize=7.8, weight="bold" if y == len(linhas) - 1 else "normal")
        eixos[0].barh(y, l["nota"] - PISO, left=PISO, **estilo)
        eixos[0].text(l["nota"] + 0.8, y, str(l["nota"]), va="center", fontsize=8.6, weight="bold")
        eixos[1].barh(y, l["inteiros"], **estilo)
        eixos[1].text(l["inteiros"] + 0.25, y, str(l["inteiros"]), va="center", fontsize=8.6, weight="bold")
        eixos[2].barh(y, l["minutos"], **estilo)
        eixos[2].text(l["minutos"] + 2, y, decimal(l["minutos"], lang), va="center", fontsize=8.6, weight="bold")
    eixos[0].set_xlim(PISO, MAXIMO + 6)
    eixos[0].set_xticks([417, 430, 440, 450, 460, 474])
    eixos[1].set_xlim(0, 13.5)
    eixos[1].set_xticks([0, 4, 8, 12])
    eixos[2].set_xlim(0, 160)
    eixos[2].set_xticks([0, 30, 60, 90, 120])
    for ax, titulo in zip(eixos, (t["p_nota"], t["p_int"], t["p_min"])):
        ax.set_title(titulo, fontsize=8, color=TEXTO2, loc="left", pad=6, linespacing=1.2)
        ax.tick_params(axis="x", labelsize=7.5)
    fig.legend(handles=[Patch(color=c, label=r) for c, r in zip((EM_USO, CANDIDATO, APOSENTADO), t["leg"])],
               loc="lower left", bbox_to_anchor=(0.335, 0.115), ncol=3, frameon=False, fontsize=8)
    fig.text(0.03, 0.085, t["ruido"], fontsize=7.8, color=TEXTO)
    fig.text(0.03, 0.055, t["nota"], fontsize=7.8, color=TEXTO)
    fig.text(0.03, 0.02, t["fonte"], fontsize=7.5, color=TEXTO2)
    return fig


def main():
    for lang, sufixo in (("pt", "ptbr"), ("en", "en")):
        fig = placar(lang)
        saida = SAIDA / f"p4-2026-12-17-placar-top7-{sufixo}.png"
        fig.savefig(saida, facecolor=FUNDO, metadata={"Software": None})
        plt.close(fig)
        print(saida.name)


if __name__ == "__main__":
    main()
