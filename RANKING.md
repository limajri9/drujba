# Ranking — P4 (bugs reais, testes escondidos, 15 min por bug)

Gerado por `scripts/montar.py`. P4 inteira: 12 bugs, máximo 474. P4 curta: A1, A3, A4, B6, máximo 169.
Quem tem duas rodadas mostra as duas e a média.

**Não há posições numeradas, de propósito.** Rodadas repetidas da mesma configuração variaram 2, 4 e 8 pontos (cerca de 4 pontos de desvio por rodada). Com só três pares medidos, diferenças abaixo de 10 a 17 pontos não se distinguem: isso cobre quase todo o pelotão. Os extremos antigos (442 e 463) ficam a 21, mas o 442 é a rodada que não editou nada no repositório B. Em 15/12 o DeepSeek Maya-XS fez 435, 28 abaixo de 463: isso passa do ruído. Contra o 442 a diferença é 7, e 7 não se distingue. O laço (417) continua no piso; nessa data o DeepSeek UD-IQ1_M repetiu o piso, com estouro nos 12 bugs e nenhuma edição. Dentro de cada grupo, a ordem é só a da média.

**✱ = condições antigas:** a rodada começou antes de 24/11/2026 17h30, com energia Balanced e o limite de saída de cada provedor (depois: Performance e 32.768 tokens para todos). Rodadas ✱ precisam ser refeitas antes de comparar.

**◆ = caixa fechada** (desde 03/12/2026): o agente roda isolado, sem ver o repositório real nem os testes escondidos, com a sessão gravada e a árvore de processos morta no estouro. Nas condições de energia e limite de saída, igual às rodadas sem marca. Rodadas sem ◆ rodaram sem caixa (ver o limite "vazamento possível" no README).

**Piso:** duas rodadas que não editaram nenhum arquivo (o laço, pelos dois agentes) deram 417 de 474 e 144 de 169, iguais. Elas aparecem com 469 testes contados porque 5 testes nem chegam a rodar sem a correção; teste que não roda conta como falha. Uma medição dedicada da curta, direto no código dos bugs, deu 145 (um teste do B6 oscila).

**Parcial:** a rodada parou antes dos 12 bugs (a vigia derrubou o modelo). Mostra o que fez nos bugs que rodou, fica fora da média e do pelotão e precisa ser refeita.

| Grupo | Modelo | Motor | Placas | Pensar | Agente | P4 inteira (rodadas) | Média | Bugs inteiros | Minutos | P4 curta (rodadas) |
|---|---|---|---|---|---|---|---|---|---|---|
| pelotão | Qwen4-35B-A3B FITQ 4.0 bpw (candidato) | Project Maya 1.2.11 (maya-qwen4moe) | duas, até 85% | medium | pi | 463◆ | 463.0 | 8 | 29 | 167◆ |
| pelotão | Signal 2 Flash Next Gyro-S | Strata 0.2.28 (motor 0.1.73) | duas | medium | pi | 462◆ | 462.0 | 7 | 30 | 166◆ |
| pelotão | Mistral 5 Nano (NemoChonk-Nano-95B-A7B-Preview) Maya-M (candidato) | Project Maya 1.2.28 (maya-nemochonk) | duas, até 85% | medium | pi | 462◆ | 462.0 | 7 | 50 | 165◆ |
| pelotão | Qwen4-35B-A3B IQ3_XXS (GSQ-RCO) | llama.cpp b12973 + MTP | duas | medium | pi | 460◆ | 460.0 | 6 | 20 | 166◆ |
| pelotão | Signal 2 Flash Next Gyro-S | Strata 0.2.13.1 | uma (20/11) | medium | pi | 459✱ | 459.0 | 6 | 40 | 163✱ |
| pelotão | Qwen3.8-Flash-Next IQ3_S (ISTA GSQ-RCO) | Strata 0.2.13.1 | uma | medium | pi | 459✱ | 459.0 | 7 | 70 | 166✱ |
| pelotão | Muse Glimmer 1.5 30B UD-Q4_K_XL (candidato) | llama.cpp 055a5ff (19/12) | duas, até 85% | high | pi | 459◆ | 459.0 | 7 | 80 | 163◆ |
| pelotão | GUARDIÃO: Qwen3.8-27B UD-Q5_K_S, sem LoRA | llama.cpp 1.0 + MTP | duas, 80% | medium | pi | 460 / 452 | 456.0 | 7 / 7 | 54 / 53 | 163 / 159 |
| pelotão | Qwen3.8-27B UD-Q5_K_S + LoRA think-pi | llama.cpp 1.0 + MTP | duas, 80% | medium | pi | 453✱ / 457 | 455.0 | 7 / 7 | 45 / 57 | 160✱ / 164 |
| pelotão | Qwen3.8-27B UD-Q5_K_S + LoRA hermes | llama.cpp 1.0 + MTP | duas, 80% | desligado | Hermes | 456 / 454 | 455.0 | 4 / 5 | 34 / 61 | 165 / 164 |
| pelotão | Hy4-Flash Maya-S | Project Maya v1.1.76 | duas, 85% | high | pi | 455✱ | 455.0 | 8 | 120 | 168✱ |
| pelotão | Qwen4-35B-A3B Swift GSQ-RCO (candidato) | llama.cpp b13407 + MTP | duas, até 85% | medium | pi | 455◆ | 455.0 | 6 | 27 | 160◆ |
| pelotão | Muse Glimmer 1.5 30B UD-Q4_K_XL (candidato) | llama.cpp 055a5ff (19/12) | duas, até 85% | medium | pi | 453◆ | 453.0 | 5 | 43 | 158◆ |
| pelotão | Qwen3.8-27B UD-Q4_K_M, sem LoRA | llama.cpp 1.0 + MTP | duas | medium | pi | 452✱ | 452.0 | 7 | 59 | 159✱ |
| pelotão | Qwen4-35B-A3B Atomic Uncensored AD-IQ4_XS (sem censura) | llama.cpp b13407 + MTP | duas, até 85% | medium | pi | 449◆ | 449.0 | 5 | 33 | 157◆ |
| pelotão | Qwen3.8-27B UD-Q4_K_M + LoRA pi-adapted | llama.cpp 1.0 + MTP | duas | desligado | pi | 447✱ | 447.0 | 5 | 56 | 157✱ |
| pelotão | Ling-3.2-air Maya-L (candidato) | Project Maya 1.2.11 (maya-ling) | uma | medium | pi | 445◆ | 445.0 | 6 | 115 | 155◆ |
| pelotão | Qwen3.8-27B UD-Q5_K_S, sem LoRA (nenhuma edição no repositório B) | llama.cpp 1.0 + MTP | duas, 80% | medium | Hermes | 442 | 442.0 | 3 | 153 | 164 |
| pelotão | DeepSeek-V4.1-Flash-1214 Maya-XS | Project Maya 1.2.18 (maya-ds4) | duas, até 85% | high | DSH | 442◆ | 442.0 | 6 | 107 | 155◆ |
| pelotão | Nemotron Labs Cascade 3 30B-A3B Q4_K_XL (candidato; freio de raciocínio 8192) | llama.cpp 055a5ff (19/12) | duas, até 85% | ligado (padrão) | pi | 440◆ | 440.0 | 3 | 148 | 157◆ |
| pelotão | DeepSeek-V4.1-Flash-1214 Maya-XS | Project Maya 1.2.18 (maya-ds4) | duas, até 85% | high | pi | 435◆ | 435.0 | 5 | 136 | 156◆ |
| parcial | Hy4-Flash Maya-S (candidato; PARCIAL: parado em 10 de 12 bugs, CPU a 91 °C) | Project Maya 1.2.11 (maya-hy4) | duas, até 85% | medium | pi | parcial: 342 de 364 em 10 bugs◆ | — | 5 | 77 | — |
| parcial | GUARDIÃO: Qwen3.8-27B UD-Q5_K_S, sem LoRA (PARCIAL: parado em 8 de 12 bugs, erro Xid 8 do driver) | llama.cpp, ramo maxwell | duas | medium | pi | parcial: 232 de 248 em 8 bugs◆ | — | 4 | 22 | — |
| laço | Qwen3.8-27B UD-Q5_K_S, sem LoRA (TRAVOU: laço, nenhuma edição) | llama.cpp 1.0 + MTP | duas, 80% | low | pi | 417 | 417.0 | 0 | 180 | 144 |
| laço | Qwen3.8-27B UD-Q5_K_S, sem LoRA (TRAVOU: laço, nenhuma edição) | llama.cpp 1.0 + MTP | duas, 80% | low | Hermes | 417 | 417.0 | 0 | 180 | 144 |
| laço | DeepSeek-V4.1-Flash-1214 UD-IQ1_M (TRAVOU: estouro nos 12, nenhuma edição) | llama.cpp b12973 | duas, até 85% | high | pi | 417◆ | 417.0 | 0 | 180 | 144◆ |
| só a curta | MiniCPM-V 4.7 Q6 (KV int8, 96K) | Strata 0.2.13.1 + patch KV int8 | uma | medium | pi | — | — | — | — | 159✱ / 158◆ |
| só a curta | Inkling 2 Mini SQ-20 | Strata 0.2.21 | duas | medium | pi | — | — | — | — | 158✱ |
| só a curta | Qwen3.8-Flash-Next UD-Q4_K_XL | Strata 0.2.21 + SSD | duas, 80% | medium | pi | — | — | — | — | 158✱ |
| só a curta | K2 Horizon (k2-mova), experts na CPU | llama.cpp b12017 | duas | medium→high | pi | — | — | — | — | 158✱ |
| só a curta | Hemmingway-1 IQ3_XS | llama.cpp 0.9 | duas | medium | pi | — | — | — | — | 158✱ |
| só a curta | Qwen3.8-27B UD-Q4_K_M + LoRA think-pi | llama.cpp 1.0 + MTP | duas | medium | pi | — | — | — | — | 156✱ |
| só a curta | Spark-X2.6-4B Q8_0 (oficial) | llama.cpp b12973 | uma | high (padrão) | pi | — | — | — | — | 147◆ |
| só a curta | Nemotron Labs Dory 1.0 4B Q5_K_M (2 laços) | llama.cpp 1.0 + PR do Dory | uma | ligado (padrão) | pi | — | — | — | — | 138◆ |
| só a curta | MiniCPM5-15B-A2.5B Q8_0 (oficial) | llama.cpp b12973 | duas | ligado (padrão) | pi | — | — | — | — | 112◆ |
| fora | Maxwell-V1-Flash AD-Q6_K-Q5_K (DESCLASSIFICADO) | llama.cpp 1.0 + porte maxwell-moe | duas | medium | pi | — | — | — | — | 146✱ |
