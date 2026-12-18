# Ryū — arena Criação

> **Prova oficial de criação do drujba (decisão do Lima, 17/12/2026):** o Ryū, o dragão vermelho em volta do pagode, é a prova de criação que todo modelo novo faz e a que vira vídeo para divulgação. O Pagoda Defense (o jogo) fica como prova interna.

Prova: numa cena voxel pronta (WebGL2 puro, pagode de 5 andares, 21.679 voxels), o agente acrescenta um dragão ryū voando em volta do pagode, em até 45 minutos. Enunciado em `enunciado.md`. A cena original não é publicada (origem não documentada).

`verificar.mjs` dá a nota por programa, comparando o candidato com o original no mesmo instante simulado (1/60 s por quadro, acaso com semente fixa, UI escondida):
| Item | Pontos |
|---|---|
| abre sem erro no console | 20 |
| mundo estático (`buildWorld`) idêntico | 20 |
| dragão visível (≥ 1.500 pixels de diferença nos dois instantes) | 20 |
| em movimento (as duas máscaras mudam ≥ 20%) | 15 |
| inteiro no quadro (1280×800) | 10 |
| nenhuma cor fora da paleta no arquivo | 10 |
| teto de 32.000 voxels no contador | 5 |

Calibração (24/11/2026): original contra ele mesmo = 0 pixels de diferença, nota 55 (sem dragão); o dragão feito pelo Qwen3.8-Flash-Next IQ3_S em 12/10/2026 (1.233 voxels) = 100. A beleza é nota à parte, do júri humano.

## Resultados (24/11/2026)
| Modelo | Nota | Tempo | Dragão |
|---|---|---|---|
| Qwen3.8-27B UD-Q5_K_S + LoRA think-pi (pensando) | **100** | 526 s | 782 voxels, verde, ao lado do pagode |
| Inkling 2 Mini SQ-20 (25/11, Strata 0.2.21, duas placas) | **100** | 881 s | 1.256 voxels; 0 erro de driver |
| Maxwell-V1-Flash (tentativa 1, limite 16k) | 55 | 490 s | nenhum (resposta cortada no limite, arquivo intacto) |
| Maxwell-V1-Flash (tentativa 2, limite 32k) | 55 | 1.572 s | nenhum (idem) |
| Referência: Qwen3.8-Flash-Next IQ3_S (12/10) | 100 | — | 1.233 voxels, vermelho, serpenteante |

## Resultado (15/12/2026)

| Modelo | Nota | Tempo | Dragão |
|---|---|---|---|
| DeepSeek-V4.1-Flash-1214 UD-IQ1_M (llama.cpp b12973, duas placas, pensar high) | 55 | 2.700 s | nenhum (arquivo intacto, 21.679 voxels dos dois lados) |

O relógio de 45 minutos estourou. A nota 55 é a da cena sem dragão, a mesma da calibração do original contra ele mesmo. O Maya-XS desta data não fez a prova. Contexto da P4: `casos/p4-2026-12-15.md`.

## Resultado (17/12/2026) — rodada especial, FORA da régua

| Modelo | Nota | Tempo | Dragão |
|---|---|---|---|
| DeepSeek-V4.1-Flash-1214 Maya-XS (DSH, orçamento de raciocínio 8192, prompt especial, 60 min) | **100** | 2.831 s | 2.007 voxels, vermelho com barriga creme, crista e chifres dourados, bigodes que ondulam; órbita de 0,68 rad/s |

Fora da régua porque o prompt teve um guia de engenharia (estrutura da cena, armadilhas, método "escreva cedo, teste a cada passo"), a ferramenta `testar-ryu` (o verificador) dentro da caixa e 60 minutos em vez de 45. As três tentativas anteriores do DeepSeek (15–16/12) deram 55: o orçamento de raciocínio de 32k, igual ao limite de saída, consumia a resposta inteira. Rodou 8 testes até fechar.

## Resultado (18/12/2026) — na régua

| Modelo | Nota | Tempo | Dragão |
|---|---|---|---|
| Mistral 5 Nano (NemoChonk-Nano-95B-A7B-Preview) Maya-M IQ3_S (Project Maya 1.2.28, duas placas até 85%, pi, pensar medium) | **100** | 1.084 s | 797 voxels, verde com espinhos dourados, voando ao lado do pagode |

Enunciado padrão, 45 minutos, sem guia nem verificador na caixa. Mundo estático intacto (21.679 voxels iguais).
Contexto da P4 do mesmo dia: `casos/mistral-5-nano.md`.
