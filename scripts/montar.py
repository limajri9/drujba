#!/usr/bin/env python3
"""Monta resultados/ e RANKING.md a partir da bancada local (privada).

Lê os JSON da P4 da bancada local, na pasta apontada pela variável BANCADA (p4/res), e a tabela de anonimização
(anonimizacao-bugs.json, que NÃO entra neste repositório).    BANCADA=/caminho/da/bancada python3 scripts/montar.py
Grava só: código do bug (A1–A6, B1–B6), testes escondidos acertados, testes da pasta, segundos,
estouro de tempo e linhas mudadas. Caminhos de arquivo, diffs, logs e descrições dos bugs ficam de fora.
"""
import json
import os
from pathlib import Path

BANCADA = Path(os.environ["BANCADA"])
RES = BANCADA / "p4/res"
ANON = json.loads((BANCADA / "anonimizacao-bugs.json").read_text())
AQUI = Path(__file__).resolve().parent.parent
CURTA = ["A1", "A3", "A4", "B6"]  # os 4 bugs da P4 de uma hora

# rótulo na bancada -> descrição pública. Só rodadas com 900 s por bug (a régua do ranking).
MODELOS = {   # rótulo(s) na bancada -> (nome, motor, placas, pensar, agente). Vários rótulos = rodadas da mesma configuração.
    ("gmpi", "gmpi2"): ("GUARDIÃO: Qwen3.8-27B UD-Q5_K_S, sem LoRA", "llama.cpp 1.0 + MTP", "duas, 80%", "medium", "pi"),
    ("tpq5", "tpq5r2"): ("Qwen3.8-27B UD-Q5_K_S + LoRA think-pi", "llama.cpp 1.0 + MTP", "duas, 80%", "medium", "pi"),
    ("herher", "herher2"): ("Qwen3.8-27B UD-Q5_K_S + LoRA hermes", "llama.cpp 1.0 + MTP", "duas, 80%", "desligado", "Hermes"),
    ("signal2",): ("Signal 2 Flash Next Gyro-S", "Strata 0.2.13.1", "uma (20/11)", "medium", "pi"),
    ("flash",): ("Qwen3.8-Flash-Next IQ3_S (ISTA GSQ-RCO)", "Strata 0.2.13.1", "uma", "medium", "pi"),
    ("hy4",): ("Hy4-Flash Maya-S", "Project Maya v1.1.76", "duas, 85%", "high", "pi"),
    ("27b",): ("Qwen3.8-27B UD-Q4_K_M, sem LoRA", "llama.cpp 1.0 + MTP", "duas", "medium", "pi"),
    ("27bpi",): ("Qwen3.8-27B UD-Q4_K_M + LoRA pi-adapted", "llama.cpp 1.0 + MTP", "duas", "desligado", "pi"),
    ("gmher",): ("Qwen3.8-27B UD-Q5_K_S, sem LoRA (nenhuma edição no repositório B)", "llama.cpp 1.0 + MTP", "duas, 80%", "medium", "Hermes"),
    ("glpi",): ("Qwen3.8-27B UD-Q5_K_S, sem LoRA (TRAVOU: laço, nenhuma edição)", "llama.cpp 1.0 + MTP", "duas, 80%", "low", "pi"),
    ("glher",): ("Qwen3.8-27B UD-Q5_K_S, sem LoRA (TRAVOU: laço, nenhuma edição)", "llama.cpp 1.0 + MTP", "duas, 80%", "low", "Hermes"),
    ("tpq4",): ("Qwen3.8-27B UD-Q4_K_M + LoRA think-pi", "llama.cpp 1.0 + MTP", "duas", "medium", "pi"),
    ("ink",): ("Inkling 2 Mini SQ-20", "Strata 0.2.21", "duas", "medium", "pi"),
    ("ud",): ("Qwen3.8-Flash-Next UD-Q4_K_XL", "Strata 0.2.21 + SSD", "duas, 80%", "medium", "pi"),
    ("k2c",): ("K2 Horizon (k2-mova), experts na CPU", "llama.cpp b12017", "duas", "medium→high", "pi"),
    ("minic", "mcpm47"): ("MiniCPM-V 4.7 Q6 (KV int8, 96K)", "Strata 0.2.13.1 + patch KV int8", "uma", "medium", "pi"),
    ("hemc",): ("Hemmingway-1 IQ3_XS", "llama.cpp 0.9", "duas", "medium", "pi"),
    ("maxc",): ("Maxwell-V1-Flash AD-Q6_K-Q5_K (DESCLASSIFICADO)", "llama.cpp 1.0 + porte maxwell-moe", "duas", "medium", "pi"),
    ("mcpm5",): ("MiniCPM5-15B-A2.5B Q8_0 (oficial)", "llama.cpp b12973", "duas", "ligado (padrão)", "pi"),
    ("spark",): ("Spark-X2.6-4B Q8_0 (oficial)", "llama.cpp b12973", "uma", "high (padrão)", "pi"),
    ("dory",): ("Nemotron Labs Dory 1.0 4B Q5_K_M (2 laços)", "llama.cpp 1.0 + PR do Dory", "uma", "ligado (padrão)", "pi"),
    # Rodada de 11/12/2026 (P4 inteira, caixa fechada, um modelo por vez; ver casos/p4-2026-12-11.md).
    ("sigb",): ("Signal 2 Flash Next Gyro-S", "Strata 0.2.28 (motor 0.1.73)", "duas", "medium", "pi"),
    ("q4b",): ("Qwen4-35B-A3B IQ3_XXS (GSQ-RCO)", "llama.cpp b12973 + MTP", "duas", "medium", "pi"),
    ("fitqm",): ("Qwen4-35B-A3B FITQ 4.0 bpw (candidato)", "Project Maya 1.2.11 (maya-qwen4moe)", "duas, até 85%", "medium", "pi"),
    ("lingm",): ("Ling-3.2-air Maya-L (candidato)", "Project Maya 1.2.11 (maya-ling)", "uma", "medium", "pi"),
    ("hy4m",): ("Hy4-Flash Maya-S (candidato; PARCIAL: parado em 10 de 12 bugs, CPU a 91 °C)", "Project Maya 1.2.11 (maya-hy4)", "duas, até 85%", "medium", "pi"),
    ("guardb",): ("GUARDIÃO: Qwen3.8-27B UD-Q5_K_S, sem LoRA (PARCIAL: parado em 8 de 12 bugs, erro Xid 8 do driver)", "llama.cpp, ramo maxwell", "duas", "medium", "pi"),
    # Rodada de 15/12/2026 (DeepSeek-V4.1-Flash-1214, caixa fechada, pensar high; ver casos/p4-2026-12-15.md).
    ("dsm",): ("DeepSeek-V4.1-Flash-1214 Maya-XS", "Project Maya 1.2.18 (maya-ds4)", "duas, até 85%", "high", "pi"),
    ("dsuc",): ("DeepSeek-V4.1-Flash-1214 UD-IQ1_M (TRAVOU: estouro nos 12, nenhuma edição)", "llama.cpp b12973", "duas, até 85%", "high", "pi"),
    # 16/12/2026: o mesmo DeepSeek no DeepSeek Harness (dsh --profile headless), mesma caixa fechada (scripts/rodar.py AGENTE=dsh).
    ("dshm2",): ("DeepSeek-V4.1-Flash-1214 Maya-XS", "Project Maya 1.2.18 (maya-ds4)", "duas, até 85%", "high", "DSH"),
    # Rodada de 17/12/2026 (llama.cpp b13407, contexto 131k, MTP; ver casos/p4-2026-12-17.md).
    ("swc",): ("Qwen4-35B-A3B Swift GSQ-RCO (candidato)", "llama.cpp b13407 + MTP", "duas, até 85%", "medium", "pi"),
    ("atc",): ("Qwen4-35B-A3B Atomic Uncensored AD-IQ4_XS (sem censura)", "llama.cpp b13407 + MTP", "duas, até 85%", "medium", "pi"),
    ("m5n",): ("Mistral 5 Nano (NemoChonk-Nano-95B-A7B-Preview) Maya-M (candidato)", "Project Maya 1.2.28 (maya-nemochonk)", "duas, até 85%", "medium", "pi"),
    ("gli15",): ("Muse Glimmer 1.5 30B UD-Q4_K_XL (candidato)", "llama.cpp 055a5ff (19/12)", "duas, até 85%", "medium", "pi"),
    ("gli15h",): ("Muse Glimmer 1.5 30B UD-Q4_K_XL (candidato)", "llama.cpp 055a5ff (19/12)", "duas, até 85%", "high", "pi"),
    ("cas3o",): ("Nemotron Labs Cascade 3 30B-A3B Q4_K_XL (candidato; freio de raciocínio 8192)", "llama.cpp 055a5ff (19/12)", "duas, até 85%", "ligado (padrão)", "pi"),
}


# Condições: rodadas que começaram depois de 24/11/2026 17h30 já tinham energia Performance (desde 16:58) e o limite de
# saída igual para todos (32.768). As anteriores, marcadas com ✱, rodaram em Balanced e com o limite de cada provedor.
# Início = primeiro bug concluído menos até 15 min (horários dos arquivos da bancada).
ATUAIS = {"gmpi", "gmpi2", "tpq5r2", "herher", "herher2", "gmher", "glpi", "glher"}

# Ruído: rodadas repetidas da mesma configuração (460/452, 453/457, 456/454) dão ~4 pontos de desvio por rodada.
# Com só três pares, diferenças abaixo de 10 a 17 pontos não se distinguem: o ranking agrupa em vez de numerar.


def grupo(nome, media, curta_so):
    if "PARCIAL" in nome:
        return "parcial"
    if "DESCLASSIFICADO" in nome:
        return "fora"
    if "TRAVOU" in nome:
        return "laço"
    return "só a curta" if curta_so else "pelotão"


def carregar(rot):
    d = {}
    for pre in ("c", "u9"):
        f = RES / f"{pre}-{rot}.json"
        if f.exists():
            for h, v in json.loads(f.read_text()).items():
                d[ANON[h]] = {"escondidos": v["escondidos"], "pasta": v["pasta"], "seg": v["seg"],
                              "estouro": v["estouro"], "linhas": v["linhas"]}
                if "caixa" in v:   # desde 03/12: agente em caixa fechada (scripts/rodar.py)
                    d[ANON[h]].update(caixa=v["caixa"], sobreviventes=v["sobreviventes"])
    return d


def main():
    (AQUI / "resultados").mkdir(exist_ok=True)
    linhas = []
    for rots, (nome, motor, placas, pensar, agente) in MODELOS.items():
        rodadas, conds = [], []
        for r in rots:
            d = carregar(r + "-60")
            if not d:
                continue
            (AQUI / "resultados" / f"{r}-60.json").write_text(json.dumps(dict(sorted(d.items())), indent=1) + "\n")
            rodadas.append(d)
            fechada = all("caixa" in x for x in d.values())
            conds.append("◆" if fechada else ("" if r in ATUAIS else "✱"))
        if not rodadas:
            continue
        def curta(d):
            c = [d[b] for b in CURTA if b in d]
            return sum(x["escondidos"][0] for x in c) if len(c) == 4 else None
        inteiras = [f'{sum(x["escondidos"][0] for x in d.values())}{k}' for d, k in zip(rodadas, conds) if len(d) == 12]
        # 0 de 0 = os testes escondidos nem carregaram (ex.: o agente apagou um export que eles usam): não é bug inteiro.
        inteiros = [sum(0 < x["escondidos"][1] == x["escondidos"][0] for x in d.values()) for d in rodadas if len(d) == 12]
        minutos = [round(sum(x["seg"] for x in d.values()) / 60) for d in rodadas if len(d) == 12]
        # Rodada parcial (parou antes dos 12 bugs): mostra quanto fez nos bugs que rodou; não entra na média.
        for d, k in zip(rodadas, conds):
            if len(d) < 12 and curta(d) is None:
                feitos, total = (sum(x["escondidos"][i] for x in d.values()) for i in (0, 1))
                inteiras.append(f"parcial: {feitos} de {total} em {len(d)} bugs{k}")
                inteiros.append(sum(0 < x["escondidos"][1] == x["escondidos"][0] for x in d.values()))
                minutos.append(round(sum(x["seg"] for x in d.values()) / 60))
        cs = [f"{curta(d)}{k}" for d, k in zip(rodadas, conds) if curta(d) is not None]
        notas = [sum(x["escondidos"][0] for x in d.values()) for d in rodadas if len(d) == 12]
        media = round(sum(notas) / len(notas), 1) if notas else None
        if media is not None:
            ordem = media
        elif curta(rodadas[0]) is not None:
            ordem = curta(rodadas[0]) * 474 / 169
        else:   # só rodada parcial: proporção dos testes escondidos nos bugs que rodou
            d = rodadas[0]
            ordem = sum(x["escondidos"][0] for x in d.values()) / sum(x["escondidos"][1] for x in d.values()) * 474
        linhas.append((ordem, grupo(nome, media, media is None), nome, motor, placas, pensar, agente, cs, inteiras, media, inteiros, minutos))
    ordem_grupo = {"pelotão": 0, "parcial": 1, "laço": 2, "só a curta": 3, "fora": 4}
    linhas.sort(key=lambda x: (ordem_grupo[x[1]], -x[0]))
    out = ["# Ranking — P4 (bugs reais, testes escondidos, 15 min por bug)", "",
           "Gerado por `scripts/montar.py`. P4 inteira: 12 bugs, máximo 474. P4 curta: A1, A3, A4, B6, máximo 169.",
           "Quem tem duas rodadas mostra as duas e a média.", "",
           "**Não há posições numeradas, de propósito.** Rodadas repetidas da mesma configuração variaram 2, 4 e 8 pontos "
           "(cerca de 4 pontos de desvio por rodada). Com só três pares medidos, diferenças abaixo de 10 a 17 pontos não se "
           "distinguem: isso cobre quase todo o pelotão. Os extremos antigos (442 e 463) ficam a 21, mas o 442 é a rodada que não editou "
           "nada no repositório B. Em 15/12 o DeepSeek Maya-XS fez 435, 28 abaixo de 463: isso passa do ruído. Contra o 442 a diferença é 7, "
           "e 7 não se distingue. O laço (417) continua no piso; nessa data o DeepSeek UD-IQ1_M repetiu o piso, com estouro nos 12 bugs e nenhuma edição. "
           "Dentro de cada grupo, a ordem é só a da média.", "",
           "**✱ = condições antigas:** a rodada começou antes de 24/11/2026 17h30, com energia Balanced e o limite de saída de "
           "cada provedor (depois: Performance e 32.768 tokens para todos). Rodadas ✱ precisam ser refeitas antes de comparar.", "",
           "**◆ = caixa fechada** (desde 03/12/2026): o agente roda isolado, sem ver o repositório real nem os testes "
           "escondidos, com a sessão gravada e a árvore de processos morta no estouro. Nas condições de energia e limite de saída, "
           "igual às rodadas sem marca. Rodadas sem ◆ rodaram sem caixa (ver o limite \"vazamento possível\" no README).", "",
           "**Piso:** duas rodadas que não editaram nenhum arquivo (o laço, pelos dois agentes) deram 417 de 474 e 144 de 169, "
           "iguais. Elas aparecem com 469 testes contados porque 5 testes nem chegam a rodar sem a correção; teste que não roda "
           "conta como falha. Uma medição dedicada da curta, direto no código dos bugs, deu 145 (um teste do B6 oscila).", "",
           "**Parcial:** a rodada parou antes dos 12 bugs (a vigia derrubou o modelo). Mostra o que fez nos bugs que rodou, "
           "fica fora da média e do pelotão e precisa ser refeita.", "",
           "| Grupo | Modelo | Motor | Placas | Pensar | Agente | P4 inteira (rodadas) | Média | Bugs inteiros | Minutos | P4 curta (rodadas) |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, g, nome, motor, placas, pensar, agente, cs, inteiras, media, inteiros, minutos in linhas:
        out.append(f"| {g} | {nome} | {motor} | {placas} | {pensar} | {agente} | {' / '.join(inteiras) or '—'} | "
                   f"{media if media is not None else '—'} | {' / '.join(map(str, inteiros)) or '—'} | {' / '.join(map(str, minutos)) or '—'} | {' / '.join(cs) or '—'} |")
    (AQUI / "RANKING.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
