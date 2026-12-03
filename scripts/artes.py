#!/usr/bin/env python3
"""Gera as artes explicativas do drujba: graficos/corrida.svg, graficos/teia.svg e graficos/inkling.svg.

Padrão em graficos/PADRAO.md; cores, fontes e dados em scripts/estilo.py. Só lê arquivos deste repositório:
os bugs aparecem pelos códigos A1–B6, nunca por commit, assunto ou caminho.

    python3 scripts/artes.py
"""
import json
import math

from estilo import (BUGS_CURTA, numeros, CINZA, CREME, FONTE_DADOS, MAX_CURTA, MAX_INTEIRA, PAPEL, PISO_CURTA, PISO_INTEIRA,
                    R, SAIDA, SERIE, TINTA, VERMELHO, curto, esc, grupos, notebook, paragrafo, placas, quebra,
                    ranking, texto)

W_CARTAZ = 1100
M, GAP = 30, 26
PW = (W_CARTAZ - 2 * M - GAP) // 2
X1, X2 = M, M + PW + GAP
BW = PW - 44
CHARS = 68  # caracteres por linha no corpo de um quadro


# ---------------------------------------------------------------- peças do cartaz
def cabeca_svg(w, h_marca, titulo, desc, fundo):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h_marca}" viewBox="0 0 {w} {h_marca}" '
            f'role="img" aria-labelledby="t d">', f'<title id="t">{esc(titulo)}</title><desc id="d">{esc(desc)}</desc>',
            '<defs><pattern id="hach" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<line x1="0" y1="0" x2="0" y2="6" stroke="#d9d2c3" stroke-width="2"/></pattern>'
            '<pattern id="hachv" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="6" height="6" fill="{VERMELHO}"/><line x1="0" y1="0" x2="0" y2="6" stroke="#8e1118" stroke-width="2.5"/>'
            '</pattern></defs>', f'<rect width="{w}" height="{h_marca}" fill="{fundo}"/>']


def quadro(n, x, y, h, titulo, sub):
    return [f'<rect x="{x + 6}" y="{y + 6}" width="{PW}" height="{h}" fill="{TINTA}"/>',
            f'<rect x="{x}" y="{y}" width="{PW}" height="{h}" fill="{CREME}" stroke="{TINTA}" stroke-width="3"/>',
            f'<circle cx="{x + 4}" cy="{y + 4}" r="17" fill="{VERMELHO}" stroke="#fff" stroke-width="3"/>',
            texto(x + 4, y + 11, str(n), 19, "#fff", 800, "middle"),
            texto(x + 22, y + 40, f'{esc(titulo)} <tspan font-size="14" font-weight="600" fill="{CINZA}">· {esc(sub)}</tspan>', 24, TINTA, 800),
            f'<line x1="{x + 22}" y1="{y + 52}" x2="{x + PW - 22}" y2="{y + 52}" stroke="{TINTA}" stroke-width="2.5"/>']


def barra(x, y, nota, piso, mx, cor, rotulo, direita, abaixo="", alt=18):
    frac = max(0.0, (nota - piso) / (mx - piso))
    p = [texto(x, y, f"<tspan font-weight='800'>{esc(rotulo)}</tspan>", 15 if alt >= 18 else 13.5),
         texto(x + BW, y, esc(direita), 11 if alt >= 18 else 10.5, CINZA, 600, "end"),
         f'<rect x="{x}" y="{y + 6}" width="{BW}" height="{alt}" fill="url(#hach)" stroke="{TINTA}" stroke-width="1.5"/>',
         f'<rect x="{x}" y="{y + 6}" width="{BW * frac:.1f}" height="{alt}" fill="{cor}"/>',
         f'<rect x="{x + BW * frac + 2:.1f}" y="{y + 8}" width="38" height="{alt - 4}" fill="{CREME}"/>',
         texto(x + BW * frac + 6, y + 6 + alt * 0.78, f"{nota:g}", 14 if alt >= 18 else 12, TINTA, 800)]
    if abaixo:
        p.append(texto(x, y + alt + 22, esc(abaixo), 11, CINZA, 600))
    return p


def eixo(x, y, piso, mx, passo):
    p = [f'<line x1="{x}" y1="{y}" x2="{x + BW}" y2="{y}" stroke="{TINTA}" stroke-width="2"/>']
    for v in range(piso, mx + 1, passo):
        p.append(texto(x + (v - piso) / (mx - piso) * BW, y + 15, str(v), 11, CINZA, 600, "middle"))
    return p


def marcadores(x, y, itens):
    p = []
    for item in itens:
        p.append(f'<path d="M{x},{y - 9} l8,4.5 l-8,4.5 z" fill="{VERMELHO}"/>')
        linhas, y = paragrafo(x + 16, y, item, CHARS - 3, 13.5)
        p += linhas
        y += 6
    return p, y


# ---------------------------------------------------------------- os seis quadros
def q_largada(y0, h):
    s = quadro(1, X1, y0, h, "A LARGADA", "o grid e a régua")
    s.append(texto(X1 + 22, y0 + 118, str(len(ranking())), 64, TINTA, 900))
    s.append(texto(X1 + 105, y0 + 112, f"configurações na estação, mais {len(notebook())} no notebook", 17, CINZA, 600))
    bx, by = X1 + 22, y0 + 140
    cw = (BW - 11 * 4) / 12
    for i, b in enumerate([f"A{k}" for k in range(1, 7)] + [f"B{k}" for k in range(1, 7)]):
        xx, curta = bx + i * (cw + 4), b in BUGS_CURTA
        s.append(f'<rect x="{xx:.1f}" y="{by}" width="{cw:.1f}" height="38" fill="{VERMELHO if curta else "#fff"}" stroke="{TINTA}" stroke-width="1.5"/>')
        s.append(texto(xx + cw / 2, by + 18, b, 13, "#fff" if curta else TINTA, 800, "middle"))
        s.append(texto(xx + cw / 2, by + 31, "15 min", 8.5, "#fff" if curta else CINZA, 600, "middle"))
    p, yy = paragrafo(bx, by + 66, "12 bugs reais de dois produtos Next.js/TypeScript, com testes escondidos que o modelo "
                      "nunca vê. Nota = testes escondidos que passam. Máximo 474. Em vermelho, os 4 da P4 curta "
                      "(uma hora, máximo 169).", CHARS, 13.5)
    s += p
    p, _ = marcadores(bx, yy + 10, [
        "VRAM, RAM e CPU até 75% pelo pico (80–85% em alguns MoE, anotado), conferidos num ensaio antes da prova.",
        "Um modelo nas placas por vez. O vigia derruba a rodada em 83 °C, 350 W por 6 s, erro de driver, bomba "
        "do water cooler parada ou CPU acima de 90 °C.",
        "Desde 24/11 17h30: energia Performance e saída de 32.768 tokens para todos. Rodadas de antes levam ✱.",
        "Estourou os 15 minutos, conta o que ficou.",
        "Piso: duas rodadas que não editaram nada deram 417 de 474 e 144 de 169. As barras começam ali."])
    return s + p


def q_pelotao(y0, h, pelotao):
    s = quadro(2, X2, y0, h, "O PELOTÃO", "P4 inteira, 442–460: nada passa claro do ruído")
    yy = y0 + 84
    for r in pelotao:
        rod = r["rodadas"].replace(" ", "")
        abaixo = f"rodadas {rod} · {r['minutos'].replace(' ', '')} min" if "/" in rod else f"1 rodada{' ✱' if r['antiga'] else ''} · {r['minutos']} min"
        s += barra(X2 + 22, yy, float(r["media"]), PISO_INTEIRA, MAX_INTEIRA, VERMELHO if r["antiga"] else TINTA,
                   curto(r) + (" ✱" if r["antiga"] else ""), f"{r['motor']} · {placas(r)} · {r['agente']}", abaixo, alt=14)
        yy += 56
    s += eixo(X2 + 22, yy - 6, PISO_INTEIRA, MAX_INTEIRA, 19)
    p, _ = paragrafo(X2 + 22, yy + 28, "No pelotão, nenhuma diferença passa claramente do ruído (quadro 3): ainda não há vencedor. Em vermelho (✱), "
                     "ao menos uma rodada nas condições antigas, incluindo o Signal 2 e o Flash: são os primeiros a "
                     "refazer, três vezes cada.", CHARS, 13.5)
    return s + p


def q_ruido(y0, h, pelotao):
    s = quadro(3, X1, y0, h, "O RUÍDO", "a mesma configuração, duas vezes")
    pares = [r for r in pelotao if "/" in r["rodadas"]]
    lo, hi = 445, 465
    sx = lambda v: X1 + 22 + (v - lo) / (hi - lo) * BW
    yy = y0 + 96
    for r in pares:
        a, b = numeros(r["rodadas"])
        s.append(texto(X1 + 22, yy, f"<tspan font-weight='800'>{esc(curto(r))}</tspan>", 15))
        s.append(f'<line x1="{X1 + 22}" y1="{yy + 22}" x2="{X1 + 22 + BW}" y2="{yy + 22}" stroke="#d9d2c3" stroke-width="2"/>')
        s.append(f'<line x1="{sx(min(a, b)):.1f}" y1="{yy + 22}" x2="{sx(max(a, b)):.1f}" y2="{yy + 22}" stroke="{VERMELHO}" stroke-width="5"/>')
        for v in (a, b):
            s.append(f'<circle cx="{sx(v):.1f}" cy="{yy + 22}" r="7" fill="{TINTA}" stroke="{CREME}" stroke-width="2"/>')
            s.append(texto(sx(v), yy + 46, f"{v:g}", 12, TINTA, 700, "middle"))
        s.append(texto(X1 + 22 + BW, yy, f"{abs(a - b):g} pontos", 13, VERMELHO, 800, "end"))
        yy += 70
    p, yy = paragrafo(X1 + 22, yy + 6, "Três pares medidos: cerca de 4 pontos de desvio por rodada. Com tão poucos pares, "
                      "diferenças abaixo de 10 a 17 pontos não se distinguem. Por isso o ranking agrupa em vez de "
                      "numerar posições.", CHARS, 13.5)
    s += p
    p, _ = paragrafo(X1 + 22, yy + 10, "O tempo também varia: a mesma configuração (27B + hermes) levou 34 e 61 min, e "
                     "cada estouro soma 15 minutos.", CHARS, 13.5)
    return s + p


def q_laco(y0, h, laco):
    s = quadro(4, X2, y0, h, "O LAÇO", "pensar baixo no 27B")
    cx, cy = X2 + 90, y0 + 150
    for k in range(5):
        r_ = 14 + k * 11
        s.append(f'<path d="M{cx + r_},{cy} A{r_},{r_} 0 1 1 {cx},{cy - r_}" fill="none" stroke="{TINTA}" stroke-width="{5 - k * .6:.1f}"/>')
    s.append(texto(X2 + 170, y0 + 160, laco["media"].split(".")[0], 72, VERMELHO, 900))
    s.append(texto(X2 + 170, y0 + 188, f"{laco['inteiros']} bugs inteiros · {laco['minutos']} min · nenhuma edição", 15, TINTA, 700))
    s.append(texto(X2 + 170, y0 + 208, "igual nos dois agentes: pi e Hermes", 14, CINZA, 600))
    s.append(f'<rect x="{X2 + 22}" y="{y0 + 232}" width="{BW}" height="36" fill="url(#hach)" stroke="{VERMELHO}" stroke-width="2"/>')
    s.append(texto(X2 + 22 + BW / 2, y0 + 256, "lê arquivos → enche os 64K → resume → recomeça", 16, TINTA, 800, "middle"))
    p, yy = paragrafo(X2 + 22, y0 + 300, "Com pensar baixo, o 27B sem LoRA entra em laço e nunca edita um arquivo. É o único "
                      "resultado que se separa de todos os outros, e é dessas duas rodadas que vem o piso: 417 é só o que "
                      "já passava. Com pensar médio, o mesmo peso faz 460 e 452 (o guardião).", CHARS, 13.5)
    s += p
    s.append(texto(X2 + 22, yy + 10, f"P4 curta: {laco['curta']}/169, também o piso.", 13.5, TINTA, 700))
    return s


def q_dsq(y0, h, d):
    s = quadro(5, X1, y0, h, "DESCLASSIFICADO", "Maxwell-V1-Flash")
    s.append(f'<g transform="translate({X1 + PW - 140} {y0 + h - 80}) rotate(-8)"><rect width="100" height="44" fill="{CREME}" '
             f'stroke="{VERMELHO}" stroke-width="4"/>' + texto(50, 33, "DSQ", 28, VERMELHO, 900, "middle") + "</g>")
    yy = y0 + 86
    s.append(texto(X1 + 22, yy, esc(f"{d['motor']} · {placas(d)}"), 13, CINZA, 600))
    s += barra(X1 + 22, yy + 26, float(d["curta"]), 140, MAX_CURTA, "url(#hachv)", "P4 curta ✱", "2 pontos acima do piso")
    s += barra(X1 + 22, yy + 74, 55, 0, 100, "url(#hachv)", "Ryū (criação, 0–100)", "duas tentativas: 8 e 26 min")
    p, _ = marcadores(X1 + 22, yy + 140, [
        "Estabilidade passou: 0 erro de driver em ~65 min com a tela na GPU integrada.",
        "Na curta, em 3 dos 4 bugs não editou nada e estourou o tempo; no A4 mudou 44 linhas e ganhou 2 testes.",
        "No Ryū, as duas respostas acabaram no limite de tokens sem escrever no arquivo (a 2ª já com 32.768).",
        "A curta foi nas condições antigas (✱): merece nova rodada. Caso completo: casos/maxwell.md."])
    return s + p


def q_curta(y0, h, curta):
    s = quadro(6, X2, y0, h, "SÓ A CURTA", "1 hora, máximo 169")
    linhas = [(curto(r) + " ✱", float(r["curta"]), f"{r['motor']} · {placas(r)}", TINTA) for r in curta]
    linhas += [(m["nome"] + " · notebook", m["curta"], f"MacBook Pro 24 GB · {m['seg'] / 60:.0f} min", VERMELHO) for m in notebook()]
    yy = y0 + 84
    for nome, nota, direita, cor in sorted(linhas, key=lambda t: -t[1]):
        s += barra(X2 + 22, yy, nota, PISO_CURTA, MAX_CURTA, cor, nome, direita, alt=12)
        yy += 34
    s += eixo(X2 + 22, yy - 6, PISO_CURTA, MAX_CURTA, 5)
    p, _ = paragrafo(X2 + 22, yy + 26, "Uma rodada cada. Em vermelho, o notebook sem placa de vídeo. De 156 a 159, a curta "
                     "não separa ninguém: serve de peneira para a P4 inteira, não de ranking.", CHARS, 13)
    return s + p


def chegada(y0):
    h = 210
    s = [f'<rect x="24" y="{y0}" width="{W_CARTAZ - 48}" height="{h}" fill="{TINTA}"/>',
         texto(48, y0 + 40, f'A CHEGADA <tspan fill="{VERMELHO}">ж</tspan> — o que dá para afirmar até aqui', 24, "#fff", 800)]
    licoes = ["Só o laço se separa: pensando baixo, o 27B não edita nada (417, o piso).",
              "No pelotão, nenhuma diferença passa claramente do ruído: ainda não há vencedor.",
              "Rodadas iguais variaram 2, 4 e 8 pontos: decidir pede a P4 inteira três vezes.",
              "Signal 2 e Flash (459) têm uma rodada só, nas condições antigas: são os primeiros a refazer.",
              "Antes de novas rodadas: agente em caixa fechada e sessão gravada (ver README).",
              "Um notebook de 24 GB, sem placa de vídeo, fez 159 na curta com um 35B em 4 bits (uma rodada)."]
    for i, licao in enumerate(licoes):
        x, y = (48 if i < 3 else W_CARTAZ / 2 + 10), y0 + 74 + (i % 3) * 40
        s.append(f'<path d="M{x},{y - 9} l8,4.5 l-8,4.5 z" fill="{VERMELHO}"/>')
        s += [texto(x + 16, y + j * 17, esc(l), 14, "#f2f2f2", 600) for j, l in enumerate(quebra(licao, 64))]
    s.append(texto(48, y0 + h - 14, "Fonte: RANKING.md, resultados/, resultados-mac/ e casos/ deste repositório · bugs e testes "
                   "privados · amizade é amizade, mas o tabaco é separado", 11.5, "#a8a8a8", 600))
    return s, y0 + h


def corrida():
    g = grupos()
    s = cabeca_svg(W_CARTAZ, "{H}", "drujba: a corrida, explicada",
                   "Infográfico em seis quadros: a régua, o pelotão da P4 inteira (442 a 460, empatado no ruído), o ruído "
                   "medido em rodadas repetidas, o laço do pensar baixo, o desclassificado e quem só correu a P4 curta.", PAPEL)
    s.append(f'<rect x="24" y="24" width="{W_CARTAZ - 48}" height="112" fill="{TINTA}"/>')
    s.append(texto(48, 84, f'DRUJBA <tspan fill="{VERMELHO}">ж</tspan> — A CORRIDA, EXPLICADA', 36, "#fff", 800))
    s.append(texto(48, 114, "Quem entrega trabalho certo numa máquina que um pequeno negócio consegue ter · "
                   "2× RTX 5060 Ti 16 GB · tudo offline", 16, "#e6e6e6", 600))
    y1, h1 = 170, 740
    s += q_largada(y1, h1) + q_pelotao(y1, h1, g["pelotao"])
    y3, h3 = y1 + h1 + 34, 470
    s += q_ruido(y3, h3, g["pelotao"]) + q_laco(y3, h3, g["laco"][0])
    y5, h5 = y3 + h3 + 34, 470
    s += q_dsq(y5, h5, g["dsq"][0]) + q_curta(y5, h5, g["curta"])
    fim, base = chegada(y5 + h5 + 34)
    s += fim + ["</svg>"]
    return "\n".join(s).replace("{H}", str(base + 30))


# ---------------------------------------------------------------- a teia
FUNDO_T, TXT_T, TXT2_T, LINHA_T = "#1f242c", "#f0f6fc", "#9aa4b1", "#4a5361"
# cor = posição na paleta validada (estilo.SERIE); notebook é laranja em todos os gráficos
LEGENDA = [("curta", "só a curta (1 h)", 0), ("notebook", "notebook 24 GB, sem placa", 1), ("pelotao", "P4 inteira · pelotão", 2),
           ("ryu", "Ryū · criação", 3), ("dsq", "desclassificado", 4), ("laco", "o laço (pensar baixo)", 6)]


def nos_da_teia():
    g = grupos()
    nos = {k: [] for k, _, _ in LEGENDA}
    nos["pelotao"] = [(curto(r) + (" ✱" if r["antiga"] else ""), float(r["media"]), MAX_INTEIRA) for r in g["pelotao"]]
    nos["ryu"] = [("Flash IQ3_S (ref.)", 100, 100), ("27B Q5 + think-pi", 100, 100), ("Inkling 2 Mini", 100, 100), ("Maxwell (55 = nada feito)", 55, 100)]
    nos["curta"] = [(curto(r) + " ✱", float(r["curta"]), MAX_CURTA) for r in sorted(g["curta"], key=lambda r: -float(r["curta"]))]
    nos["notebook"] = [(m["nome"], m["curta"], MAX_CURTA) for m in notebook()]
    nos["dsq"] = [("Maxwell ✱", float(r["curta"]), MAX_CURTA) for r in g["dsq"]]
    nos["laco"] = [(f"27B Q5 · {r['agente']}", float(r["media"]), MAX_INTEIRA) for r in g["laco"]]
    return nos


def lado(itens, cx, cy, rx, ry, sinal):
    """Posições de um leque: alturas igualmente espaçadas (sem colisão por construção), x na elipse, rótulo para fora."""
    n = len(itens)
    pos = []
    for i, item in enumerate(itens):
        if item is None:
            continue
        y = cy - ry + 2 * ry * (i / (n - 1) if n > 1 else 0.5)
        x = cx + sinal * (0.35 * rx + 0.65 * rx * math.sqrt(max(0.0, 1 - ((y - cy) / ry) ** 2)))
        pos.append((item, x, y))
    return pos


def teia():
    W, H, cx, cy, rx, ry = 1700, 1520, 850, 830, 600, 520
    cor = {k: SERIE["escuro"][i] for k, _, i in LEGENDA}
    nos = nos_da_teia()
    esquerda, direita = [], []
    for k in ("pelotao", "laco"):
        esquerda += [(k, *n) for n in nos[k]] + [None]
    for k in ("ryu", "curta", "notebook", "dsq"):
        direita += [(k, *n) for n in nos[k]] + [None]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d" {FONTE_DADOS}>',
         '<title id="t">A teia do drujba</title>',
         '<desc id="d">Todos os modelos em volta do centro, coloridos por situação, com a nota de cada um.</desc>',
         f'<rect width="{W}" height="{H}" fill="{FUNDO_T}"/>', f'<rect x="70" y="56" width="100" height="5" fill="{TXT_T}"/>',
         texto(70, 120, "A teia do drujba — quem entrega trabalho certo", 44, TXT_T, 700, fonte=FONTE_DADOS),
         texto(70, 156, "2× RTX 5060 Ti 16 GB e um notebook de 24 GB · tudo offline · tamanho do ponto = nota ÷ máximo da prova",
               20, TXT2_T, fonte=FONTE_DADOS)]
    lx = 70
    for k, nome, _ in LEGENDA:
        s.append(f'<circle cx="{lx + 8}" cy="{198}" r="8" fill="{cor[k]}"/>')
        s.append(texto(lx + 22, 204, esc(nome), 17, TXT_T, 600, fonte=FONTE_DADOS))
        lx += 34 + 8.6 * len(nome) + 18
    for sinal, itens in ((-1, esquerda[:-1]), (1, direita[:-1])):
        for (k, nome, v, mx), x, y in lado(itens, cx, cy, rx, ry, sinal):
            rad = 10 + 16 * (v / mx) ** 3
            s.append(f'<path d="M{cx},{cy} C{cx + sinal * 160},{cy} {x - sinal * 200:.1f},{y:.1f} {x:.1f},{y:.1f}" '
                     f'fill="none" stroke="{LINHA_T}" stroke-width="1.4"/>')
            tx, anc = (x - rad - 10, "end") if sinal < 0 else (x + rad + 10, "start")
            s += [f'<g><title>{esc(nome)}: {v:g} de {mx}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}" fill="{cor[k]}" '
                  f'stroke="{FUNDO_T}" stroke-width="3"/>',
                  texto(tx, y - 3, esc(nome), 17, TXT_T, 600, anc, FONTE_DADOS),
                  texto(tx, y + 18, f"{v:g}", 18, TXT_T, 800, anc, FONTE_DADOS) + "</g>"]
    s.append(f'<circle cx="{cx}" cy="{cy}" r="100" fill="#f6f7f9"/>')
    s.append(texto(cx, cy + 22, "ж", 88, TINTA, 900, "middle", FONTE_DADOS))
    s.append(texto(cx, cy + 60, "DRUJBA", 22, TINTA, 800, "middle", FONTE_DADOS, 'letter-spacing="4"'))
    s.append(texto(70, H - 60, "P4 inteira máx. 474 · curta máx. 169 · Ryū máx. 100 · pelotão sem diferença clara além do ruído · "
                   "✱ = condições antigas (antes de 24/11 17h30)", 17, TXT2_T, fonte=FONTE_DADOS))
    s.append(texto(70, H - 30, "Fonte: RANKING.md, resultados-mac/ e ryu/LEIA.md deste repositório", 17, TXT2_T, fonte=FONTE_DADOS))
    return "\n".join(s + ["</svg>"])


# ---------------------------------------------------------------- inkling 2 mini (caso)
FUNDO_I, TXT_I, TXT2_I, CIN_I = "#1b1d22", "#f0f6fc", "#a3abb6", "#5b6370"
VELOCIDADE = [("Duas placas, 12/12, sem drafter (ficou)", 58.2, "58.2 tok/s", "61% e 68% de VRAM · dentro da régua", True),
              ("Uma placa, DFlash 2, experts na GPU", 55.2, "55.2 tok/s", "93% de VRAM · fora da régua de 75%", False),
              ("Uma placa, DFlash 2, experts na RAM", 49.0, "49.0 tok/s", "896 experts na CPU ≈ 24 ms por token", False)]
RYU = [("Inkling 2 Mini SQ-20 (25/11)", 1.0, "100/100", "881 s · dragão de 1.256 voxels · 0 erro de driver", True),
       ("27B Q5 + think-pi (24/11)", 1.0, "100/100", "526 s · 782 voxels", False),
       ("Flash IQ3_S (12/10) · referência", 1.0, "100/100", "verificador calibrado com ele", False),
       ("Maxwell (24/11) · desclassificado", 0.55, "55/100", "8 e 26 min · nenhuma edição no arquivo", False)]


def inkling():
    W, X0, BX, BWI, XN = 1600, 60, 460, 520, 1120
    azul = SERIE["escuro"][0]
    ink = json.loads((R / "resultados" / "ink-60.json").read_text())
    bugs = [(f"Bug {k}", ink[k]["escondidos"][0] / ink[k]["escondidos"][1], "{}/{}".format(*ink[k]["escondidos"]),
             f"{ink[k]['seg']} s · {ink[k]['linhas']} linhas mudadas", True) for k in BUGS_CURTA]
    tot = sum(ink[k]["escondidos"][0] for k in BUGS_CURTA)
    seg = sum(ink[k]["seg"] for k in BUGS_CURTA)
    secoes = [("Geração curta (teto de 256 tokens) · SQ-20 v2, 30/11", [(n, v / 62, r, nota, d) for n, v, r, nota, d in VELOCIDADE]),
              (f"P4 curta (24/11) · testes escondidos por bug · {tot}/169 em ~{seg / 60:.0f} min", bugs),
              ("Ryū · criação (nota 0–100, correção por programa)", RYU)]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{{H}}" viewBox="0 0 {W} {{H}}" role="img" aria-labelledby="t d" {FONTE_DADOS}>',
         '<title id="t">Inkling 2 Mini: desempenho medido</title>',
         '<desc id="d">Velocidade em três arranjos de placas, testes escondidos por bug na P4 curta e nota no Ryū.</desc>',
         f'<rect width="{W}" height="{{H}}" fill="{FUNDO_I}"/>',
         texto(X0, 70, "Inkling 2 Mini — desempenho medido na estação", 32, TXT_I, 700, fonte=FONTE_DADOS),
         texto(X0, 102, "Strata 0.2.21 → 0.2.23 · SQ-20 e SQ-20 v2 · 2× RTX 5060 Ti 16 GB · régua de 75% pelo pico · tudo offline",
               18, TXT2_I, fonte=FONTE_DADOS)]
    y = 160
    for titulo, linhas in secoes:
        s.append(texto(X0, y, esc(titulo), 22, TXT_I, 700, fonte=FONTE_DADOS))
        y += 36
        for nome, frac, rotulo, nota, destaque in linhas:
            w = BWI * frac
            s += [f'<g><title>{esc(nome)}: {esc(rotulo)}</title>', texto(X0, y + 4, esc(nome), 17, TXT_I, fonte=FONTE_DADOS),
                  f'<rect x="{BX}" y="{y - 13}" width="{w:.1f}" height="22" rx="4" fill="{azul if destaque else CIN_I}"/>',
                  texto(BX + w + 10, y + 5, esc(rotulo), 18, TXT_I, 700, fonte=FONTE_DADOS),
                  texto(XN, y + 4, esc(nota), 15, TXT2_I, fonte=FONTE_DADOS) + "</g>"]
            y += 36
        y += 24
    for n in ("Azul = o que ficou em uso ou o próprio Inkling; cinza = arranjo descartado ou comparação.",
              "O anúncio do fabricante (260,7 tok/s) é do SQ-20 v2 numa placa, com pedido curto e sem o contexto de 64K que o nosso",
              "agente exige. Com 64K, o modelo não coube numa placa de 16 GB dentro da régua.",
              "O motor do Inkling liga sozinho um modo rápido nas 5060 Ti, que pode mudar as palavras (dá para desligar).",
              "Fonte: resultados/ink-60.json, ryu/LEIA.md e casos/inkling-2-mini.md deste repositório."):
        s.append(texto(X0, y, esc(n), 15, TXT2_I, fonte=FONTE_DADOS))
        y += 24
    return "\n".join(s + ["</svg>"]).replace("{H}", str(y + 30))


def main():
    SAIDA.mkdir(exist_ok=True)
    for nome, fn in (("corrida", corrida), ("teia", teia), ("inkling", inkling)):
        (SAIDA / f"{nome}.svg").write_text(fn())
    print("ok: corrida.svg, teia.svg, inkling.svg")


if __name__ == "__main__":
    main()
