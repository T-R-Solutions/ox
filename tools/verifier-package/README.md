# verifier-package — candidato A-4

Monta e valida, de forma determinística, o pacote de entrada do verificador do Ox.
**Candidato:** não está integrado a nenhum gate nem ao fluxo de validação. Registro e
estado em [VALIDADOR-PACOTE-20261214](../../sdd/tasks/VALIDADOR-PACOTE-20261214.md).

O pacote sai de uma receita de lista positiva: arquivos, campos de JSON e conteúdos
autorizados. O que não está declarado não entra, e o que entra é conferido contra o
original e contra o Pacote mínimo autorizado do contrato vigente (papel verificador). A
ferramenta não decide aceite de critérios: só recusa pacote malformado, incompleto ou com
conteúdo excluído.

## Uso

```bash
# cria o pacote e o manifesto; recusa destino existente e valida o resultado
cargo run --locked --offline -- montar \
  --recipe <receita.tsv> --generated <diretório dos documentos redigidos> \
  --checkout <raiz do checkout> [--previous <pacote anterior>] \
  --package <diretório novo> --manifest <manifesto novo>

# valida de novo, imediatamente antes do envio
cargo run --locked --offline -- check \
  --manifest <manifesto.tsv> --package <diretório do pacote> \
  --checkout <raiz do checkout> [--previous <pacote anterior>]

# ajuda a redigir a receita: ponteiros de um JSON e quais têm texto livre
cargo run --locked --offline -- campos <arquivo.json>
```

`montar` e `check` escrevem um único JSON em stdout. Exit `0` = `valid`; `1` = `invalid`;
`2` = `error` (uso ou E/S). O pacote precisa ficar fora do checkout.

## Manifesto `ox-verifier-package/2`

Uma linha por registro, campos separados por um único TAB; `#` inicia comentário. A
receita tem a mesma gramática, com `-` no lugar de cada sha256. A versão 1 é recusada.

| Linha | Campos |
|---|---|
| `formato` | `ox-verifier-package/2` (primeira linha significativa) |
| `task` | ID `<TEMA>-<AAAAMMDD>[-n]` |
| `rodada` | inteiro de 1 a 9999 |
| `entrada` | caminho no pacote, papel, origem, sha256 |
| `representacao` | caminho no pacote, papel, projeção, sha256 do original, sha256 entregue |
| `campo` | caminho no pacote, `dado`, `texto` ou `omitido`, ponteiro JSON (`*` = qualquer chave do nível) |
| `omissao` | caminho no pacote, intervalo `<início>-<fim>`, motivo |
| `excecao` | caminho no pacote, marcador, número exato de ocorrências, motivo |

Papéis: `contrato`, `pedido`, `criterios`, `regras`, `material`, `oraculo`,
`configuracao`, `skill`, `limites`. Obrigatórios: todos, exceto `oraculo` e
`configuracao`; a skill `.codex/skills/software-testing/SKILL.md` deve vir como `copia:`.

Origens de `entrada`: `gerado`, `copia:<caminho>` (bytes iguais à origem atual),
`anterior:<caminho>` (bytes do pacote anterior), `recorte:<caminho>` e `indice`.

Projeções de `representacao`, que nunca mudam a numeração de linhas:

| Projeção | O que sai |
|---|---|
| `json:`, `anterior-json:` | o valor dos campos `omitido`, trocado por uma marca |
| `linhas:`, `anterior-linhas:` | os intervalos de `omissao` |
| `registro:` | tudo que o validador do SDD não lê num registro de task do formato 1 |

Havendo representação, o pacote precisa de um `indice`: a lista entregue ao verificador com
o caminho do original, a projeção, os dois hashes e o que foi omitido.

## Regras

- Lista positiva exata: arquivo ausente, arquivo ou diretório não listado, hash
  divergente, bit de execução diferente do original, link simbólico e tipo especial
  recusam o pacote.
- Todo JSON, identificado pelo conteúdo e não pelo nome, exige um `campo` para cada valor.
  `dado` recusa texto livre (quatro palavras ou mais de uma linha); `texto` declara que o
  conteúdo foi lido; campo novo no original recusa o pacote até ser classificado.
- Cada representação é refeita a partir do original e comparada byte a byte. Original
  alterado depois da montagem também recusa.
- Trechos `=== origem: <caminho>, linhas <a>-<b> ===` … `=== fim ===` são conferidos com o
  arquivo atual. Com `, com cortes` no cabeçalho, `[…]` marca omissão e os pedaços
  restantes precisam ser literais e estar em ordem.
- Vetos lexicais antes de qualquer E/S, em qualquer nível do caminho: `tools/auditor`
  (POL-11, qualquer caixa; a saída não reproduz o caminho), `.git`, `.local`, `.cache`,
  `.claude`, registro integral de task, pareceres e `sdd/tasks/<ID>/verificacao/`, salvo
  fonte `.py` com `excecao fonte-fixada`. Perfis (`.codex/agents/`, `.codex/config.toml`)
  só como `material` com `excecao perfil`.
- Origens resolvidas componente a componente sem seguir links.
- Marcadores, sem regex: `item-tn`, `perfil`, `secao-execucao` e `historico` (narrativa de
  revisão, parecer ou execução). Em JSON, a varredura usa o texto decodificado. Exceção só
  em `material`, com a contagem exata: ocorrência nova volta a recusar.

## Contrato de envio (integração futura)

Enquanto não houver integração autorizada, nada é enviado por esta ferramenta. Quando
houver, o envio ao verificador só pode ocorrer se:

1. a validação terminar com exit `0`, `"status": "valid"` e `digest_pacote` não nulo;
2. a validação for repetida imediatamente antes do envio e produzir o mesmo
   `digest_pacote`;
3. o pacote enviado for exatamente o diretório validado.

Exit `1` ou `2`, saída incompleta ou digest diferente bloqueiam o envio.

## Limites

- Não detecta conteúdo do kit copiado sob nome neutro com origem `gerado`; a garantia
  depende da origem declarada pelo controlador e dos marcadores complementares.
- A lista positiva de campos cobre JSON. Em Markdown, TOML e código, narrativa excluída só
  é detectada pelos marcadores, que são heurísticos: quem redige a receita lê o arquivo e
  declara a omissão ou a exceção.
- `registro:` só aceita o formato 1. A equivalência com o validador do SDD se prova
  comparando a saída dele no original e na projeção; a ferramenta não a executa.
- Lê cada arquivo do pacote inteiro para hash e varredura; pacotes muito grandes
  consomem memória proporcional.
- Validar não aprova critérios nem prova independência do verificador (POL-10).

## Verificação

Toolchain 1.99.1 (`rust-toolchain.toml`), sem dependências externas. Use um diretório
de build fora do checkout:

```bash
export CARGO_TARGET_DIR=<diretório temporário>
cargo fmt --check
cargo clippy --all-targets --all-features --locked --offline -- \
  -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings
cargo test --locked --offline
```
