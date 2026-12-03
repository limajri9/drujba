<h1 align="center">ж</h1>

# drujba

> **«Дружба дружбой, а табачок врозь»** — *drujba drujboi, a tabatchok vroz*: "amizade é amizade, mas o tabaco é separado". O nosso "amigos, amigos, negócios à parte".
>
> Aqui os modelos são amigos de todo mundo, mas a nota é separada: cada um mostra o que entrega.

![A subida do estúdio, em mangá: o primeiro pelotão de ciclistas puxa a subida (Signal 2 e Flash IQ3_S 459, guardião 456, três com 455), dois foram ficando (452 a 442), o Maxwell caiu e foi desclassificado (DSQ) e o 27B com pensar baixo ficou no laço (417, nenhuma edição).](graficos/subida.png)


Bancada de modelos de linguagem locais numa estação doméstica brasileira: **duas RTX 5060 Ti 16 GB** (Blackwell, sm_120, PCIe x8/x8), Ryzen 7 9800X3D, ~60 GB de RAM DDR5, NVMe 990 PRO, monitor na GPU integrada. Tudo roda offline.

O objetivo é escolher, por medida e não por tabela de fabricante, qual modelo local é confiável para programar em produtos reais (Next.js/TypeScript).

## Para que serve

Pequenos estúdios de software, microempresas, sindicatos e associações querem usar IA **na própria máquina**: sem mandar dados para a nuvem e sem pagar por token. A pergunta prática é uma só: **qual modelo entrega trabalho certo no computador que eu consigo ter?**

Tabela de fabricante não responde isso. Aqui cada modelo resolve bugs reais, com testes que ele não vê, dentro de limites de tempo, memória e temperatura que um pequeno negócio aguenta. A nota é o que passou nos testes. O tempo e o consumo vêm junto.

## A corrida, explicada

![Infográfico em seis quadros: a régua com os 12 bugs; o primeiro pelotão da P4 inteira (Signal 2 e Flash IQ3_S 459, guardião 27B 456, 27B com LoRAs e Hy4-Flash 455); quem foi ficando (452, 447, 442); o laço do pensar baixo (417, nenhuma edição); o desclassificado (Maxwell, 146 na curta, 55 no Ryū); e quem só correu a curta, incluindo o notebook de 24 GB com 159.](graficos/corrida.svg)

## Como funciona

```mermaid
flowchart LR
    B["Bug real<br/>(relato, sem a solução)"] --> A["Agente pi +<br/>modelo local"]
    A --> C["Correção no código"]
    C --> T["Testes escondidos<br/>(o modelo nunca vê)"]
    T --> N["Nota por bug<br/>+ tempo + linhas mudadas"]
    V["Vigia: 83 °C, 350 W,<br/>erro de driver, memória 75%"] -. derruba se passar .-> A
```

Uma rodada da **P4 curta** leva cerca de uma hora (4 bugs). A **P4 inteira** tem 12 bugs. Cada bug tem 15 minutos.

## Primeiros resultados (novembro e dezembro de 2026)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="graficos/p4-curta-escuro.svg">
  <img alt="P4 curta: nota de cada modelo acima do piso de 145, de 169 possíveis. Hy4-Flash 168, Flash IQ3_S 166, 27B com LoRA hermes 165, 27B pelo agente Hermes 164, guardião 27B e Signal 2 163; MiniCPM-V 4.7 e Inkling 2 Mini no notebook de 24 GB 159, empatados com o MiniCPM Q6 da estação." src="graficos/p4-curta-claro.svg">
</picture>

- **Os testes escondidos já dão 145 dos 169 sem nenhuma correção.** A disputa real é nos 24 pontos de cima, e a barra começa ali para mostrar isso sem exagero.
- **Um notebook sem placa de vídeo (MacBook Pro M5 Pro, 24 GB) chegou a 159** com o MiniCPM-V 4.7 em 4 bits, a mesma nota da estação com o mesmo modelo em 6 bits, no dobro do tempo. Detalhes e limites em `casos/mac-m5pro-24gb.md`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="graficos/entrega-tempo-escuro.svg">
  <img alt="P4 inteira: média de testes escondidos (de 474) contra minutos. Signal 2 459 em 40 min; Flash IQ3_S 459 em 70 min; guardião 27B 456 em 54 min; 27B com LoRAs 455; Hy4-Flash 455 em 120 min; 27B Q4 452; 27B Q4 com LoRA pi-adapted 447; 27B pelo agente Hermes 442 em 153 min." src="graficos/entrega-tempo-claro.svg">
</picture>

- **Mais tempo não comprou mais nota.** O Signal 2 ficou entre os mais altos (459, a um ponto da melhor rodada) no menor tempo, 40 minutos. O Hy4-Flash empata com os 27B e leva o dobro.
- **O agente também conta:** o mesmo 27B caiu de 456 para 442 e triplicou o tempo quando trocamos o agente pi pelo Hermes.

### Todos de uma vez

![A teia: todos os modelos em volta do centro, coloridos por situação (pelotão, foram ficando, laço, Ryū, só a curta, notebook, desclassificado), cada um com a sua nota.](graficos/teia.svg)

Tabela completa, com motor, placas e modo de pensar de cada rodada: `RANKING.md`. Os gráficos são gerados por `scripts/graficos.py` e `scripts/artes.py` a partir dela, seguindo o padrão em `graficos/PADRAO.md`.

## O que esta bancada oferece para quem decide

| Para decidir… | olhe | o que já dá para dizer |
|---|---|---|
| qual modelo programa melhor no meu código | nota **por bug**, não só o total (`resultados/`) | os modelos empatam no fácil e se separam em poucos bugs; um total igual pode esconder forças diferentes |
| se vale esperar mais por resposta | gráfico de entrega × tempo | o mais lento não foi o melhor; Signal 2 é o melhor custo-benefício até aqui (uma rodada) |
| se um modelo é confiável ou deu sorte | modelos com **duas rodadas** (média) | rodadas iguais variaram até 8 pontos; decisão séria pede repetição, como no guardião 27B (`casos/27b-guardiao.md`) |
| se roda sem placa de vídeo | `resultados-mac/` e o caso do notebook | 35B cabe em 24 GB de memória unificada com o motor certo, sem swap, com o dono usando a máquina |
| o que pode dar errado | `casos/` | travamentos, um modelo desclassificado e os erros da própria bancada, escritos para não repetir |
| tarefas fora da programação | `COMPETICAO.md`, `balcao/`, `ryu/` | atendimento, contas de negócio e criação visual entram como arenas próprias, com pesos publicados |

Tudo vem com a configuração do motor e a régua de recursos. Quem tiver uma máquina parecida pode prever o que vai encontrar. O método (régua, vigia, executor e corretores) está aberto. Os bugs e os testes ficam privados (ver abaixo).

## A régua

- **P4**: 12 bugs reais, tirados do histórico de dois repositórios privados (A e B, 6 bugs cada), com **testes escondidos** que o modelo não vê. O agente (o [pi](https://pi.dev)) recebe o relato do bug, lê o código, corrige e pode rodar testes. Nota = testes escondidos que passam. Também contamos os testes da pasta (para pegar quem quebra o vizinho), o tempo e as linhas mudadas.
- **15 minutos por bug** (900 s). Estourou, conta o que ficou.
- **P4 curta** (uma hora): os bugs A1, A3, A4 e B6, que mais separam os modelos. Máximo 169.
- **Régua de recursos**: VRAM, RAM, CPU e leitura do SSD no máximo **75% pelo pico** (exceções anotadas: até 80–85% em alguns MoE). Cada rodada tem um vigia (`scripts/vigia.sh`) que derruba o modelo se uma placa passar de 83 °C, se as duas somarem mais de 350 W por 6 s, ou se aparecer erro Xid do driver.
- Um modelo nas placas por vez.
- Limite de saída igual para todos: **32.768 tokens** por resposta (desde 24/11/2026 ~17h30).
- Vídeos e verificação do Ryū rodam com a CPU limitada a 75% (12 de 16 núcleos).
- Perfil de energia do sistema: **Performance** desde 24/11/2026 16:58 (as rodadas anteriores foram em Balanced; os modelos que dependem de CPU serão refeitos).

## Participação

O drujba é público para ser **lido e conferido**, mas ainda não aceita participação: estamos amadurecendo a régua,
as arenas e o formato dos resultados. Por enquanto não recebemos modelos para testar, pull requests nem issues.
Quando abrirmos, as regras vão estar em `CONTRIBUTING.md`.

## O que está aqui

| | |
|---|---|
| `RANKING.md` | a tabela, gerada a partir dos resultados |
| `resultados/*.json` | nota por bug (código A1–B6), testes da pasta, segundos, estouro e linhas mudadas |
| `scripts/rodar.py` | o executor da P4 (precisa dos repositórios e dos testes, que não são públicos) |
| `scripts/vigia.sh` | vigia de temperatura, consumo e Xid |
| `scripts/vel.py` | teste de velocidade (código, texto, JSON e um prompt de 44 mil tokens) |
| `scripts/montar.py` | gera `resultados/` e `RANKING.md` |
| `scripts/graficos.py`, `scripts/artes.py`, `scripts/estilo.py` | geram os gráficos e as artes de `graficos/` a partir dos resultados; o padrão visual está em `graficos/PADRAO.md` |
| `balcao/` | arena Balcão: 10 tarefas de negócio (empresas fictícias) e o corretor automático |
| `ryu/` | arena Criação: enunciado e verificador do dragão (a cena é privada) |
| `casos/` | casos de uso: o 27B guardião de 3 para 5 bits; o Maxwell, estável e desclassificado; **35B num notebook de 24 GB** (`mac-m5pro-24gb.md`); **Inkling 2 Mini, uma placa ou duas** (`inkling-2-mini.md`) |
| `resultados-mac/` | P4 curta no MacBook Pro M5 Pro 24 GB (fora do RANKING, que é da estação) |

## O que NÃO está aqui, de propósito

Os relatos dos bugs, os testes escondidos, os diffs e os logs. Eles vêm de código de clientes e contêm segredos de teste. A ligação entre os códigos A1–B6 e os commits reais fica fora do repositório.

## Leituras até agora (novembro e dezembro de 2026)

- **Signal 2** (ajuste do Qwen3.8-Flash-Next) é o melhor custo-benefício para código: 459, a um ponto da melhor rodada, no menor tempo (uma rodada).
- **O guardião** (Qwen3.8-27B UD-Q5_K_S, sem LoRA, pensando medium) teve a maior média entre os 27B em duas rodadas (460/452), empatado com as versões com LoRA. Caso completo em `casos/27b-guardiao.md`.
- **Duas rodadas iguais variaram até 8 pontos:** decisão só com P4 completa repetida.
- **Hy4-Flash** resolve mais bugs por inteiro, mas é ~3× mais lento.
- A **LoRA do pi** no Qwen3.8-27B, sem pensar, perdeu 5 pontos para o mesmo peso pensando: no nosso código, a economia de tokens custou acerto.
- **Quantização de 4 bits** do Flash, com um terço dos experts vindo do SSD, foi 3× mais lenta e não ganhou da de 3 bits.
- Benchmarks de fabricante (SWE-bench, Terminal Bench) não previram a ordem do nosso ranking.
