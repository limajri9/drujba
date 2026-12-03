# Caso: Maxwell-V1-Flash — estável, bom de raciocínio, desclassificado como agente (18–24/11/2026)

## O modelo

- **Maxwell-V1.0-Flash**, MoE de 35B no total e ~3B ativos (45 camadas, 256 experts, 12 por token + 1 compartilhado, atenção block-sparse com indexador), Apache 2.0, só texto.
- GGUF usado: **AtomicChat `AD-Q6_K-Q5_K`** (27,2 GB). Na ficha dele, acerta o mesmo próximo token do BF16 em 90,9% (KLD 0,070). A própria ficha avisa que o modelo é sensível a quantização (85,7% em 4,6 bits).
- Motor: porte não oficial `maxwell-moe-port.patch` sobre o llama.cpp `d3c3e242c`. Em novembro, o suporte oficial era um PR em rascunho no llama.cpp; o nosso porte roda atenção densa em todas as posições (não usa o caminho esparso do indexador).

## O que medimos

| Data | Prova | Resultado |
|---|---|---|
| 18–19/11 | Velocidade (uma placa, 75%) | 299–323 tok/s de leitura de prompt, 24–41 tok/s de saída, VRAM 66–71% |
| 19/11 | **P2** (20 problemas de raciocínio em português) | **20/20 nas duas configurações** (prova anterior ao drujba; resultados não publicados aqui) |
| 19/11 | P4 (12 bugs, **25 min/bug**, régua antiga, uma placa) | 295 (configuração inicial, 10 bugs) e **423/474** (configuração final); na mesma régua antiga: K2 447, MiniCPM 437 (rodadas anteriores ao drujba, sem arquivo publicado aqui) |
| 19/11 | Estabilidade (tela e CUDA na mesma RTX) | **15 erros Xid 8** no motor dele (`CUDA error: the launch timed out`), 3 quedas ou travas da interface |
| 24/11 | Estabilidade (tela na GPU integrada, duas RTX livres) | **0 Xid em ~65 min**, 72% de VRAM por placa, 71 °C, 170 W no pico somando as duas |
| 24/11 | **P4 curta** (4 bugs, 15 min/bug) | **146/169**, 2 pontos acima do piso; abaixo dele no grid só as rodadas que travaram (144). Em 3 dos 4 bugs não editou nada e estourou o tempo; no A4 mudou 44 linhas e ganhou 2 testes acima do piso (144). Rodada nas condições antigas (energia Balanced, limite de saída anterior): merece nova rodada |
| 24/11 | **Ryū** (arena Criação), tentativa 1 | **55/100**: nenhuma edição; a resposta acabou no limite de 16.384 tokens de saída |
| 24/11 | Ryū, tentativa 2 (limite igualado em 32.768) | **55/100**: nenhuma edição em 26 minutos; de novo a resposta acabou no limite |

## Leitura

- **Raciocínio em texto: muito bom** (P2 20/20, acertou a pergunta de memória de 44 mil tokens).
- **Como agente com ferramentas, no nosso agente (pi): fraco.** Nas tarefas longas ele gasta a resposta raciocinando e não chega a chamar a ferramenta de edição.
- **O Xid de 19/11 não era defeito do modelo:** era a tela e o CUDA dividindo a mesma placa. Com a tela na GPU integrada, ficou estável.

## Erros nossos (para não repetir)

1. **Gravamos um vídeo na CPU enquanto o Maxwell fazia o 1º bug da P4 curta** (os dois disputaram a CPU por ~10 min). Refizemos o bug com a máquina livre: o mesmo 16/24. A nota não mudou, mas a prova ficou suja até ser refeita.
2. **Limite de saída desigual na 1ª tentativa do Ryū:** o Maxwell estava com 16.384 tokens e o 27B com 32.768. Igualamos todos em 32.768 e demos a 2ª tentativa.
3. **A P4 de 19/11 usou outra régua** (25 min por bug, uma placa, outra configuração de memória). Ela não se compara direto com a P4 curta de 24/11.
4. **O script da fila foi criado sem permissão de execução**, o que atrasou a rodada do Maxwell em ~20 min (sem efeito na nota).

## Limitações desta avaliação

- Amostras pequenas: 4 bugs na P4 curta, 2 tentativas no Ryū, uma rodada de cada.
- **Só testamos o Maxwell pensando em nível medium.** Como as falhas foram respostas inteiras gastas no limite de tokens, é possível que com o raciocínio baixo ou desligado ele chegasse a editar. Não medimos.
- Só medimos dentro de um agente (pi). Em outro agente o comportamento pode ser diferente.
- O GGUF é de terceiros e o motor é um porte não oficial; o modelo perde mais com quantização que a média.

## Decisão

**Desclassificado para as próximas etapas e removido em 24/11/2026.** Fica o registro: estável com a tela fora da placa de cálculo, ótimo em raciocínio em português, e sem entrega como agente de código ou de criação na nossa régua.

## Correção de 03/12/2026

Na primeira versão deste caso escrevemos que o Maxwell "mudou uma linha" em 3 bugs. Estava errado: naquela data, `linhas: 1` no resultado queria dizer diff vazio. Ele não editou nada nesses 3 bugs. A curta também rodou antes de igualarmos o limite de saída e trocarmos o perfil de energia, então a desclassificação se apoia no Ryū (55 nas duas tentativas, a 2ª já com 32.768) e a curta fica para refazer.
