# executor-ac09

Executor local e temporário da decisão D-15: serve só ao AC-09 de SDD-PROPORCIONAL-20261210 e só à rodada 12.
Depois dela o código fica como evidência e não deve ser executado de novo. Não faz parte de nenhum gate.

Roda `check-ox.py` e `run-tests.py --group all` numa cópia isolada do repositório, porque os dois leem arquivos que o
verificador não pode receber. Devolve só códigos de saída, totais, estados de testes que o pacote já contém e hashes.

## Limites declarados

- Roda na máquina e com o usuário de quem montou o pacote. Hashes e valor imprevisível **não são prova absoluta** de
  autenticidade: detectam bytes trocados e respostas preparadas antes do pedido, mas não provam que o programa em
  execução é o deste código, nem que os comandos rodaram. Quem verifica decide se o conjunto basta.
- As mensagens dos comandos não são devolvidas em texto, só como hash.
- O relatório conta o que o `unittest` conta: um teste com subtestes pode somar mais de uma falha.

## Troca

A pasta `troca/` tem `pedidos/`, onde o verificador escreve, e `respostas/`, que ele só lê. Não há outro canal.

1. `respostas/pronto.txt` indica que o executor está ativo, com os limites da sessão.
2. O verificador grava `pedidos/pedido-<n>.txt`, com `n` a partir de 1, em ordem e sem pular número:

   ```text
   ox-executor-ac09/1
   valor <64 hexadecimais minúsculos, novos em cada pedido>
   executar <item>
   fim
   ```

   De 1 a 6 linhas `executar`, até 2048 bytes. Qualquer outra linha, item, link simbólico ou valor repetido recusa o
   pedido inteiro, com o motivo. Pedido recusado consome o número e não executa nada.
3. `respostas/andamento-<n>.txt` confirma o início e `respostas/resposta-<n>.txt` traz o resultado. Cada item leva
   cerca de cinco minutos.

| Item | Mudança na cópia |
|---|---|
| `atual` | nenhuma: bytes atuais |
| `validador-anterior` | `sdd/tools/validate.py` trocado pelo de `insumos/ac09/antes/` |
| `link-quebrado` | acrescenta a `scripts/README.md` uma linha vazia e `[controle](ausente-<valor>.md)` |
| `input-ausente <k>` | remove o item da k-ésima linha de dados de `insumos/ac09/atestado-inputs-ausentes.tsv` |

## Resposta

`valor` abaixo são os 64 caracteres do pedido, sem quebra de linha. `H(x)` é o sha256 do valor seguido de `x`.

| Linha | Significado |
|---|---|
| `sonda <alvo> presente\|ausente`, `sonda rede …` | existência de cada alvo vista de dentro do isolamento, sem abrir nada; `controle-positivo` é `validate.py` e deve estar presente |
| `check-ox exit … falhas … saida <h>` | exit, número de linhas `FAIL:` e `H(stdout inteiro)` |
| `check-ox-falha <h>` | `H(linha FAIL, sem quebra)`, uma por linha, em ordem de hash |
| `run-tests exit … executados … falhas … erros … ignorados …` | exit e totais gravados por `--timings` |
| `teste <estado> <módulo.Classe.método>` | estado de cada teste; nome fora do pacote só entra em `testes-fora-do-pacote` |
| `copia-inalterada sim\|nao` | a cópia tinha os mesmos bytes antes e depois dos comandos |
| `igual <h> <caminho>` | `H(conteúdo)` do arquivo executado, para os de `material/` com os bytes do original |
| `original <h> <caminho>` | `H(sha256 hexadecimal)` do arquivo executado, para os de `REPRESENTACOES.tsv`: confere com `sha256_original` |
| `atestado <k> <h>\|removido` | `H(sha256 hexadecimal)` do item da k-ésima linha do atestado: confere com `sha256_atual` |
| `gitleaks <h>` | `H(conteúdo)` de `insumos/ac09/ferramentas/gitleaks` |
| `demais <n> <h>` | quantidade dos arquivos que o pacote não cita, sem nomes; o hash não é conferível daqui |

Exemplo de conferência: `{ printf %s "$VALOR"; cat material/sdd/tools/validate.py; } | sha256sum`.

## Isolamento

A cópia sai de uma lista positiva. `tools/auditor`, `.git`, `.local` e `.cache` são vetados pelo texto do caminho, antes
de qualquer leitura, e link simbólico é recusado. Cada item roda numa cópia nova, dentro do `bwrap`: sem rede, com PIDs
próprios e só com `/usr`, as ferramentas Rust e a cópia. O executor se recusa a iniciar como subprocesso do Codex.

## Testes

Sem dependências. `cargo test --locked --offline`, com `CARGO_TARGET_DIR` fora do pacote. Os testes de isolamento e de
sessão usam `/usr/bin/bwrap` e podem falhar dentro de outro isolamento que proíba criar namespaces.
`src/sha256.rs` é cópia de `tools/verifier-package/src/sha256.rs`.
