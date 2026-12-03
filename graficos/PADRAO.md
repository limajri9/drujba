# Padrão visual do drujba

Proposta de padrão para todo gráfico e arte do repositório. As artes de 30/11 e 02/12 serviram de rascunho; daqui para
a frente, tudo segue estas regras. O padrão vive em código: cores, fontes, pisos, nomes curtos e leitura dos dados ficam
em `scripts/estilo.py`. Mudar o padrão é mudar esse arquivo e rodar os geradores de novo.

```
python3 scripts/montar.py     # resultados/ e RANKING.md (precisa da bancada privada)
python3 scripts/graficos.py   # gráficos de dados, claro e escuro
python3 scripts/artes.py      # artes explicativas (corrida, teia, caso Inkling)
```

## Duas famílias

| Família | Para quê | Visual | Arquivos |
|---|---|---|---|
| **Cartaz** | explicar a competição a quem chega: a régua, os grupos, as lições | papel creme, tinta preta, vermelho do ж, letra condensada, quadros numerados com sombra dura | `corrida.svg` |
| **Ilustração** | abrir a página e dar o tom: a competição como uma corrida | desenho em mangá feito pela equipe, com caixas de texto no estilo do cartaz | `subida.png` |
| **Dados** | mostrar números para comparar | fundo do tema (claro ou escuro), paleta categórica validada, letra do sistema | `p4-curta-*.svg`, `entrega-tempo-*.svg`, `teia.svg`, `inkling.svg` |

Os gráficos de dados que vão para o README saem em versão clara e escura, trocadas pelo `<picture>` conforme o tema de
quem lê. As artes com fundo próprio (cartaz, teia, caso) saem numa versão só.

## Cores

- **Cartaz:** tinta `#111111`, creme `#fbf7ef`, papel `#efe9dc`, vermelho `#d7262e`, cinza `#5a5a5a`. O vermelho marca
  o que pede atenção: os 4 bugs da curta, rodada única, o notebook, o desclassificado.
- **Dados:** a paleta categórica de `estilo.SERIE`, **sempre na mesma ordem**, validada com o script da skill dataviz
  (daltonismo, contraste, separação). Estação = 1ª cor (azul) e notebook = 2ª cor (laranja) em todos os gráficos.
  Uma cor nova só entra depois de passar no validador.
- Cor identifica um grupo, nunca a posição no ranking. Todo gráfico com mais de uma cor tem legenda ou rótulo direto.

## Números honestos

- **A barra começa no piso, e o piso é dito no gráfico** (num gráfico de pontos o eixo pode ser recortado, desde que diga o piso): 144 na P4 curta e 417 na P4 inteira. É o que deram as duas
  rodadas que não editaram nenhum arquivo. A disputa real fica do piso para cima.
- **Ruído antes de ordem:** rodadas iguais variaram até 8 pontos. Diferença dentro do ruído não vira posição, vencedor nem
  "melhor"; o gráfico agrupa e diz isso.
- **Condições antigas são marcadas com ✱** (antes de 24/11/2026 17h30).
- **Nenhuma frase sem número no repositório:** custo, comparação com benchmark de fabricante e qualquer "melhor" só
  entram com o dado publicado ao lado.
- **Rodada única é marcada** (vermelho no cartaz, nota no rodapé). Média de duas rodadas mostra as duas.
- **Toda frase de leitura é conferida contra o `RANKING.md`** antes do commit. Exemplo de erro já corrigido: "nota máxima"
  para um 459, quando houve uma rodada de 460.
- Tempo nunca vira nota: aparece como limite (15 min por bug) e como desempate.
- Rodadas que travaram e desclassificados ficam fora dos gráficos de comparação e ganham quadro próprio.

## O que nunca entra num gráfico (o repositório é para ser público)

- Hash de commit, assunto ou descrição de bug, nome de arquivo dos repositórios privados. **Bug é só A1–A6 e B1–B6.**
- Caminho da máquina (`/home/...`, `~/...`), porta, nome de host, IP.
- Nome de pessoa e nome interno de assistente ou perfil.
- Nome de cliente, de associação ou de sindicato.
- Número que não esteja num arquivo deste repositório. A fonte vai no rodapé, apontando para arquivos do repo.

Ilustração em PNG passa pelo mesmo crivo, lida pixel a pixel: o texto dentro da imagem não pode ter caminho, hash nem nome interno, e o arquivo não leva metadados (a versão do repo é re-renderizada pelo navegador, que grava só a imagem). Na `subida.png`, o rodapé original citava o caminho da máquina e foi refeito.

Antes de cada commit, o hook de PII roda. Também vale passar o olho em busca de caminhos e nomes internos.

## Forma

- Título que diz o que se vê; subtítulo com a régua (máximo, limite de tempo, máquina).
- Um eixo só. Rótulos sem colisão. Depois de gerar, renderizar e olhar (`chrome-headless-shell --screenshot`).
- Texto de leitura em português simples, frases curtas, sem jargão de motor quando não precisa.
- Cada elemento leva `<title>` (aparece ao passar o mouse quando o SVG é aberto direto) e o README leva um `alt` que
  descreve os números.
