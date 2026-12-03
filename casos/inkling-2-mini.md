# Caso de uso: Inkling 2 Mini, uma placa ou duas (novembro de 2026)

![Inkling 2 Mini: velocidade, P4 curta por bug e Ryū](../graficos/inkling.svg)

**Pergunta:** o Inkling 2 Mini, que o fabricante anuncia a 260,7 tok/s numa única RTX 5060 Ti 16 GB, entrega isso na
nossa régua? E quanto ele vale em código e em criação?

## Velocidade (Strata 0.2.23, SQ-20 v2, geração curta de código, teto de 256 tokens)

| Arranjo | tok/s | Memória das placas | Ficou? |
|---|---|---|---|
| Duas placas, camadas 12/12, sem drafter | **58,2** | 61% e 68% | **sim** |
| Uma placa, DFlash 2, experts na GPU | 55,2 | 93% (fora da régua de 75%) | não |
| Uma placa, DFlash 2, experts na RAM | 49,0 | 896 experts na CPU, ~24 ms por token | não |

O número do anúncio é de um pedido curto, sem o contexto de 64K que o nosso agente exige. Com 64K, o arquivo de
19,4 GB não cabe numa placa de 16 GB dentro da régua: parte dos experts vai para a CPU e a velocidade cai. Com o modelo
dividido entre as duas placas, o drafter não funciona, então ficou desligado. Mesmo assim, foi o mais rápido e o único
dentro da régua.

O motor do Inkling liga sozinho um modo rápido nas 5060 Ti, que pode mudar as palavras (dá para desligar).

## Código: P4 curta (24/11, Strata 0.2.21, SQ-20, duas placas)

**158 de 169** em cerca de 10 minutos: A1 22/24 · A3 78/86 · A4 11/12 · B6 47/47 (`resultados/ink-60.json`).
O mesmo modelo no notebook de 24 GB, com outro motor e pesos, fez 159 em 40 minutos (`casos/mac-m5pro-24gb.md`).

## Criação: Ryū (25/11)

**100 de 100** em 881 s, dragão de 1.256 voxels, sem erro de driver (`ryu/LEIA.md`).

## Limites

Uma rodada por prova. Falta a P4 curta do SQ-20 v2 (o arquivo novo, usado desde 30/11) e a P4 inteira.
