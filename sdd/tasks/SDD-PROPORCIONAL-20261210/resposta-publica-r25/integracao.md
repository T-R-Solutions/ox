# Integração e pertinência — resposta executora r25

Fonte de autorização: [manifesto público](../escopo-autorizado/MANIFESTO.md) e seu JSON,
conferidos em `validacao-manifesto.json`. A lista r24 é um levantamento anterior de
709 entradas; não define os grupos autorizados. A correspondência por caminho está
em `reconciliacao-r24.json`. Os artefatos r24 permanecem intactos.

## Contagens que não devem ser confundidas

| Conjunto | Unidade | Quantidade |
|---|---|---:|
| A, fora do diretório de evidência | arquivo inteiro | 29 |
| A, diretório fixado no manifesto | arquivo inteiro | 174 |
| B | arquivo compartilhado | 17 |
| B | trecho autorizado, com hash próprio | 173 |
| A + diretório + B | caminho distinto | 220 |
| C | item de integração das proprietárias | 7 |
| C | caminho distinto: quatro registros, um renomeado e 19 fontes | 24 |
| A + diretório + B + C | caminho distinto | 244 |
| Publicação da autorização | MANIFESTO.md, manifesto.json, SHA256SUMS | 3 |

Os três arquivos da publicação não estão nos 174 fixados: o manifesto exclui seu
próprio diretório. A nova revisão e suas evidências são acréscimos documentais desta
retomada; não foram retroativamente contadas nos 174. O hash do registro r24 é
preservado em `registro-r24-original.md.txt`; o novo hash do registro será publicado
separadamente. Não se altera o manifesto autorizado para esconder essa atualização.

A cópia de testes contém também dependências. Seu inventário nominal e os hashes
estão em `copia-manifesto.json`; não é inventário de entregas nem pacote do auditor.
Sua montagem evoluiu de 1.787 para 1.844 e 1.845 arquivos. A fotografia final de
validação do registro r25 contém 1.884: os 244 caminhos A/B/C, três arquivos da
publicação do escopo, 1.598 dependências públicas e 39 artefatos r25 então produzidos.
Os brutos e recibos da conferência final são produzidos depois dessa fotografia.
O pacote externo r1 original não foi aberto. Portanto, seus totais não são conferidos
por esta comparação e o manifesto autorizado não é confundido com aquele pacote.

## Ordem de integração

1. VALIDACAO-CODEX e VARREDURA até r24, com as retomadas em FECHAMENTO-F0,
   INTEGRACAO-D14, PREFLIGHT e FLUXO-SDD. Fornecem as bases anteriores fixadas.
2. TINY-SKIA-AVISOS, MENU-SUPERIOR, NAVEGACAO-LATERAL, ANIMACAO-LATERAL,
   REDESIGN-DESKTOP r1 e REDESIGN-CANVAS, pelas proprietárias.
3. RUIDO-BUSCA, TELEMETRIA-AGENTES e VALIDADOR-PACOTE até r2. É a ordem recomendada
   do manifesto, não uma nova dependência técnica entre as três tasks.
4. SDD-PROPORCIONAL: A, B e diretório, nos limites dos hashes e trechos autorizados.
5. As proprietárias integram C e a linha de atrito de REDESIGN-DESKTOP em project.

Os passos 4 e 5 pertencem à mesma janela de integração, antes da baseline candidata
a commits. A simulação publicada pelo mantenedor informa 198/30 falhas antes de A+B,
28/28 depois de A+B e zero/zero depois de C, respectivamente em check-ox/validate.
Essas contagens intermediárias são evidência publicada, não reexecuções desta sessão.
Aqui se valida o estado integrado final em cópia, sem aplicar passos no checkout.
A ordem interna dos passos 1–3 não foi demonstrada como sequência de estados verdes.

## Sete itens de C

| Item | Proprietária | Tratamento e dependência |
|---|---|---|
| GC01 | VARREDURA-20261204 | Preservar r25, linhas 3561–3586; cita registro e ADR da SDD. Integrar após o passo 4, com atualização do cabeçalho pela proprietária. |
| GC02 | REDESIGN-DESKTOP-20261212 | Preservar r2, linhas 306–349; depende da decisão S5. Integrar após o passo 4, junto à linha de atrito em project e ao cabeçalho. |
| GC03 | MIGRACAO-AUDITOR-20260822 | Preservar r2, linhas 295–326; depende de S5. Integrar após o passo 4 e atualizar cabeçalho pela proprietária. Não é designação de auditor desta reauditoria. |
| GC04 | VALIDADOR-PACOTE-20261214 | Preservar r3, linhas 350–364; depende de S2. Integrar após o passo 4. |
| GC05 | VALIDADOR-PACOTE-20261214 | Preservar r4, linhas 365–391; depende de GC04 e documenta T-33 da SDD como T-13 da dona. |
| GC06 | VALIDADOR-PACOTE-20261214 | Preservar mutate.py.txt, mesmos bytes de mutate.py; integrar após GC04. Não executar como parte desta retomada. |
| GC07 | VALIDADOR-PACOTE-20261214 | Preservar os 19 arquivos listados e seus hashes; integrar com GC05. O candidato não é promovido a gate pela SDD. |

Todos os hashes dos arquivos e dos cinco trechos de registros de C foram conferidos;
o detalhe está em `validacao-manifesto.json`. Nenhuma dessas fontes foi editada.
TELEMETRIA não adquire dependência técnica direta do aceite do VALIDADOR; RUIDO-BUSCA
também não adquire dependência direta de suas etapas 02/03 por esta ordem operacional.

## Exclusões e limites da baseline

As exclusões nominais e as atribuições do mantenedor permanecem em
`reconciliacao-r24.json` e no manifesto original. Não foram removidas do repositório.
Os 41 arquivos sem proprietária determinada continuam excluídos da integração desta
task e precisam de atribuição antes da integração pelas donas. Desses, somente a spec
f0-gate está na cópia como dependência documental corrente; isso não autoriza integrar
seu delta nem confirma a autoria. Não se valida o produto, a UI ou todo o vendor por
uma passagem dos verificadores de governança.

Uma baseline verificável de governança é necessária, mas não substitui o aceite das
outras tasks, a atribuição das alterações sem dona, a reauditoria r2 ou autorização
própria para futuros commits. Nenhum commit foi criado e a etapa 09 não foi iniciada.
