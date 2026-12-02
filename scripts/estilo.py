"""Padrão visual e dados comuns dos gráficos do drujba (ver graficos/PADRAO.md).

Tudo o que os geradores (graficos.py e artes.py) desenham passa por aqui: as cores, as fontes, a leitura do
RANKING.md e dos resultados do notebook, os pisos e os nomes curtos dos modelos. Mudar o padrão = mudar este arquivo.
"""
import json
from html import escape
from pathlib import Path

R = Path(__file__).resolve().parent.parent
SAIDA = R / "graficos"

# Pisos: o que os testes escondidos já dão sem nenhuma edição. As barras de nota começam neles.
PISO_INTEIRA, MAX_INTEIRA = 417, 474
PISO_CURTA, MAX_CURTA = 145, 169
BUGS_CURTA = ("A1", "A3", "A4", "B6")
SEM_NOTA = ("—", "")

# Identidade (cartaz): tinta, creme e o vermelho do ж.
TINTA, CREME, PAPEL, VERMELHO, CINZA = "#111111", "#fbf7ef", "#efe9dc", "#d7262e", "#5a5a5a"

# Dados: paleta categórica validada (scripts da skill dataviz), sempre nesta ordem.
SERIE = {
    "claro": ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"],
    "escuro": ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef"],
}
SUPERFICIE = {
    "claro": dict(fundo="#ffffff", texto="#1f2328", texto2="#59636e", grade="#d1d9e0"),
    "escuro": dict(fundo="#0d1117", texto="#f0f6fc", texto2="#9198a1", grade="#3d444d"),
}

FONTE_CARTAZ = "font-family=\"'Archivo Narrow','Roboto Condensed','Arial Narrow','Helvetica Neue',Arial,sans-serif\""
FONTE_DADOS = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif\""

# Nome curto de cada modelo: primeiro prefixo que casar. Os 27B caem na regra geral de curto().
NOMES = [("Signal 2", "Signal 2"), ("Qwen3.8-Flash-Next IQ3_S", "Flash IQ3_S"), ("Qwen3.8-Flash-Next UD-Q4", "Flash UD-Q4"),
         ("GUARDIÃO", "Guardião 27B Q5"), ("Hy4", "Hy4-Flash"), ("MiniCPM", "MiniCPM-V 4.7 Q6"),
         ("Inkling", "Inkling 2 Mini"), ("K2", "K2 Horizon"), ("Hemmingway", "Hemmingway-1"), ("Maxwell", "Maxwell")]


def ranking():
    """Linhas do RANKING.md como dicionários (texto cru de cada coluna)."""
    out = []
    for linha in (R / "RANKING.md").read_text().splitlines():
        c = [x.strip() for x in linha.split("|")]
        if len(c) < 12 or not c[1].isdigit():
            continue
        out.append(dict(modelo=c[2], motor=c[3], placas=c[4], pensar=c[5], agente=c[6], rodadas=c[7],
                        media=c[8], inteiros=c[9], minutos=c[10], curta=c[11]))
    return out


def tem_nota(texto):
    return texto not in SEM_NOTA


def media_minutos(texto):
    v = [float(x) for x in texto.split("/")]
    return sum(v) / len(v)


def notebook():
    """P4 curta no notebook: soma dos testes escondidos, segundos e estouros."""
    out = []
    for arq, nome in (("minicpm-v47-35b-int4-mac.json", "MiniCPM-V 4.7 int4"), ("inkling-2-mini-mac.json", "Inkling 2 Mini")):
        d = json.loads((R / "resultados-mac" / arq).read_text())
        out.append(dict(nome=nome, curta=sum(v["escondidos"][0] for v in d.values()),
                        seg=sum(v["seg"] for v in d.values()), estouros=sum(v["estouro"] for v in d.values())))
    return out


def curto(r):
    m = r["modelo"]
    for prefixo, nome in NOMES:
        if m.startswith(prefixo):
            return nome
    q = "Q5" if "Q5" in m else "Q4"
    lora = m.split("+ LoRA ")[1].split(" ")[0] if "+ LoRA " in m else ""
    nome = f"27B {q}" + (f" + {lora}" if lora else " sem LoRA")
    if "TRAVOU" in m or (r["agente"] == "Hermes" and not lora):
        nome += f" · {r['agente']}"
    return nome


def placas(r):
    return "uma placa" if r["placas"].startswith("uma") else "duas placas"


def grupos():
    """Situação de cada rodada da estação: pelotão, ficando, laço, desclassificado ou só a curta."""
    g = dict(pelotao=[], ficando=[], laco=[], dsq=[], curta=[])
    for r in ranking():
        if "DESCLASSIFICADO" in r["modelo"]:
            g["dsq"].append(r)
        elif "TRAVOU" in r["modelo"]:
            g["laco"].append(r)
        elif not tem_nota(r["media"]):
            g["curta"].append(r)
        elif float(r["media"]) >= 455:
            g["pelotao"].append(r)
        else:
            g["ficando"].append(r)
    return g


def quebra(texto, chars):
    linhas, atual = [], ""
    for p in texto.split():
        if len(atual) + len(p) + 1 > chars and atual:
            linhas.append(atual)
            atual = p
        else:
            atual = (atual + " " + p).strip()
    return linhas + ([atual] if atual else [])


def texto(x, y, conteudo, size=13, cor=TINTA, peso=400, anc="start", fonte=FONTE_CARTAZ, extra=""):
    """<text> SVG. `conteudo` já vem escapado (pode ter <tspan>); use esc() para texto cru."""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{peso}" fill="{cor}" '
            f'text-anchor="{anc}" {fonte} {extra}>{conteudo}</text>')


def esc(s):
    return escape(str(s))


def paragrafo(x, y, conteudo, chars, size=13, cor="#222222", alt=18, fonte=FONTE_CARTAZ):
    """Texto corrido quebrado em linhas; devolve (elementos, y da próxima linha livre)."""
    linhas = quebra(conteudo, chars)
    return [texto(x, y + i * alt, esc(l), size, cor, 400, fonte=fonte) for i, l in enumerate(linhas)], y + len(linhas) * alt
