# Ranking — P4 (bugs reais, testes escondidos, 15 min por bug)

Gerado por `scripts/montar.py`. P4 inteira: 12 bugs, máximo 474. P4 curta: A1, A3, A4, B6, máximo 169. Quem tem duas rodadas mostra as duas e a média.

| # | Modelo | Motor | Placas | Pensar | Agente | P4 inteira (rodadas) | Média | Bugs inteiros | Minutos | P4 curta |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Signal 2 Flash Next Gyro-S | Strata 0.2.13.1 | uma (20/11) | medium | pi | 459 | 459.0 | 6 | 40 | 163 |
| 2 | Qwen3.8-Flash-Next IQ3_S (ISTA GSQ-RCO) | Strata 0.2.13.1 | uma | medium | pi | 459 | 459.0 | 7 | 70 | 166 |
| 3 | GUARDIÃO: Qwen3.8-27B UD-Q5_K_S, sem LoRA | llama.cpp 1.0 + MTP | duas, 80% | medium | pi | 460 / 452 | 456.0 | 7 / 7 | 54 / 53 | 163 |
| 4 | Qwen3.8-27B UD-Q5_K_S + LoRA think-pi | llama.cpp 1.0 + MTP | duas, 80% | medium | pi | 453 / 457 | 455.0 | 7 / 7 | 45 / 57 | 160 |
| 5 | Qwen3.8-27B UD-Q5_K_S + LoRA hermes | llama.cpp 1.0 + MTP | duas, 80% | desligado | Hermes | 456 / 454 | 455.0 | 4 / 5 | 34 / 61 | 165 |
| 6 | Hy4-Flash Maya-S | Project Maya v1.1.76 | duas, 85% | high | pi | 455 | 455.0 | 8 | 120 | 168 |
| 7 | Qwen3.8-27B UD-Q4_K_M, sem LoRA | llama.cpp 1.0 + MTP | duas | medium | pi | 452 | 452.0 | 7 | 59 | 159 |
| 8 | Qwen3.8-27B UD-Q4_K_M + LoRA pi-adapted | llama.cpp 1.0 + MTP | duas | desligado | pi | 447 | 447.0 | 5 | 56 | 157 |
| 9 | MiniCPM-V 4.7 Q6 (KV int8, 96K) | Strata 0.2.13.1 + patch KV int8 | uma | medium | pi | — | — | — | — | 159 |
| 10 | Inkling 2 Mini SQ-20 | Strata 0.2.21 | duas | medium | pi | — | — | — | — | 158 |
| 11 | Qwen3.8-Flash-Next UD-Q4_K_XL | Strata 0.2.21 + SSD | duas, 80% | medium | pi | — | — | — | — | 158 |
| 12 | K2 Horizon (k2-mova), experts na CPU | llama.cpp b12017 | duas | medium→high | pi | — | — | — | — | 158 |
| 13 | Hemmingway-1 IQ3_XS | llama.cpp 0.9 | duas | medium | pi | — | — | — | — | 158 |
| 14 | Qwen3.8-27B UD-Q5_K_S, sem LoRA | llama.cpp 1.0 + MTP | duas, 80% | medium | Hermes | 442 | 442.0 | 3 | 153 | 164 |
| 15 | Qwen3.8-27B UD-Q4_K_M + LoRA think-pi | llama.cpp 1.0 + MTP | duas | medium | pi | — | — | — | — | 156 |
| 16 | Qwen3.8-27B UD-Q5_K_S, sem LoRA (TRAVOU: laço, nenhuma edição) | llama.cpp 1.0 + MTP | duas, 80% | low | pi | 417 | 417.0 | 0 | 180 | 144 |
| 17 | Qwen3.8-27B UD-Q5_K_S, sem LoRA (TRAVOU: laço, nenhuma edição) | llama.cpp 1.0 + MTP | duas, 80% | low | Hermes | 417 | 417.0 | 0 | 180 | 144 |
| 18 | Maxwell-V1-Flash AD-Q6_K-Q5_K (DESCLASSIFICADO) | llama.cpp 1.0 + porte maxwell-moe | duas | medium | pi | — | — | — | — | 146 |
