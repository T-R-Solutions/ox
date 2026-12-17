# SDD-PROPORCIONAL-20261210 r5 — solicitação única ao mantenedor (2026-12-15)

Reúne só o que depende de decisão ou ação reservada ao mantenedor. Nada aqui foi aplicado.
Base: [classificação dos achados](classificacao.md).

Há um ciclo a decidir: a migração para Rust (10.1) só começa depois das etapas 09 e 10, que
dependem do aceite desta task, e o aceite depende destes gates. S3 e S4 não podem, portanto,
esperar a 10.1 sem uma exceção. A recomendação é ajustar o mínimo no Python existente agora, sem
ferramenta nova, e levar a regra para Rust na 10.1. A alternativa é antecipar em Rust só esse lote.

## S1 — Bandit: 498 achados

O mecanismo que resolve isso já existe: baseline por ocorrência e hash fixado da fonte, em que
qualquer byte alterado volta a falhar. São 185 arquivos, 103 ainda sem hash fixado.

Pedido: autorizar a revisão independente por classe (B108, B603, B404 e as demais) e, só para o
que ela aprovar, a inclusão na baseline com o hash de cada fonte. O que for recusado continua
falhando. `sdd/tasks/` segue integralmente varrido e nenhuma regra é desligada.
Recomendação: autorizar. Sem isso, o gate não chega a zero sem alterar evidência.

## S2 — Ruff: 5 achados em dois arquivos de evidência

- `mutate.py` (também 1 do Bandit): o substituto em Rust já existe. Pedido: autorizar guardar o
  original como `mutate.py.txt`, com os mesmos bytes (sha256 `1e980efb…`), como a VARREDURA já fez
  com outros originais. Recomendação: autorizar.
- `restricoes.py`: é oráculo fixado por hash da REDESIGN-CANVAS e não pode mudar. Pedido:
  autorizar exceção por arquivo e por regra (I001, RUF100, B023) em `ruff.toml`, com o hash da
  fonte fixado. Recomendação: autorizar depois da mesma revisão independente de S1.

## S3 — Links de evidência: 160 referências

Os pareceres preservados apontam para o pacote temporário do verificador, que não existe mais.
Pedido: autorizar em `link-origins.json` uma entrada por arquivo, presa ao sha256, que declare as
referências não navegáveis, com a leitura correspondente em `check-ox.py`. Link novo, arquivo
alterado ou destino fora da lista continuam falhando. Cobre os 159 links dos pareceres e o link
citado em `r4-solicitacao-ao-mantenedor.md`. Recomendação: autorizar.

## S4 — Validador: AC ligado a mais de um REQ

`validate.py` ignora em silêncio linhas `AC-17 → REQ-09, REQ-11, REQ-12`. Em `ide-shell`, AC-17,
AC-18, AC-21 e AC-27 ficam sem nenhuma conferência, e REQ-11 e REQ-12 aparecem sem AC. Pedido:
autorizar a leitura da lista, a recusa de linha de AC em formato não reconhecido, os testes e o
novo hash fixado depois de revisão. O arquivo é input protegido desta task.
Recomendação: autorizar.

## S5 — Registros com inputs alterados: 28 linhas e 2 testes

Pedido: autorizar uma revisão de retomada em REDESIGN-DESKTOP-20261212 (AC-01, AC-02, AC-04,
AC-05 e AC-06) e em MIGRACAO-AUDITOR-20260822 (AC-02 e AC-03), com esses critérios em UNVERIFIED
e a observação anterior preservada. Nenhum hash é renovado. Consequência: os critérios deixam de
constar como aprovados até nova observação. Recomendação: autorizar.

## S6 — Teste do manifesto do Gitleaks

Pedido: autorizar que o teste confira os dois hashes já revistos do manifesto histórico, em vez
de compará-los com o código vivo, que muda a cada tarefa de produto. O arquivo tem hash fixado e
exige revisão. Recomendação: autorizar.

## S7 — Tar selado com links simbólicos: 5 linhas

São casos de teste dentro de `VARREDURA-20261204/r17/validation/sealed-material.tar.gz`. Pedido:
autorizar exceção presa ao sha256 do tar e aos cinco membros. Recomendação: autorizar, junto de S3.

## S8 — Documento original recuperado

`../ox_refactor/Ox_SDD_Proposta_Final.md` tem o sha256 registrado nos manifestos
(`fa9b96f1…`). A r1 aponta para a raiz do checkout, de onde ele saiu. Pedido: autorizar a cópia
idêntica de volta à raiz. Isso corrige o link sem reescrever a r1; a inclusão no Git continua
sendo decisão separada. Recomendação: autorizar.

## S9 — Versão sanitizada das linhas sem reprodução

Dez linhas da fase `ox` não foram explicadas. Pedido: executar e conferir a saída antes de
compartilhá-la:

```bash
grep '^FAIL: ' '.local/logs/2026-12-14/ox-run-45Xv7TUa--ox--stdout.log.log' | grep -vi 'auditor' \
  | grep -vE 'REDESIGN-(CANVAS|DESKTOP)-20261212|FAIL: SDD: |sealed-material|SDD-PROPORCIONAL'
```

As da skill do auditor pertencem à etapa 05, e o tratamento da POL-11, à etapa 18.

## Reexecução pedida agora

Só o ShellCheck depende das correções já feitas. O comando seleciona apenas essa fase:

```bash
TOOLBOX_BIN="$SHARED_TOOLBOX_BIN" TOOLBOX_SELINUX_LABEL=shared \
  ./scripts/automate.sh --scope complete --check shellcheck
```

Ruff, Bandit, `ox` e `governance-tests` só devem ser repetidos depois das decisões acima: hoje
dariam os mesmos achados.
