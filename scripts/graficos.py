#!/usr/bin/env python3
"""Gera os gráficos da página inicial (graficos/*.svg) a partir de RANKING.md e resultados-mac/*.json.

Só lê o que já está no repositório: nada de fora entra nos gráficos. Cada gráfico sai em duas versões,
clara e escura, para o <picture> do README seguir o tema de quem lê.

    python3 scripts/graficos.py
"""
from html import escape

from estilo import (FONTE_DADOS as FONTE, MAX_CURTA, PISO_CURTA as PISO, SAIDA, SERIE, SUPERFICIE, curto, media_minutos,
                    notebook, ranking as ler_ranking, tem_nota)

# tema = superfície do padrão + as duas primeiras cores da série (estação, notebook)
TEMAS = {t: dict(SUPERFICIE[t], estacao=SERIE[t][0], notebook=SERIE[t][1]) for t in SUPERFICIE}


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
    rk = [r for r in ler_ranking() if r["grupo"] in ("pelotão", "só a curta")]
    itens = [dict(nome=rotulo(r) + (" ✱" if r["antiga"] else ""), nota=float(r["curta"]), onde="estacao") for r in rk]
    itens += [dict(nome=m["nome"] + " (notebook 24 GB)", nota=m["curta"], onde="notebook") for m in notebook()]
    itens.sort(key=lambda i: (-i["nota"], i["onde"] != "estacao", i["nome"]))

    W, ESQ, LARG, LIN, BAR = 900, 400, 400, 24, 14
    TOPO = 112
    H = TOPO + LIN * len(itens) + 112
    escala = LARG / (MAX_CURTA - PISO)
    s = svg_abre(W, H, tema, "P4 curta: pontos acima do piso",
                 "Nota de cada modelo nos quatro bugs da P4 curta (máximo 169). A barra começa no piso de 144, "
                 "o que deram as duas rodadas que não editaram nada.")
    s.append(f'<text x="24" y="34" font-size="19" font-weight="600" fill="{t["texto"]}">P4 curta: o que cada modelo conquista acima do piso</text>')
    s.append(f'<text x="24" y="58" font-size="13" fill="{t["texto2"]}">4 bugs reais, testes escondidos, 15 min por bug. Máximo 169. A barra começa em 144: '
             f'o que deram as rodadas sem nenhuma edição.</text>')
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
        delta = i["nota"] - PISO
        conta = f"+{delta:g} acima do piso" if delta >= 0 else f"{-delta:g} abaixo do piso"
        s.append(f'<g><title>{escape(i["nome"])}: {i["nota"]:g} de 169 ({conta})</title>')
        s.append(f'<text x="{ESQ - 10}" y="{y + BAR - 2}" font-size="12.5" text-anchor="end" fill="{t["texto"]}">{escape(nome)}</text>')
        if w > 0:
            s.append(barra(ESQ, y, w, BAR, t[i["onde"]]))
            nx = ESQ + w + 6
        else:
            nx = ESQ + 6
        s.append(f'<text x="{nx:.1f}" y="{y + BAR - 2}" font-size="12.5" fill="{t["texto"]}">{i["nota"]:g}</text></g>')
    s.append(f'<text x="24" y="{H - 44}" font-size="11.5" fill="{t["texto2"]}">✱ = ao menos uma rodada nas condições antigas (antes de 24/11 17h30). Com duas rodadas, a média. Poucos pontos de diferença são ruído.</text>')
    s.append(f'<text x="24" y="{H - 28}" font-size="11.5" fill="{t["texto2"]}">Fora do gráfico: as rodadas que travaram (144, o piso) e o modelo desclassificado (ver RANKING.md).</text>')
    s.append(f'<text x="24" y="{H - 12}" font-size="11.5" fill="{t["texto2"]}">Abaixo do piso, sem barra: Dory 138 e MiniCPM5 112.</text>')
    s.append("</svg>")
    return "\n".join(s)


# posição do rótulo de cada ponto (dx, dy, âncora), escolhida à mão para não colidir
POS = {
    "Signal 2": (-16, -12, "end"), "Signal 2 ✱": (12, -18, "start"),
    "Flash IQ3_S": (10, 4, "start"), "Guardião 27B Q5": (10, -2, "start"),
    "27B Q5 + think-pi": (10, 14, "start"), "27B Q5 + hermes": (-10, 4, "end"),
    "Hy4-Flash": (10, 4, "start"), "27B Q4 sem LoRA": (10, 4, "start"), "27B Q4 + pi-adapted": (10, 4, "start"),
    "27B Q5 sem LoRA · Hermes": (-10, 4, "end"),
    "Qwen4 FITQ": (10, -14, "start"), "Qwen4 IQ3_XXS": (10, 18, "start"),
    "Ling-3.2-air": (-8, 14, "end"), "DeepSeek Maya-XS": (-8, 16, "end"),
}


def grafico_entrega(tema):
    t = TEMAS[tema]
    pts = []
    for r in ler_ranking():
        if not (tem_nota(r["media"]) and r["grupo"] == "pelotão"):
            continue
        nome = curto(r)
        if nome == "Signal 2" and r["antiga"]:
            nome = "Signal 2 ✱"
        pts.append(dict(nome=nome, media=float(r["media"]), min=media_minutos(r["minutos"]), antiga=r["antiga"]))
    W, H = 900, 510
    X0, X1, Y0, Y1 = 90, 860, 100, 400
    XMAX, YMIN, YMAX = 160, 428, 468
    sx = lambda v: X0 + v / XMAX * (X1 - X0)
    sy = lambda v: Y1 - (v - YMIN) / (YMAX - YMIN) * (Y1 - Y0)
    s = svg_abre(W, H, tema, "P4 inteira: entrega contra tempo",
                 "Média da P4 inteira (12 bugs, máximo 474) contra os minutos gastos. Melhor é alto e à esquerda.")
    s.append(f'<text x="24" y="34" font-size="19" font-weight="600" fill="{t["texto"]}">P4 inteira: quanto entrega e quanto demora</text>')
    s.append(f'<text x="24" y="58" font-size="13" fill="{t["texto2"]}">12 bugs reais, máximo 474. Média das rodadas (duas, quando houve). '
             f'Piso 417 (eixo recortado). Abaixo de 10 a 17 pontos, não se distingue.</text>')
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
        if p["antiga"]:  # vazado = ao menos uma rodada nas condições antigas
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{t["fundo"]}" stroke="{t["estacao"]}" stroke-width="2.5"/>')
        else:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{t["estacao"]}" stroke="{t["fundo"]}" stroke-width="2"/>')
        s.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" font-size="12.5" text-anchor="{anc}" fill="{t["texto"]}">{escape(p["nome"])}</text></g>')
    s.append(f'<text x="24" y="{H - 30}" font-size="11.5" fill="{t["texto2"]}">Ponto cheio: rodadas nas condições atuais. Ponto vazado: ao menos uma rodada nas condições antigas '
             f'(antes de 24/11 17h30), a refazer.</text>')
    s.append(f'<text x="24" y="{H - 12}" font-size="11.5" fill="{t["texto2"]}">Estação com 2× RTX 5060 Ti 16 GB, agente pi salvo indicação. '
             f'Fora: as rodadas que travaram (417, o piso), três no total. Ver RANKING.md.</text>')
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
