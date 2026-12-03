# Caso de uso: modelos de 35B num notebook de 24 GB, sem estourar a memória (dezembro de 2026)

**Pergunta:** a mesma régua da estação (P4 curta: A1, A3, A4 e B6, máximo 169, 15 minutos por bug, testes escondidos,
agente pi, pensando medium) roda num **MacBook Pro M5 Pro com 24 GB de memória unificada**, sem GPU dedicada, com o
dono usando o computador ao mesmo tempo (navegador aberto)? E quais modelos de 35B cabem sem levar a máquina ao swap?

## Resultado

| Modelo | Motor | P4 curta (169) | Tempo | Estouros | Memória do motor |
|---|---|---|---|---|---|
| **MiniCPM-V 4.7 35B-A3B**, experts int4, **sem roteadores treinados** | prefetchable-store (exact) | **159** | **18,8 min** | 0 | ~8 GB (cache 6 GB) |
| Inkling 2 Mini (pesos do autor do motor) | prefetchable-store (exact) | 159 | 40 min | 2 | ~9,7 GB (cache 6 GB) |
| Qwen3.6-35B-A3B Q3, Qwen3.8-27B IQ2, MiniCPM 35B Q2 | Magnitude 0.3.14 | não rodaram | — | — | ver abaixo |

Por bug (escondidos, segundos): MiniCPM A1 22/24 (75) · A3 78/86 (582) · A4 12/12 (111) · B6 47/47 (361).
Inkling A1 24/24 (254) · A3 78/86 (900, estouro) · A4 12/12 (347) · B6 45/47 (900, estouro, ver "B6 duvidoso").
Arquivos: `resultados-mac/`.

Referências da estação nos mesmos 4 bugs: Hy4 168 · Flash IQ3_S 166 · Signal 2 163 · **MiniCPM Q6 159 (9 min)** ·
27B 159 · **Inkling SQ-20 158** · Flash UD-Q4 158. **No notebook, o MiniCPM em 4 bits chegou ao mesmo total da estação em
6 bits (por bug, os perfis diferem), no dobro do tempo, sem placa de vídeo e sem roteador treinado.**

**Piso da régua:** sem mexer em nada, os testes escondidos já passam 16 + 75 + 8 + 46 = **145** dos 169 (medido direto nos
commits dos bugs). Na estação, as duas rodadas que não editaram nada deram 144: um teste do B6 oscila (45 ou 46).
As barras começam no menor valor, 144.

## O que aprendemos (em ordem de dor)

1. **O motor do Magnitude 0.3.14 não compila o caminho "experts no SSD" neste Mac** (M5 Pro, macOS 27.2): em três
   modelos MoE o compilador de shaders do sistema fica dezenas de minutos a 100% num núcleo em "Compiling 2%". Um
   modelo de 1B (cabe na memória, mesmo contexto de 256K) compilou em 20 s — o contexto não é a causa. Num Mac de
   24 GB, todo MoE de 35B cai nesse caminho (o modelo inteiro pede ~17 GB).
2. **O prefetchable-store rodou de primeira** e aceitou um modelo que o autor não publicou: o MiniCPM-V 4.7 tem o texto
   na mesma forma do Qwen3.6-35B-A3B (`qwen3_5_moe_text`, 40 camadas, 256 experts, top-8, mesmos nomes de tensores).
   O conversor do Qwen serviu com uma linha a mais (aceitar o `model_type` do MiniCPM) e a visão pulada; 70 GB em bf16
   viraram 21 GB em 22 minutos, com o portão bit a bit do conversor aprovado. O treinador dos roteadores não é público:
   rodou sem roteador (o acerto do cache de experts ficou em 92–95%).
3. **Memória travada leva o macOS ao swap mesmo com folga:** com o cache de experts travado (mlock), o sistema fez swap
   com 45% de memória livre. A regra "qualquer swap derruba" derrubou uma rodada sã; ficou "swap crescer mais de 512 MB".
4. **O motor tem um vigia de memória próprio que só liga com cache automático:** com cache fixo (como rodamos a P4) ele
   fica desligado. Ligado à mão e regulado para agir antes do vigia externo (encolhe abaixo de 35% livre, devolve acima
   de 50%), sob pressão real o cache caiu de 6 para 2 GB e o motor de 7,8 para 2,0 GB em menos de 5 s, sem cair.
5. **Cache "purgeable"** (o sistema pode retomar a memória na hora) não perde velocidade no decode, mas exige os experts
   do prefill na CPU: −14% no prefill de 4,5k tokens. Velocidade do MiniCPM × cache: 6 GB 52 · 4 GB 46 · 3 GB 42 tok/s.
6. **Prefill a frio é o gargalo** (70–160 tok/s conforme o prompt); o reaproveitamento de prefixo do servidor deixa os
   turnos seguidos do agente em 2–4 s até o primeiro token.
7. **Um modelo por vez, com soneca:** no notebook há outro servidor de modelos (o do assistente do dia a dia). O padrão
   adotado: porta sempre leve, modelo acorda no primeiro pedido (~1 s) e dorme após 300 s; antes de acordar, pede ao
   outro servidor que durma e confere (se não dormir, recusa); se o outro acordar, o nosso cede.

## Erros nossos (para não repetir)

- Rodar um teste de prefill **sem vigia de memória**: a máquina chegou a 90% e o dono matou o processo.
- Testar o disparo do vigia "de verdade" com um serviço real ao lado: derrubou uma compilação em andamento. Hoje o
  vigia tem modo de ensaio.
- O primeiro vigia matava o **grupo** de processos: não alcançava o agente, que o executor põe em sessão própria.
  Hoje derruba a **árvore** de descendentes.
- Usar uma porta de teste sem conferir: era a porta interna do outro servidor de modelos e o teste acordou um modelo.

## B6 duvidoso (Inkling) e duas correções propostas ao executor

No B6 do Inkling (estouro), o diff saiu vazio, mas na árvore do agente o arquivo de teste coletou 47 testes (45 ok);
na árvore intacta do bug ele coleta 46 (46 ok). A árvore mudou **depois** do diff. Hipótese: um processo aberto pelo
agente sobreviveu ao teto e editou durante a nota (o executor mata só o agente, e o agente roda em sessão própria).
Propostas para `scripts/rodar.py` (valem para a estação também):
1. no estouro, matar a **árvore inteira** do agente antes de calcular o diff e a nota;
2. guardar a sessão do agente (no estouro, o modo `-p` não deixa log nenhum).

## Fine-tune: da estação para o notebook

O formato do prefetchable não carrega LoRA à parte: o caminho é **fundir a LoRA no modelo bf16 e converter de novo**
(a conversão do MiniCPM está provada: 22 minutos).
- **Caminho pronto:** existe uma LoRA treinada com RL dentro do pi para o **Inkling 2 Mini**
  (`harness-hub/Inkling-2-Mini-pi-adapted`). Para o 27B, as LoRAs dessa família (think-pi, hermes) empataram com o guardião sem LoRA
  (455 × 456, dentro do ruído). Teste proposto: fundir na estação, converter para o notebook e rodar a P4 curta contra os 159 do
  Inkling sem LoRA.
- **Caminho nosso (MiniCPM):** não há LoRA pública para o MiniCPM-V 4.7 nem para o Qwen3.6-35B-A3B. Proposta: treinar
  na estação (QLoRA, duas placas) com rastros de sessões do agente que deram certo nos repositórios A e B, fundir em
  bf16, levar o modelo fundido para o notebook e converter. **Portão:** passar dos 159 na P4 curta e não piorar a
  conversa em português. Treinar com o pensamento no mesmo modo em que vai rodar (hipótese, ainda não medida: a LoRA
  treinada sem pensar ficou 5 pontos abaixo no 27B, dentro do ruído).

## Limites

Uma rodada por modelo; uma máquina. O MiniCPM do notebook é 4 bits e sem roteador; o da estação é 6 bits pelo Strata —
mesma nota, pesos diferentes. Medições de velocidade com o navegador fechado.
