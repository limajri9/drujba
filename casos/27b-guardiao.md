# Caso de uso: o 27B "guardião" de dois produtos, de 3 para 5 bits (novembro de 2026)

**Pergunta:** qual versão do Qwen3.8-27B, numa estação com 2× RTX 5060 Ti 16 GB, é o melhor guardião de código para dois produtos Next.js/TypeScript (repositórios A e B)? A régua é a P4 (12 bugs reais, testes escondidos, 15 min por bug).

## A linha do tempo

| Data | Versão | Placas / VRAM | P4 (474) | Tempo | O que aprendemos |
|---|---|---|---|---|---|
| 31/10 | IQ3_S (3 bits), pensando | 1 placa | 459* | 76 min | *régua antiga (limite de tempo maior); serviu de guardião por 3 semanas |
| 23/11 | **Unsloth UD-Q4_K_M** + LoRA `pi-adapted` (harness-hub, treinada **sem pensar**) | 2 placas, 71% | **447** | 56 min | a LoRA economiza tokens, mas no nosso código errou por pressa |
| 24/11 | UD-Q4_K_M, **sem LoRA, pensando** (medium) | 2 placas, 71% | **452** | 59 min | 5 pontos acima da pi-adapted, dentro do ruído |
| 24/11 | UD-Q4_K_M + LoRA **`think-pi`** (treinada **pensando**) | 2 placas, 71% | P4 curta 156/169 | 11 min | 3 pontos abaixo do sem LoRA (159) na P4 curta, uma rodada |
| 24/11 | **Unsloth UD-Q5_K_S** (5 bits) + LoRA `think-pi` | 2 placas, **79%** | **453** | **45 min** | nota igual à do melhor Q4; numa 2ª rodada (25/11) fez 457 em 57 min; P4 curta 160/169; Ryū 100/100 |

Referências com o mesmo limite de tempo (rodadas ✱, condições antigas): Signal 2 Flash 459 (40 min), Qwen3.8-Flash-Next IQ3_S 459 (70 min), Hy4-Flash 455 (120 min).

## A disputa do posto (noite de 24 para 25/11/2026)

Todos no mesmo peso **UD-Q5_K_S**, P4 completa, duas rodadas para os finalistas. Pela primeira vez a P4 rodou também pelo agente **Hermes** (mesmo enunciado, mesma pasta, mesmos testes escondidos, só terminal e arquivos).

| Competidor | Agente | Rodadas | Média | Bugs inteiros | Minutos |
|---|---|---|---|---|---|
| **sem LoRA, pensando medium** | pi | 460 / 452 | **456** | 7 / 7 | 54 / 53 |
| LoRA `think-pi`, pensando medium | pi | 453 / 457 | 455 | 7 / 7 | 45 / 57 |
| LoRA `hermes`, sem pensar | Hermes | 456 / 454 | 455 | 4 / 5 | **34** / 61 |
| sem LoRA, medium | Hermes | 442 | — | 3 | 153 |
| sem LoRA, **low** | pi | 417 | — | 0 | 180 |
| sem LoRA, **low** | Hermes | 417 | — | 0 | 180 |

- **Escolhido para uso: sem LoRA, pensando medium, pelo pi.** Não é vencedor: é empate técnico (maior média por 1 ponto; bugs inteiros 7/7, iguais aos do think-pi). Empate técnico com os outros dois finalistas. A variação entre duas rodadas iguais chegou a 8 pontos.
- **Em low, o 27B sem LoRA não funciona como agente:** nos dois agentes ele lê arquivos grandes, enche o contexto de 64K, resume e recomeça, sem nenhuma edição em 15 minutos (417 = o que já passava).
- **Pelo Hermes, o modelo sem LoRA trava no repositório grande:** o Hermes não resume a conversa quando o contexto enche. A LoRA `hermes` resolve isso: pensa zero e termina rápido.

## Escolha de uso (25/11/2026)

Escolha prática para o dia a dia da estação, entre configurações empatadas no ruído; não é resultado da competição.

- **Guardião = Qwen3.8-27B UD-Q5_K_S sem LoRA, pensando medium, pelo pi** (temperatura 1,0, top-p 0,95, top-k 20).
- **Hermes = o mesmo peso com a LoRA `hermes`, sem pensar** (o assistente do dia a dia, o mais rápido).
- O peso Q4 e a versão de 3 bits saíram da máquina.

## Lições

1. **A promessa da LoRA não se confirmou, nem caiu.** A `pi-adapted` promete a acurácia do modelo pensando, sem pensar. No nosso código ela ficou 5 pontos abaixo do mesmo peso pensando (447 × 452, uma rodada cada, condições antigas). Isso está dentro do ruído (rodadas iguais variaram até 8 pontos).
2. **Pensar custa tempo, mas evita pressa.** Os bugs perdidos pela versão sem pensar foram resolvidos "rápido e errado" (ex.: no B6, 82 s e 45 de 47 testes, o mesmo que já passava sem edição).
3. **Mais bits não trouxeram nota.** De Q4 (rodada ✱) para Q5 a nota ficou igual (452 → 453 e 457), e o tempo ficou em 45–57 min contra 59 (uma rodada do Q4). Com a LoRA `think-pi`, o modelo pensa menos por chamada.
4. **A régua de VRAM manda na escolha do peso.** Q5_K_S coube em 79% das duas placas com 64K de contexto e KV q8; Q6_K (22 GB) passaria de 85%.
5. **Detalhe de motor importa:** no llama.cpp 1.0 com rascunho MTP, `--no-spec-draft-backend-sampling` faz a amostragem do rascunho respeitar temperatura e min-p (o padrão deixava passar).
6. **Uma rodada só é pouco.** 4 pontos de diferença na P4 curta (4 bugs) viraram 1 ponto na P4 completa. Decisão de produção só com a P4 completa.

## Em aberto

- O Q5 pensando sem LoRA foi medido depois: é o próprio guardião (460/452).
- As duas versões serão calibradas com o uso real.
