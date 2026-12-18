# Mistral 5 Nano (18/12/2026): estreia empatada com o campeão

Mistral 5 Nano (`mistralai/NemoChonk-Nano-95B-A7B-Preview`, 95B com 6,7B ativos, MoE de 512 experts, MTP embutido),
na quantização Maya-M (`IQ3_S` nos experts, `Q8_0` no resto, 45,9 GB) do Project Maya 1.2.28 (`maya-nemochonk`).
Duas RTX 5060 Ti 16 GB em layer split, até 85% de VRAM por placa (reserva de 2.400 MiB), 128k de contexto,
KV f16, RAM em ~29 de 60 GB. Agente pi na caixa fechada (◆), pensar medium, 15 minutos por bug, amostragem do card
(1,0 / 1,0 / min_p 0,005).

![Placar da P4 de 18/12: FITQ 463, Signal 2 462, Mistral 5 Nano 462, DeepSeek Maya-XS 435.](../graficos/p4-2026-12-18-placar-mistral-ptbr.png)

## Resultado

| Configuração | Nota (de 474) | Bugs inteiros | Estouros | Minutos |
|---|---|---|---|---|
| Qwen4-35B-A3B FITQ 4.0 bpw (campeão) | 463◆ | 8 | 0 | 29 |
| Signal 2 Flash Next Gyro-S | 462◆ | 7 | 0 | 30 |
| **Mistral 5 Nano Maya-M** | **462◆** | **7** | **0** | **50** |
| DeepSeek-V4.1-Flash-1214 Maya-XS (pi) | 435◆ | 5 | 6 | 136 |

- 463, 462 e 462 empatam no ruído (cerca de 4 pontos por rodada). Uma rodada só.
- Nenhum estouro, nenhum laço, nenhum teste que já passava quebrado.
- Perdeu 2 testes no A4 (bordas de uma função de busca: entrada vazia e espaços repetidos) e ganhou 1 no B3 sobre o FITQ.
- Pensa mais que o FITQ: 50 minutos contra 29, com o bug mais longo (B3) em 748 s, ainda abaixo dos 900.
- **Ryū (criação): 100/100 em 1.084 s na régua** (enunciado padrão, 45 min). Detalhe em `ryu/LEIA.md`.

## Por bug

| Bug | Mistral 5 Nano | FITQ |
|---|---|---|
| A1 | 24/24 | 24/24 |
| A2 | 19/19 | 19/19 |
| A3 | 84/86 | 84/86 |
| A4 | 10/12 | 12/12 |
| A5 | 28/28 | 28/28 |
| A6 | 49/49 | 49/49 |
| B1 | 23/27 | 23/27 |
| B2 | 3/3 | 3/3 |
| B3 | 89/92 | 88/92 |
| B4 | 24/24 | 24/24 |
| B5 | 62/63 | 62/63 |
| B6 | 47/47 | 47/47 |

## Cuidados

- **Pesos Preview:** a Mistral avisa que vêm melhorias; a nota vale para estes pesos.
- **Português:** num texto longo (1.573 palavras, pensar low, temperatura 1,0) apareceram 14 caracteres de japonês e
  chinês e um trecho em inglês no meio das frases. Texto curto saiu limpo. Para código não pesou.
- **Licença** (Mistral 5 Ecosystem Open-Weight License): uso comercial permitido; oferecer o modelo como serviço de
  API a terceiros exige licença separada da Mistral.
- Velocidade aqui: 62–73 tok/s na geração com MTP (aceitação ~73%), ~200 tok/s de leitura num prompt curto.
