#!/usr/bin/env python3
"""Gera os gráficos da página inicial (graficos/*.svg) a partir de RANKING.md e resultados-mac/*.json.

Só lê o que já está no repositório: nada de fora entra nos gráficos. Cada gráfico sai em duas versões,
clara e escura, para o <picture> do README seguir o tema de quem lê.

    python3 scripts/graficos.py
"""
import json
from html import escape
from pathlib import Path

R = Path(__file__).resolve().parent.parent
SAIDA = R / "graficos"
PISO, MAX_CURTA = 145, 169  # piso: testes escondidos que já passam sem mexer em nada (validado nos commits dos bugs)

TEMAS = {
    "claro": dict(fundo="#ffffff", texto="#1f2328", texto2="#59636e", grade="#d1d9e0",
                  estacao="#257de0", notebook="#f47230"),
    "escuro": dict(fundo="#0d1117", texto="#f0f6fc", texto2="#9198a1", grade="#3d444d",
                   estacao="#338ced", notebook="#e76624"),
}
FONTE = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif\""


def ler_ranking():
    linhas = []
    for l in (R / "RANKING.md").read_text().splitlines():
        c = [x.strip() for x in l.split("|")]
        if len(c) < 12 or not c[1].isdigit():
            continue
        linhas.append(dict(modelo=c[2], motor=c[3], pensar=c[5], agente=c[6], media=c[8], minutos=c[10], curta=c[11]))
    return linhas


def media_min(txt):
    v = [float(x) for x in txt.split("/")]
    return sum(v) / len(v)


def rotulo(r):
    m = r["modelo"]
    m = m.replace(" (ISTA GSQ-RCO)", "")
    extra = []
    if r["agente"].lower() != "pi":
        extra.append(r["agente"])
    pensar = {"medium": None, "high": "pensar alto", "desligado": "sem pensar", "low": "pensar baixo",
              "medium→high": "pensar médio→alto"}.get(r["pensar"], f"pensar {r['pensar']}")
    if pensar:
        extra.append(pensar)
    return m + (f" ({', '.join(extra)})" if extra else "")


def svg_abre(w, h, tema, titulo, desc):
    t = TEMAS[tema]
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-labelledby="t d" {FONTE}>',
            f'<title id="t">{escape(titulo)}</title><desc id="d">{escape(desc)}</desc>',
            f'<rect width="{w}" height="{h}" fill="{t["fundo"]}"/>']


def barra(x, y, w, h, cor):
    """Barra horizontal ancorada à esquerda, com a ponta de dado (direita) arredondada em 4px."""
    r = min(4, w / 2, h / 2)
    if w <= 0:
        return ""
    return (f'<path d="M{x},{y} H{x + w - r} Q{x + w},{y} {x + w},{y + r} V{y + h - r} '
            f'Q{x + w},{y + h} {x + w - r},{y + h} H{x} Z" fill="{cor}"/>')


def grafico_curta(tema):
    t = TEMAS[tema]
    rk = [r for r in ler_ranking() if r["curta"].isdigit() and int(r["curta"]) >= PISO
          and "DESCLASSIFICADO" not in r["modelo"] and "TRAVOU" not in r["modelo"]]
    itens = [dict(nome=rotulo(r), nota=int(r["curta"]), onde="estacao") for r in rk]
    for arq, nome in (("minicpm-v47-35b-int4-mac.json", "MiniCPM-V 4.7 35B, experts int4"),
                      ("inkling-2-mini-mac.json", "Inkling 2 Mini")):
        d = json.loads((R / "resultados-mac" / arq).read_text())
        itens.append(dict(nome=nome + " (notebook 24 GB)", nota=sum(v["escondidos"][0] for v in d.values()), onde="notebook"))
    itens.sort(key=lambda i: (-i["nota"], i["onde"] != "estacao", i["nome"]))

    W, ESQ, LARG, LIN, BAR = 900, 400, 400, 24, 14
    TOPO = 112
    H = TOPO + LIN * len(itens) + 86
    escala = LARG / (MAX_CURTA - PISO)
    s = svg_abre(W, H, tema, "P4 curta: pontos acima do piso",
                 "Nota de cada modelo nos quatro bugs que mais separam (máximo 169). A barra começa no piso de 145, "
                 "o que os testes escondidos já dão sem nenhuma correção.")
    s.append(f'<text x="24" y="34" font-size="19" font-weight="600" fill="{t["texto"]}">P4 curta: o que cada modelo conquista acima do piso</text>')
    s.append(f'<text x="24" y="58" font-size="13" fill="{t["texto2"]}">4 bugs reais, testes escondidos, 15 min por bug. Máximo 169. A barra começa em 145: '
             f'é o que passa sem mexer em nada.</text>')
    # legenda
    lx = 24
    for chave, txt in (("estacao", "estação: 2× RTX 5060 Ti 16 GB"), ("notebook", "notebook: MacBook Pro M5 Pro 24 GB, sem placa de vídeo")):
        s.append(f'<rect x="{lx}" y="74" width="12" height="12" rx="3" fill="{t[chave]}"/>')
        s.append(f'<text x="{lx + 18}" y="85" font-size="13" fill="{t["texto"]}">{escape(txt)}</text>')
        lx += 18 + 7.2 * len(txt) + 24
    # grade e eixo
    base_y = TOPO + LIN * len(itens)
    for v in range(PISO, MAX_CURTA + 1, 6):
        x = ESQ + (v - PISO) * escala
        s.append(f'<line x1="{x:.1f}" y1="{TOPO - 6}" x2="{x:.1f}" y2="{base_y}" stroke="{t["grade"]}" stroke-width="1"/>')
        s.append(f'<text x="{x:.1f}" y="{base_y + 18}" font-size="12" text-anchor="middle" fill="{t["texto2"]}">{v}</text>')
    s.append(f'<text x="{ESQ + LARG / 2}" y="{base_y + 40}" font-size="12" text-anchor="middle" fill="{t["texto2"]}">'
             f'testes escondidos que passam (de 169)</text>')
    for k, i in enumerate(itens):
        y = TOPO + k * LIN + (LIN - BAR) / 2
        w = (i["nota"] - PISO) * escala
        nome = i["nome"] if len(i["nome"]) <= 58 else i["nome"][:56] + "…"
        s.append(f'<g><title>{escape(i["nome"])}: {i["nota"]} de 169 (+{i["nota"] - PISO} acima do piso)</title>')
        s.append(f'<text x="{ESQ - 10}" y="{y + BAR - 2}" font-size="12.5" text-anchor="end" fill="{t["texto"]}">{escape(nome)}</text>')
        s.append(barra(ESQ, y, w, BAR, t[i["onde"]]))
        s.append(f'<text x="{ESQ + w + 6:.1f}" y="{y + BAR - 2}" font-size="12.5" fill="{t["texto"]}">{i["nota"]}</text></g>')
    s.append(f'<text x="24" y="{H - 28}" font-size="11.5" fill="{t["texto2"]}">Uma rodada por modelo: duas rodadas iguais já variaram até 8 pontos na P4 inteira.</text>')
    s.append(f'<text x="24" y="{H - 12}" font-size="11.5" fill="{t["texto2"]}">Fora do gráfico: rodadas que travaram e o modelo desclassificado (ver RANKING.md).</text>')
    s.append("</svg>")
    return "\n".join(s)


# posição do rótulo de cada ponto (dx, dy, âncora), escolhida à mão para não colidir
POS = {
    "Signal 2": (-10, 4, "end"), "Flash IQ3_S": (10, 4, "start"), "27B Q5 guardião": (10, -2, "start"),
    "27B Q5 + LoRA think-pi": (10, 14, "start"), "27B Q5 + LoRA hermes (agente Hermes)": (-10, 4, "end"),
    "Hy4-Flash": (10, 4, "start"), "27B Q4": (10, 4, "start"), "27B Q4 + LoRA pi-adapted": (10, 4, "start"),
    "27B Q5 (agente Hermes)": (-10, 4, "end"),
}


def curto(r):
    m, a = r["modelo"], r["agente"]
    if m.startswith("Signal 2"): return "Signal 2"
    if m.startswith("Qwen3.8-Flash-Next IQ3_S"): return "Flash IQ3_S"
    if m.startswith("GUARDIÃO"): return "27B Q5 guardião"
    if m.startswith("Hy4"): return "Hy4-Flash"
    q = "Q5" if "Q5" in m else "Q4"
    lora = m.split("+ ")[1] if "+ " in m else ""
    nome = f"27B {q}" + (f" + {lora}" if lora else "")
    return nome + (" (agente Hermes)" if a == "Hermes" else "")


def grafico_entrega(tema):
    t = TEMAS[tema]
    pts = [dict(nome=curto(r), media=float(r["media"]), min=media_min(r["minutos"]), rodadas=r["media"])
           for r in ler_ranking() if r["media"] not in ("—", "") and "TRAVOU" not in r["modelo"]]
    W, H = 900, 490
    X0, X1, Y0, Y1 = 90, 860, 100, 400
    XMAX, YMIN, YMAX = 160, 440, 462
    sx = lambda v: X0 + v / XMAX * (X1 - X0)
    sy = lambda v: Y1 - (v - YMIN) / (YMAX - YMIN) * (Y1 - Y0)
    s = svg_abre(W, H, tema, "P4 inteira: entrega contra tempo",
                 "Média da P4 inteira (12 bugs, máximo 474) contra os minutos gastos. Melhor é alto e à esquerda.")
    s.append(f'<text x="24" y="34" font-size="19" font-weight="600" fill="{t["texto"]}">P4 inteira: quanto entrega e quanto demora</text>')
    s.append(f'<text x="24" y="58" font-size="13" fill="{t["texto2"]}">12 bugs reais, máximo 474. Média das rodadas (duas, quando houve). '
             f'Melhor fica no alto e à esquerda.</text>')
    for v in range(YMIN, YMAX + 1, 4):
        y = sy(v)
        s.append(f'<line x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}" stroke="{t["grade"]}" stroke-width="1"/>')
        s.append(f'<text x="{X0 - 8}" y="{y + 4:.1f}" font-size="12" text-anchor="end" fill="{t["texto2"]}">{v}</text>')
    for v in range(0, XMAX + 1, 20):
        x = sx(v)
        s.append(f'<text x="{x:.1f}" y="{Y1 + 20}" font-size="12" text-anchor="middle" fill="{t["texto2"]}">{v}</text>')
    s.append(f'<line x1="{X0}" y1="{Y1}" x2="{X1}" y2="{Y1}" stroke="{t["texto2"]}" stroke-width="1"/>')
    s.append(f'<text x="{(X0 + X1) / 2}" y="{Y1 + 44}" font-size="12" text-anchor="middle" fill="{t["texto2"]}">minutos para os 12 bugs (limite: 15 por bug)</text>')
    s.append(f'<text transform="translate(28 {(Y0 + Y1) / 2}) rotate(-90)" font-size="12" text-anchor="middle" fill="{t["texto2"]}">média de testes escondidos (de 474)</text>')
    for p in pts:
        x, y = sx(p["min"]), sy(p["media"])
        dx, dy, anc = POS.get(p["nome"], (10, 4, "start"))
        s.append(f'<g><title>{escape(p["nome"])}: média {p["media"]:.1f} de 474 em {p["min"]:.0f} min</title>')
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{t["estacao"]}" stroke="{t["fundo"]}" stroke-width="2"/>')
        s.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" font-size="12.5" text-anchor="{anc}" fill="{t["texto"]}">{escape(p["nome"])}</text></g>')
    s.append(f'<text x="24" y="{H - 12}" font-size="11.5" fill="{t["texto2"]}">Estação com 2× RTX 5060 Ti 16 GB, agente pi salvo indicação. '
             f'Rodadas que travaram ficam fora (ver RANKING.md).</text>')
    s.append("</svg>")
    return "\n".join(s)


def main():
    SAIDA.mkdir(exist_ok=True)
    for tema in TEMAS:
        (SAIDA / f"p4-curta-{tema}.svg").write_text(grafico_curta(tema))
        (SAIDA / f"entrega-tempo-{tema}.svg").write_text(grafico_entrega(tema))
    print("ok:", ", ".join(sorted(p.name for p in SAIDA.glob("*.svg"))))


if __name__ == "__main__":
    main()
