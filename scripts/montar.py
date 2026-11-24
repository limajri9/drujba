#!/usr/bin/env python3
"""Monta resultados/ e RANKING.md a partir da bancada local (privada).

Lê os JSON da P4 em ~/.local/share/llms/bancada-2026-11-18/p4/res e a tabela de anonimização
(~/.local/share/llms/bancada-2026-11-18/anonimizacao-bugs.json, que NÃO entra neste repositório).
Grava só: código do bug (A1–A6, B1–B6), testes escondidos acertados, testes da pasta, segundos,
estouro de tempo e linhas mudadas. Caminhos de arquivo, diffs, logs e descrições dos bugs ficam de fora.
"""
import json
from pathlib import Path

BANCADA = Path.home() / ".local/share/llms/bancada-2026-11-18"
RES = BANCADA / "p4/res"
ANON = json.loads((BANCADA / "anonimizacao-bugs.json").read_text())
AQUI = Path(__file__).resolve().parent.parent
CURTA = ["A1", "A3", "A4", "B6"]  # os 4 bugs da P4 de uma hora

# rótulo na bancada -> descrição pública. Só rodadas com 900 s por bug (a régua do ranking).
MODELOS = {
    "hy4-60": ("Hy4-Flash Maya-S", "Project Maya v1.1.76", "duas, VRAM 85%", "high"),
    "flash-60": ("Qwen3.8-Flash-Next IQ3_S (ISTA GSQ-RCO)", "Strata 0.2.13.1 (uma placa)", "uma", "medium"),
    "signal2-60": ("Signal 2 Flash Next Gyro-S", "Strata 0.2.13.1", "uma (20/11)", "medium"),
    "27b-60": ("Qwen3.8-27B UD-Q4_K_M, sem LoRA", "llama.cpp 1.0 + MTP", "duas", "medium"),
    "27bpi-60": ("Qwen3.8-27B UD-Q4_K_M + LoRA pi", "llama.cpp 1.0 + MTP", "duas", "off"),
    "ink-60": ("Inkling 2 Mini SQ-20", "Strata 0.2.21", "duas", "medium"),
    "ud-60": ("Qwen3.8-Flash-Next UD-Q4_K_XL", "Strata 0.2.21 + SSD", "duas, 80%", "medium"),
    "k2c-60": ("K2 Horizon (k2-mova), experts na CPU", "llama.cpp b12017", "duas", "medium→high"),
    "minic-60": ("MiniCPM-V 4.7 Q6 (KV int8, 96K)", "Strata 0.2.13.1 + patch KV int8", "uma", "medium"),
    "hemc-60": ("Hemmingway-1 IQ3_XS", "llama.cpp 0.9", "duas", "medium"),
    "maxc-60": ("Maxwell-V1-Flash AD-Q6_K-Q5_K", "llama.cpp 1.0 + porte maxwell-moe", "duas", "medium"),
}


def carregar(rot):
    d = {}
    for pre in ("c", "u9"):
        f = RES / f"{pre}-{rot}.json"
        if f.exists():
            for h, v in json.loads(f.read_text()).items():
                d[ANON[h]] = {"escondidos": v["escondidos"], "pasta": v["pasta"], "seg": v["seg"],
                              "estouro": v["estouro"], "linhas": v["linhas"]}
    return d


def main():
    (AQUI / "resultados").mkdir(exist_ok=True)
    linhas = []
    for rot, (nome, motor, placas, pensar) in MODELOS.items():
        d = carregar(rot)
        if not d:
            continue
        (AQUI / "resultados" / f"{rot}.json").write_text(json.dumps(dict(sorted(d.items())), indent=1) + "\n")
        c = [d[b] for b in CURTA if b in d]
        curta = sum(x["escondidos"][0] for x in c) if len(c) == 4 else None
        seg_c = sum(x["seg"] for x in c) if len(c) == 4 else None
        inteira = sum(x["escondidos"][0] for x in d.values()) if len(d) == 12 else None
        inteiros = sum(x["escondidos"][0] == x["escondidos"][1] for x in d.values()) if len(d) == 12 else None
        linhas.append((curta or 0, nome, motor, placas, pensar, curta, seg_c, inteira, inteiros,
                       sum(x["estouro"] for x in d.values())))
    linhas.sort(key=lambda x: -x[0])
    out = ["# Ranking — P4 (bugs reais, testes escondidos, 15 min por bug)", "",
           "Gerado por `scripts/montar.py`. Máximo: 169 nos 4 bugs da P4 curta (A1, A3, A4, B6); 474 nos 12.", "",
           "| # | Modelo | Motor | Placas | Pensar | P4 curta /169 | tempo | P4 inteira /474 | bugs inteiros | estouros |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for i, (_, nome, motor, placas, pensar, curta, seg, inteira, inteiros, est) in enumerate(linhas, 1):
        out.append(f"| {i} | {nome} | {motor} | {placas} | {pensar} | {curta if curta is not None else '—'} | "
                   f"{round(seg / 60) if seg else '—'} min | {inteira if inteira is not None else '—'} | "
                   f"{inteiros if inteiros is not None else '—'} | {est} |")
    (AQUI / "RANKING.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
