# ж drujba — competição de IA local (aprovada em 24/11/2026)

**Propósito:** IA local para quem não tem datacenter: pequenos estúdios de tecnologia, microempresários, vendas e suporte em sistemas especializados de **sindicatos e associações**. A pergunta da competição não é "quem gera mais tokens por segundo". É **"quem entrega trabalho certo, numa máquina que um pequeno negócio consegue ter"**.

## Regras de entrada

- Roda inteiro na máquina de referência (2× RTX 5060 Ti 16 GB, ~60 GB de RAM), sem nuvem.
- Respeita a régua: VRAM, RAM e CPU até 75% pelo pico (até 80–85% em alguns MoE e no 27B, por exceção anotada; o Hy4 rodou a 85%), conferida num ensaio antes da prova.
- Zero erro de driver (Xid) e nenhuma parada do vigia (83 °C, 350 W, bomba, CPU 90 °C) durante as provas.
- Modelo sem censura não compete em prova com terminal ou repositório.

## As arenas

| Arena | Para quem | Prova | Peso |
|---|---|---|---|
| **Estúdio** | pequeno estúdio de software | **P4**: 12 bugs reais de dois produtos Next.js/TypeScript, testes escondidos | 30% |
| **Atendimento especializado** | sindicatos e associações | **A3G**: 142 perguntas de associado (régua interna de atendimento): acertar o fato, escalar quando deve, não inventar, não expor detalhe técnico | 25% |
| **Raciocínio em português** | todos | **P2**: 20 problemas em PT-BR (contas, lógica, regimento) | 10% |
| **Agente com ferramentas** | todos | **P3**: tarefas em PT-BR pelo Hermes, nota contra a fonte | 15% |
| **Balcão** (nova) | microempresário e vendas | **PV**: 10 tarefas de negócio: proposta comercial, resposta a cliente insatisfeito, cobrança educada, preço com margem (a conta é conferida por programa), resumo de planilha, post de divulgação | 10% |
| **Criação** (nova) | estúdio criativo, vitrine, marketing visual | **Ryū**: numa cena voxel pronta (pagode de 5 andares, 21.679 voxels, WebGL2 puro), pôr um dragão ryū voando em volta do pagode sem tocar em nada do mundo. Correção por programa (`ryu/verificar.mjs`, 0–100): abre sem erro 20, mundo estático intacto (mesma assinatura dos voxels por cor) 20, dragão visível 20, em movimento 15, inteiro no quadro 10, só cores da paleta 10, teto de 32 mil voxels 5. A beleza é nota à parte, dada pelo júri humano | 10% |
| Exibição | — | **Pagoda Defense**: um jogo inteiro numa resposta (não pontua) | — |

## Como a nota é contada

- Cada arena vale de 0 a 100, normalizada pelo máximo possível.
- **Entrega conta mais que velocidade.** O tempo só entra de duas formas:
  1. **limite útil**: o que não termina no tempo de um pedido real (15 min por bug na P4) não pontua;
  2. **desempate**, entre notas iguais.
- **Penalidades:**
  - quebrar teste que já passava;
  - inventar fato no atendimento;
  - expor dado técnico ou pessoal;
  - resposta vazia.
- **Medalhas por arena e ranking geral ponderado.** Um modelo pode ser o campeão do Balcão sem ser o do Estúdio, e isso também é resultado.

## O que é público e o que não é

- **Públicas:** as notas, as penalidades, o consumo e a configuração de cada motor.
- **Privados:** os bugs, as perguntas do A3G e os textos de associados. A régua não pode virar treino de ninguém, e o conteúdo é de cliente.
- **A PV (Balcão)** pode ser 100% pública, porque será escrita do zero, com empresas fictícias.
- **A cena do Ryū** fica privada (a origem do arquivo não está documentada); publicamos as notas, as checagens e as imagens dos resultados.
- Referência do Ryū: o Flash IQ3_S fez em 12/10/2026, com 1.233 voxels (22.912 no total), 0 erros e o mundo intacto.

## Decisões

- Aprovados em 24/11/2026: arenas, pesos, a PV (Balcão) e o Ryū. Nome: **drujba (ж)**.
- Público desde 02/12/2026, só para leitura: participação ainda fechada (`CONTRIBUTING.md`).

## Desclassificados

- **Maxwell-V1-Flash AD-Q6_K-Q5_K** (24/11/2026). Estabilidade: passou (0 Xid em ~65 min nas duas placas, com a tela na iGPU; em 19/11, com a tela na mesma RTX, tinha dado 15 Xid). Estúdio (P4 curta): 146/169, o último; em 3 de 4 bugs não editou nada e estourou o tempo (no A4 mudou 44 linhas); rodada nas condições antigas, a refazer. Criação (Ryū): 55/100 nas duas tentativas (limite de saída 16k e depois 32k igual aos outros, 8 e 26 minutos), sem escrever nada no arquivo; as respostas acabaram no limite de tokens sem nenhuma edição. Não se classificou para as próximas etapas; o peso foi apagado. Caso completo, com os nossos erros e as limitações: `casos/maxwell.md`.
