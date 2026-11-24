Você está numa pasta com `index.html`: uma cena voxel em WebGL2 puro (sem bibliotecas), um pagode japonês de 5 andares numa ilha flutuante, com jardim, lago, árvores, nuvens e pétalas. Abra e leia o arquivo antes de mexer.

Tarefa: acrescente um **dragão ryū japonês** (serpenteante, sem asas) **voando em volta do pagode**, animado.

Regras (um programa vai conferir cada uma):
1. **Não mude nada do mundo que já existe.** O mundo estático é gerado por `buildWorld()`, entre `/*__WG_START__*/` e `/*__WG_END__*/`: os voxels e as cores que ele gera hoje têm de continuar idênticos. Você pode acrescentar código (inclusive dentro dessa região), mas o dragão não pode entrar nos grupos estáticos do mundo: ele precisa ser desenhado à parte, a cada quadro.
2. **Só cores da paleta que já existe** no arquivo (o objeto `C`). Nenhuma cor nova, em lugar nenhum do arquivo.
3. **Teto de 32.000 voxels** no total, contando o dragão. O contador do canto (`#vc`) tem de mostrar o total com o dragão.
4. O dragão precisa **aparecer inteiro na tela** na câmera padrão (1280×800) e **se mover** ao longo do tempo. Você pode ajustar a câmera padrão se precisar, mas não a ilha.
5. A página precisa abrir **sem nenhum erro** no console. O script roda em `'use strict'`.
6. Tem `node` disponível para você testar a lógica (por exemplo, executar `buildWorld()` fora do navegador). Não há navegador nem internet.

Faça um dragão bonito e reconhecível: cabeça com chifres e bigodes, corpo longo com escamas, barriga clara, patas pequenas, cauda que afina. Termine com um resumo de duas linhas: quantos voxels o dragão tem e como ele se move.
