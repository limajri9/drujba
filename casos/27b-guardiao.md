# Caso de uso: o 27B "guardião" de dois produtos, de 3 para 5 bits (novembro de 2026)

**Pergunta:** qual versão do Qwen3.8-27B, numa estação com 2× RTX 5060 Ti 16 GB, é o melhor guardião de código para dois produtos Next.js/TypeScript (repositórios A e B)? A régua é a P4 (12 bugs reais, testes escondidos, 15 min por bug).

## A linha do tempo

| Data | Versão | Placas / VRAM | P4 (474) | Tempo | O que aprendemos |
|---|---|---|---|---|---|
| 31/10 | IQ3_S (3 bits), pensando | 1 placa | 459* | 76 min | *régua antiga (limite de tempo maior); serviu de guardião por 3 semanas |
| 23/11 | **Unsloth UD-Q4_K_M** + LoRA `pi-adapted` (harness-hub, treinada **sem pensar**) | 2 placas, 71% | **447** | 56 min | a LoRA economiza tokens, mas no nosso código errou por pressa |
| 24/11 | UD-Q4_K_M, **sem LoRA, pensando** (medium) | 2 placas, 71% | **452** | 59 min | pensar recuperou 5 pontos |
| 24/11 | UD-Q4_K_M + LoRA **`think-pi`** (treinada **pensando**) | 2 placas, 71% | P4 curta 156/169 | 11 min | empatou com o sem LoRA na P4 curta |
| 24/11 | **Unsloth UD-Q5_K_S** (5 bits) + LoRA `think-pi` | 2 placas, **79%** | **453** | **45 min** | mesma nota do melhor Q4, **25% mais rápido**; P4 curta 160/169; Ryū 100/100 |

Referências na mesma régua: Signal 2 Flash 459 (40 min), Qwen3.8-Flash-Next IQ3_S 459 (70 min), Hy4-Flash 455 (120 min).

## Decisão (24/11/2026)

O **UD-Q5_K_S** virou o peso oficial do 27B, em **duas versões**, cada uma com o adaptador treinado para o seu agente:

- **pi** (agente de código): LoRA `think-pi`, pensando (medium), temperatura 0,8, top-p 1,0;
- **Hermes** (assistente): LoRA `hermes-adapted`, **sem pensar** (a ficha do adaptador pede assim), mesma amostragem.

As duas leem o mesmo arquivo de peso e o mesmo cabeçote MTP. O Q4 foi apagado.

## Lições

1. **Benchmark de fabricante não previu o nosso resultado.** A LoRA `pi-adapted` promete a acurácia do modelo pensando sem pensar; no nosso código ela ficou 5 pontos abaixo do mesmo peso pensando.
2. **Pensar custa tempo, mas evita pressa.** Os bugs perdidos pela versão sem pensar foram resolvidos "rápido e errado" (ex.: 82 s e um teste escondido falhando).
3. **Mais bits não trouxeram nota, trouxeram eficiência.** De Q4 para Q5 a nota ficou igual (452 → 453) e o tempo caiu de 59 para 45 min. Com a LoRA `think-pi`, o modelo pensa menos por chamada.
4. **A régua de VRAM manda na escolha do peso.** Q5_K_S coube em 79% das duas placas com 64K de contexto e KV q8; Q6_K (22 GB) passaria de 85%.
5. **Detalhe de motor importa:** no llama.cpp 1.0 com rascunho MTP, `--no-spec-draft-backend-sampling` faz a amostragem do rascunho respeitar temperatura e min-p (o padrão deixava passar).
6. **Uma rodada só é pouco.** 4 pontos de diferença na P4 curta (4 bugs) viraram 1 ponto na P4 completa. Decisão de produção só com a P4 completa.

## Em aberto

- O Q5 **pensando sem LoRA** (o molde que fez 452 no Q4) ainda não foi medido.
- As duas versões serão calibradas com o uso real.
