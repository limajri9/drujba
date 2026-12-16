<h1 align="center">ж</h1>

# drujba

> **«Дружба дружбой, а табачок врозь»** — *drujba drujboi, a tabatchok vroz*: "amizade é amizade, mas o tabaco é separado". O nosso "amigos, amigos, negócios à parte".
>
> Aqui os modelos são amigos de todo mundo, mas a nota é separada: cada um mostra o que entrega.


Bancada de modelos de linguagem locais numa estação doméstica brasileira: **duas RTX 5060 Ti 16 GB** (Blackwell, sm_120, PCIe x8/x8), Ryzen 7 9800X3D, ~60 GB de RAM DDR5, NVMe 990 PRO, monitor na GPU integrada. Tudo roda offline.

O objetivo é escolher, por medida e não por tabela de fabricante, qual modelo local é confiável para programar em produtos reais (Next.js/TypeScript).

## Para que serve

Pequenos estúdios de software, microempresas, sindicatos e associações querem usar IA **na própria máquina**: sem mandar dados para a nuvem e sem pagar por token. A pergunta prática é uma só: **qual modelo entrega trabalho certo no computador que eu consigo ter?**

Tabela de fabricante não responde isso. Aqui cada modelo resolve bugs reais, com testes que ele não vê, dentro de limites de tempo, memória e temperatura que um pequeno negócio aguenta. A nota é o que passou nos testes. O tempo e o consumo vêm junto.

## Rodada de 11/12/2026: P4 inteira na caixa fechada

Seis configurações, uma por vez, na mesma madrugada. Detalhes, medidas e limites em `casos/p4-2026-12-11.md`.

![Placar da P4 de 11/12: Qwen4 FITQ 4.0 bpw no Maya 463 (8 bugs inteiros, 28,6 min); Signal 2 no Strata 462 (7, 29,6 min); Qwen4 IQ3_XXS no llama.cpp 460 (6, 20,1 min); Ling-3.2-air numa placa 445 (6, 114,8 min); Hy4-Flash parcial, 342 de 364 em 10 bugs; guardião 27B parcial, 232 de 248 em 8 bugs.](graficos/p4-2026-12-11-1-placar-ptbr.png)

- **Nota empatada:** 463, 462 e 460 ficam dentro do ruído (~4 pontos por rodada; uma rodada cada). O que separa é o
  número de bugs fechados por inteiro (8, 7 e 6) e o tempo (28,6, 29,6 e 20,1 minutos).
- **Signal 2 × Qwen4 FITQ:** durante a rodada, o FITQ (tudo nas placas, 4 bits por peso) leu o prompt a 3.367 tok/s e
  gerou a 126 tok/s; o Signal 2 (59,5 GB, parte dos experts na RAM e no SSD) leu a 923 tok/s e gerou a 100 tok/s.

![Signal 2 e Qwen4 FITQ: leitura do prompt 923 contra 3.367 tok/s (2.542 contra 4.846 em prompts de 8 mil+ tokens), geração 99,7 contra 126,1 tok/s, placas a 73%/76% contra 72%/71%, e a configuração de cada um.](graficos/p4-2026-12-11-2-signal2-fitq-ptbr.png)

- **Parciais:** o Hy4 parou em 10 de 12 bugs (CPU a 91–92 °C na carga do modelo) e o guardião em 8 de 12 (dois erros
  Xid 8 do driver no llama.cpp do ramo maxwell; no reteste no llama.cpp b12973, outro Xid 8 na mesma placa: o 27B
  denso derruba a placa nos dois motores e saiu de serviço). O FITQ virou o Qwen4 da casa. O Ling só roda numa placa:
  em duas, o motor cai.

![Testes escondidos por bug e por modelo: ninguém fecha o B1 (23 de 27) nem o B3 (88 de 92); e os cinco problemas da noite (Ling em duas placas, reserva de VRAM, CPU do Hy4, Xid 8 do guardião, limites da casa).](graficos/p4-2026-12-11-3-desafios-ptbr.png)

Versões em inglês: `graficos/p4-2026-12-11-*-en.png`. Os gráficos das seções abaixo incluem as rodadas de 11/12 e de 15/12.

## Rodada de 15/12/2026: dois DeepSeek contra o campeão

Nenhum dos dois passou o Qwen4 FITQ (463). O Maya-XS ficou em 435, 28 abaixo do campeão. O UD-IQ1_M repetiu o piso, 417, com estouro nos 12 bugs e nenhuma edição. Detalhe, carga e o Ryū em `casos/p4-2026-12-15.md`.

![Grade da P4 de 15/12: Qwen4 FITQ 463 de 474 (8 bugs inteiros, 29 min); DeepSeek Maya-XS 435 (5 bugs inteiros, 136 min, 28 abaixo do campeão); DeepSeek UD-IQ1_M 417, o piso (12 estouros, 0 linhas, 180 min, Ryū 55 de 100).](graficos/p4-2026-12-15-desafios-ptbr.svg)

Versão em inglês: `graficos/p4-2026-12-15-desafios-en.svg`.

## A corrida, explicada

![Infográfico em seis quadros: a régua com os 12 bugs; o pelotão da P4 inteira, do 442 ao 460, empatado dentro do ruído; o ruído medido em rodadas repetidas (8, 4 e 2 pontos); o laço do pensar baixo (417, nenhuma edição, o piso); o desclassificado (Maxwell, 146 na curta, a refazer, e 55 no Ryū); e quem só correu a curta, incluindo o notebook de 24 GB com 159.](graficos/corrida.svg)

O cartaz é anterior a 15/12. O Maya-XS (435) e o piso do UD-IQ1_M (417) estão na seção acima e no `RANKING.md`.

## Como funciona

```mermaid
flowchart LR
    B["Bug real<br/>(relato, sem a solução)"] --> A["Agente pi +<br/>modelo local"]
    A --> C["Correção no código"]
    C --> T["Testes escondidos<br/>(o modelo nunca vê)"]
    T --> N["Nota por bug<br/>+ tempo + linhas mudadas"]
    V["Vigia: 83 °C, 350 W, erro de driver,<br/>bomba parada, CPU 90 °C"] -. derruba se passar .-> A
```

Uma rodada da **P4 curta** leva até uma hora (4 bugs; nas rodadas medidas, de 9 a 52 minutos). A **P4 inteira** tem 12 bugs. Cada bug tem 15 minutos.

## Primeiros resultados (novembro e dezembro de 2026)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="graficos/p4-curta-escuro.svg">
  <img alt="P4 curta: nota de cada modelo acima do piso de 144, de 169 possíveis. Hy4-Flash 168, Qwen4 FITQ 167, Flash IQ3_S, Qwen4 IQ3_XXS e Signal 2 em 166; DeepSeek Maya-XS 156; Ling-3.2-air 155. Abaixo do piso, sem barra: Dory 138 e MiniCPM5 112. O UD-IQ1_M travou em 144 e fica fora do gráfico." src="graficos/p4-curta-claro.svg">
</picture>

- **Sem nenhuma edição, os testes escondidos já dão 144 dos 169.** É o que fizeram as duas rodadas que travaram sem tocar em arquivo. A disputa real é nos 25 pontos de cima, e a barra começa ali.
- **A curta é peneira, não ranking:** quase todos têm uma rodada só, nas condições antigas (✱), e as notas ficam a poucos pontos umas das outras.
- **Um notebook sem placa de vídeo (MacBook Pro M5 Pro, 24 GB) chegou a 159** com o MiniCPM-V 4.7 em 4 bits, o mesmo total da estação com o mesmo modelo em 6 bits, no dobro do tempo. É coincidência de total: por bug os perfis diferem (A1 22 × 16, A3 78 × 84). Detalhes e limites em `casos/mac-m5pro-24gb.md`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="graficos/entrega-tempo-escuro.svg">
  <img alt="P4 inteira: média de testes escondidos (de 474) contra minutos. Qwen4 FITQ 463 em 29 min; Signal 2 462 em 30 min; Qwen4 IQ3_XXS 460 em 20 min; Signal 2 nas condições antigas 459 em 40 min; Flash IQ3_S 459 em 70 min; guardião 27B 456; Hy4-Flash 455 em 120 min; Ling-3.2-air 445 em 115 min; 27B pelo agente Hermes 442 em 153 min; DeepSeek Maya-XS 435 em 136 min. O UD-IQ1_M ficou no piso 417 e fora do gráfico." src="graficos/entrega-tempo-claro.svg">
</picture>

- **435 separa do campeão e não separa do 442.** O Maya-XS ficou 28 abaixo de 463 (passa do ruído de 10 a 17 pontos) e 7 abaixo de 442 (não separa). Do 442 ao 463 o miolo continua uma rodada só. O tempo varia de 20 a 153 minutos, e pesa o número de estouros de 15 minutos.
- **Tempo:** o mesmo 27B levou 153 min pelo agente Hermes sem LoRA, contra 53–54 pelo pi e 34–61 pelo Hermes com a LoRA hermes. Agente, LoRA e modo de pensar mudam juntos nessas linhas, então isso não isola o agente. O 442 dessa rodada também tem ressalva: no repositório B ela não editou nada.

### Todos de uma vez

![A teia: todos os modelos em volta do centro, coloridos por situação (pelotão, laço, Ryū, só a curta, notebook, desclassificado), cada um com a sua nota.](graficos/teia.svg)

Tabela completa, com motor, placas e modo de pensar de cada rodada: `RANKING.md`. Os gráficos são gerados por `scripts/graficos.py` e `scripts/artes.py` a partir dela, seguindo o padrão em `graficos/PADRAO.md`.

## A subida, em mangá

![A subida do estúdio, em mangá: o pelotão de ciclistas puxa a subida (Signal 2 e Flash IQ3_S 459, guardião 456, três com 455), outros vêm atrás (452 a 442), o Maxwell caiu e foi desclassificado (DSQ) e o 27B com pensar baixo ficou no laço (417, nenhuma edição).](graficos/subida.png)

*Ilustração de 25/11, anterior à conferência de 03/12. O desenho separa "1º pelotão" e "foram ficando", mas no pelotão nenhuma diferença passa claramente do ruído; e Signal 2 e Flash rodaram nas condições antigas (✱) (ver [Quanto confiar nos números](#quanto-confiar-nos-números)).*


## O que esta bancada oferece para quem decide

| Para decidir… | olhe | o que já dá para dizer |
|---|---|---|
| qual modelo programa melhor no meu código | nota **por bug**, não só o total (`resultados/`) | os modelos empatam no fácil e diferem em poucos bugs; um total igual pode esconder forças diferentes |
| se vale esperar mais por resposta | gráfico de entrega × tempo | o tempo varia de 34 a 153 min sem diferença de nota fora do ruído; custo (energia, preço) ainda não foi medido |
| se um modelo é confiável ou deu sorte | modelos com **duas rodadas** (média) | rodadas iguais variaram 2, 4 e 8 pontos; por isso o `RANKING.md` agrupa em vez de numerar, e a decisão pede três rodadas |
| se roda sem placa de vídeo | `resultados-mac/` e o caso do notebook | 35B cabe em 24 GB de memória unificada com o motor certo, com o dono usando a máquina (o swap pode crescer até 512 MB; ver o caso) |
| o que pode dar errado | `casos/` | travamentos, um modelo desclassificado e os erros da própria bancada, escritos para não repetir |
| tarefas fora da programação | `COMPETICAO.md`, `balcao/`, `ryu/` | atendimento, contas de negócio e criação visual entram como arenas próprias, com pesos publicados |

Tudo vem com a configuração do motor e a régua de recursos. Quem tiver uma máquina parecida ganha uma referência do que esperar. O método (régua, vigia, executor e corretores) está aberto. Os bugs e os testes ficam privados (ver abaixo).

## Quanto confiar nos números

- **Amostra pequena:** quase tudo tem uma rodada. O ruído vem de três pares, todos do 27B denso (e um par mistura condições). Com tão poucos pares, o desvio real pode estar entre ~2 e ~14 pontos.
- **Peso dos bugs:** a nota soma testes, então A3 (86 testes) e B3 (92) pesam 37% do total. B1 e B3 nunca passam de 23/27 e 88/92 para ninguém, o que pode ser teste que falha pelo ambiente.
- **Estouro de tempo (rodadas sem ◆):** no estouro, o executor antigo matava o agente, mas processos abertos por ele podiam sobreviver e mexer na árvore durante a correção (caso visto no Mac). Isso pode afetar as rodadas antigas com estouro. Desde 03/12/2026 a caixa fechada mata a árvore inteira antes do diff e registra quantos processos sobraram (`sobreviventes`, esperado 0).
- **Vazamento possível da solução (rodadas sem ◆):** a pasta do agente era uma cópia do código no commit do bug, sem histórico. Mas o agente rodava com terminal e sem sandbox, e o repositório real (que tem a correção no histórico) estava na mesma máquina, inclusive por um link do `node_modules`. Os registros dessas rodadas guardam só a resposta final, então não dá para provar nem descartar que algum modelo olhou ali.
- **Caixa fechada (rodadas ◆, desde 03/12/2026):** o agente roda num bubblewrap com home vazia; vê só a pasta do bug e um `node_modules` congelado em camada temporária. O repositório real, os testes escondidos e o resto da máquina não existem lá dentro. A sessão inteira do agente fica gravada (privada, porque tem o código). Antes da primeira rodada ◆, os testes escondidos rodados pela caixa no código sem correção deram, bug a bug, o mesmo das rodadas sem edição (417): a caixa não muda a nota. Limite que fica: a rede é a da máquina (o agente precisa do modelo em 127.0.0.1); sem credenciais na caixa, os repositórios privados não abrem.
- **Uma rodada = duas execuções:** o repositório A e o B rodam em execuções separadas, e a rodada soma as duas.
- **As penalidades da `COMPETICAO.md` ainda não são aplicadas na P4:** quem quebra um teste que já passava só perde aquele ponto.
- **Configurações, não modelos:** motor, quantização, placas, modo de pensar, agente e LoRA mudam juntos. Temperatura e amostragem por modelo ainda não estão publicadas. Só um tipo de código (Next.js/TypeScript, dois repositórios).
- **Monitor:** até 22/11 a tela ficava numa das RTX; desde então, na GPU integrada. Isso afeta as rodadas do Signal 2 e do Flash (19–20/11), já marcadas com ✱.
- **Ninguém de fora reproduz as notas:** os bugs e os testes são privados. O que é público é o método, os resultados por bug e os scripts.

- **Ruído medido:** três configurações rodaram duas vezes e variaram 8 (460/452), 4 (453/457) e 2 pontos (456/454): cerca de **4 pontos de desvio por rodada**. Com só três pares, diferenças **abaixo de 10 a 17 pontos não se distinguem**. Isso cobre o miolo. Os extremos de antes, 442 e 460, ficam a 18. O campeão agora é 463 e o Maya-XS é 435: 28 pontos, fora desse ruído. O 435 contra o 442 são 7, e 7 não separa. O laço (417) continua separado.
- **Condições:** em 24/11/2026 mudamos o perfil de energia (Balanced → Performance, 16:58) e igualamos o limite de saída em 32.768 tokens (~17h30). As rodadas anteriores levam **✱** no `RANKING.md`. Entre elas estão as do Signal 2, do Flash e do Hy4.
- **Piso:** duas rodadas que não editaram nenhum arquivo (o laço, pelos agentes pi e Hermes) deram 417 de 474 e 144 de 169, iguais nas duas. Elas mostram 469 testes contados porque 5 testes nem chegam a rodar sem a correção, e teste que não roda conta como falha. Na curta, uma medição dedicada (os testes rodados direto no código dos bugs, em `casos/mac-m5pro-24gb.md`) deu 145: um teste do B6 oscila. As barras começam no menor valor, 144. Falta a medição dedicada da P4 inteira.
- **Linhas mudadas = 1** quer dizer diff vazio, ou seja, nenhuma edição.
- **Próximas rodadas, nesta ordem:** a P4 inteira três vezes para Signal 2, Flash, guardião e 27B + hermes, já nas condições atuais; depois, a nova rodada da curta do Maxwell e a medição dedicada do piso da P4 inteira.

## A régua

- **P4**: 12 bugs reais, tirados do histórico de dois repositórios privados (A e B, 6 bugs cada), com **testes escondidos** que o modelo não vê. O agente (o [pi](https://pi.dev)) recebe o relato do bug, lê o código, corrige e pode rodar testes. Nota = testes escondidos que passam. Também contamos os testes da pasta (para pegar quem quebra o vizinho), o tempo e as linhas mudadas.
- **15 minutos por bug** (900 s). Estourou, conta o que ficou.
- **P4 curta** (uma hora): os bugs A1, A3, A4 e B6, escolhidos no início da bancada. Com os dados de hoje, A3 e B5 são os que mais separam (8 e 7 pontos de amplitude); A1, A4 e B6 variam só 2. Máximo 169.
- **Régua de recursos**: VRAM, RAM, CPU e leitura do SSD no máximo **75% pelo pico** (exceções anotadas: até 80–85% em alguns MoE e no 27B). A régua é conferida num ensaio antes da prova; os registros desse ensaio ainda não estão aqui porque têm caminhos da máquina, e vão entrar numa versão limpa. Durante a rodada, um vigia (`scripts/vigia.sh`) derruba o modelo se uma placa passar de 83 °C, se as duas somarem mais de 350 W por 6 s, se aparecer erro Xid do driver, se a bomba do water cooler cair abaixo de 600 rpm ou se a CPU passar de 90 °C. O vigia registra a memória das placas, mas não derruba por ela.
- Um modelo nas placas por vez.
- Limite de saída igual para todos: **32.768 tokens** por resposta (desde 24/11/2026 ~17h30).
- Vídeos e verificação do Ryū rodam com a CPU limitada a 75% (12 de 16 núcleos).
- Perfil de energia do sistema: **Performance** desde 24/11/2026 16:58 (as rodadas anteriores foram em Balanced e levam ✱ no ranking).

## Participação

O drujba é público para ser **lido e conferido**, mas ainda não aceita participação: estamos amadurecendo a régua,
as arenas e o formato dos resultados. Por enquanto não recebemos modelos para testar, pull requests nem issues.
Quando abrirmos, as regras vão estar em `CONTRIBUTING.md`.

## O que está aqui

| | |
|---|---|
| `RANKING.md` | a tabela, gerada a partir dos resultados |
| `resultados/*.json` | nota por bug (código A1–B6), testes da pasta, segundos, estouro e linhas mudadas |
| `scripts/rodar.py` | o executor da P4, em caixa fechada desde 03/12/2026 (precisa dos repositórios e dos testes, que não são públicos) |
| `scripts/vigia.sh` | vigia de temperatura, consumo, Xid, bomba e CPU |
| `scripts/vel.py` | teste de velocidade (código, texto, JSON e um prompt de 44 mil tokens) |
| `scripts/montar.py` | gera `resultados/` e `RANKING.md` |
| `scripts/graficos.py`, `scripts/artes.py`, `scripts/estilo.py` | geram os gráficos e as artes de `graficos/` a partir dos resultados; o padrão visual está em `graficos/PADRAO.md` |
| `balcao/` | arena Balcão: 10 tarefas de negócio (empresas fictícias) e o corretor automático |
| `ryu/` | arena Criação: enunciado e verificador do dragão (a cena é privada) |
| `casos/` | casos de uso: **a rodada de 11/12/2026** (`p4-2026-12-11.md`); o 27B guardião de 3 para 5 bits; o Maxwell, estável e desclassificado; **35B num notebook de 24 GB** (`mac-m5pro-24gb.md`); **Inkling 2 Mini, uma placa ou duas** (`inkling-2-mini.md`) |
| `resultados-mac/` | P4 curta no MacBook Pro M5 Pro 24 GB (fora do RANKING, que é da estação) |

## O que NÃO está aqui, de propósito

Os relatos dos bugs, os testes escondidos, os diffs e os logs. Eles vêm de código de clientes e contêm segredos de teste. A ligação entre os códigos A1–B6 e os commits reais fica fora do repositório.

## Leituras até agora (novembro e dezembro de 2026)

- **Signal 2** (ajuste do Qwen3.8-Flash-Next): 459 em 40 min, numa rodada só, nas condições antigas (✱), empatado com o pelotão. É o primeiro da fila para repetir.
- **O guardião** (Qwen3.8-27B UD-Q5_K_S, sem LoRA, pensando medium) teve duas rodadas (460/452), média 456, empatado com as versões com LoRA dentro do ruído. Caso completo em `casos/27b-guardiao.md`.
- **Duas rodadas iguais variaram até 8 pontos:** decisão só com a P4 inteira repetida, e o ranking não numera posições.
- **Hy4-Flash** resolveu 8 bugs por inteiro numa rodada (os outros, 3 a 7), mas levou 120 min, 3× o Signal 2.
- A **LoRA pi-adapted** no Qwen3.8-27B Q4, sem pensar, ficou 5 pontos abaixo do mesmo peso pensando (447 × 452, uma rodada cada). Dentro do ruído: não confirma nem desmente a promessa de acurácia igual sem pensar.
- **Quantização de 4 bits** do Flash, com parte dos experts vindo do SSD, fez 158 na curta (a de 3 bits fez 166), uma rodada cada. A diferença vem quase toda de um estouro no A3, e motor, placas e SSD também mudaram: não isola a quantização.
