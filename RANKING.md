# Ranking — P4 (bugs reais, testes escondidos, 15 min por bug)

Gerado por `scripts/montar.py`. Máximo: 169 nos 4 bugs da P4 curta (A1, A3, A4, B6); 474 nos 12.

| # | Modelo | Motor | Placas | Pensar | P4 curta /169 | tempo | P4 inteira /474 | bugs inteiros | estouros |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Hy4-Flash Maya-S | Project Maya v1.1.76 | duas, VRAM 85% | high | 168 | 35 min | 455 | 8 | 5 |
| 2 | Qwen3.8-Flash-Next IQ3_S (ISTA GSQ-RCO) | Strata 0.2.13.1 (uma placa) | uma | medium | 166 | 18 min | 459 | 7 | 1 |
| 3 | Signal 2 Flash Next Gyro-S | Strata 0.2.13.1 | uma (20/11) | medium | 163 | 11 min | 459 | 6 | 0 |
| 4 | Qwen3.8-27B UD-Q4_K_M, sem LoRA | llama.cpp 1.0 + MTP | duas | medium | 159 | 11 min | 452 | 7 | 1 |
| 5 | MiniCPM-V 4.7 Q6 (KV int8, 96K) | Strata 0.2.13.1 + patch KV int8 | uma | medium | 159 | 9 min | — | — | 0 |
| 6 | Inkling 2 Mini SQ-20 | Strata 0.2.21 | duas | medium | 158 | 10 min | — | — | 0 |
| 7 | Qwen3.8-Flash-Next UD-Q4_K_XL | Strata 0.2.21 + SSD | duas, 80% | medium | 158 | 36 min | — | — | 1 |
| 8 | K2 Horizon (k2-mova), experts na CPU | llama.cpp b12017 | duas | medium→high | 158 | 44 min | — | — | 2 |
| 9 | Hemmingway-1 IQ3_XS | llama.cpp 0.9 | duas | medium | 158 | 20 min | — | — | 1 |
| 10 | Qwen3.8-27B UD-Q4_K_M + LoRA pi | llama.cpp 1.0 + MTP | duas | off | 157 | 19 min | 447 | 5 | 2 |
| 11 | Maxwell-V1-Flash AD-Q6_K-Q5_K | llama.cpp 1.0 + porte maxwell-moe | duas | medium | 146 | 52 min | — | — | 3 |
