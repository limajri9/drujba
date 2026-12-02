<h1 align="center">ж</h1>

# drujba

> **«Дружба дружбой, а табачок врозь»** — *drujba drujboi, a tabatchok vroz*: "amizade é amizade, mas o tabaco é separado". O nosso "amigos, amigos, negócios à parte".
>
> Aqui os modelos são amigos de todo mundo, mas a nota é separada: cada um mostra o que entrega.


Bancada de modelos de linguagem locais numa estação doméstica brasileira: **duas RTX 5060 Ti 16 GB** (Blackwell, sm_120, PCIe x8/x8), Ryzen 7 9800X3D, ~60 GB de RAM DDR5, NVMe 990 PRO, monitor na GPU integrada. Tudo roda offline.

O objetivo é escolher, por medida e não por tabela de fabricante, qual modelo local é confiável para programar em produtos reais (Next.js/TypeScript).

## A régua

- **P4**: 12 bugs reais, tirados do histórico de dois repositórios privados (A e B, 6 bugs cada), com **testes escondidos** que o modelo não vê. O agente (o [pi](https://pi.dev)) recebe o relato do bug, lê o código, corrige e pode rodar testes. Nota = testes escondidos que passam. Também contamos os testes da pasta (para pegar quem quebra o vizinho), o tempo e as linhas mudadas.
- **15 minutos por bug** (900 s). Estourou, conta o que ficou.
- **P4 curta** (uma hora): os bugs A1, A3, A4 e B6, que mais separam os modelos. Máximo 169.
- **Régua de recursos**: VRAM, RAM, CPU e leitura do SSD no máximo **75% pelo pico** (exceções anotadas: até 80–85% em alguns MoE). Cada rodada tem um vigia (`scripts/vigia.sh`) que derruba o modelo se uma placa passar de 83 °C, se as duas somarem mais de 350 W por 6 s, ou se aparecer erro Xid do driver.
- Um modelo nas placas por vez.
- Limite de saída igual para todos: **32.768 tokens** por resposta (desde 24/11/2026 ~17h30).
- Vídeos e verificação do Ryū rodam com a CPU limitada a 75% (12 de 16 núcleos).
- Perfil de energia do sistema: **Performance** desde 24/11/2026 16:58 (as rodadas anteriores foram em Balanced; os modelos que dependem de CPU serão refeitos).

## O que está aqui

| | |
|---|---|
| `RANKING.md` | a tabela, gerada a partir dos resultados |
| `resultados/*.json` | nota por bug (código A1–B6), testes da pasta, segundos, estouro e linhas mudadas |
| `scripts/rodar.py` | o executor da P4 (precisa dos repositórios e dos testes, que não são públicos) |
| `scripts/vigia.sh` | vigia de temperatura, consumo e Xid |
| `scripts/vel.py` | teste de velocidade (código, texto, JSON e um prompt de 44 mil tokens) |
| `scripts/montar.py` | gera `resultados/` e `RANKING.md` |
| `balcao/` | arena Balcão: 10 tarefas de negócio (empresas fictícias) e o corretor automático |
| `ryu/` | arena Criação: enunciado e verificador do dragão (a cena é privada) |
| `casos/` | casos de uso: o 27B guardião de 3 para 5 bits; o Maxwell, estável e desclassificado; **35B num notebook de 24 GB** (`mac-m5pro-24gb.md`) |
| `resultados-mac/` | P4 curta no MacBook Pro M5 Pro 24 GB (fora do RANKING, que é da estação) |

## O que NÃO está aqui, de propósito

Os relatos dos bugs, os testes escondidos, os diffs e os logs. Eles vêm de código de clientes e contêm segredos de teste. A ligação entre os códigos A1–B6 e os commits reais fica fora do repositório.

## Leituras até agora (novembro de 2026)

- **Signal 2** (ajuste do Qwen3.8-Flash-Next) é o melhor custo-benefício para código: nota máxima no menor tempo (uma rodada).
- **O guardião** (Qwen3.8-27B UD-Q5_K_S, sem LoRA, pensando medium) teve a maior média entre os 27B em duas rodadas (460/452), empatado com as versões com LoRA. Caso completo em `casos/27b-guardiao.md`.
- **Duas rodadas iguais variaram até 8 pontos:** decisão só com P4 completa repetida.
- **Hy4-Flash** resolve mais bugs por inteiro, mas é ~3× mais lento.
- A **LoRA do pi** no Qwen3.8-27B, sem pensar, perdeu 5 pontos para o mesmo peso pensando: no nosso código, a economia de tokens custou acerto.
- **Quantização de 4 bits** do Flash, com um terço dos experts vindo do SSD, foi 3× mais lenta e não ganhou da de 3 bits.
- Benchmarks de fabricante (SWE-bench, Terminal Bench) não previram a ordem do nosso ranking.
