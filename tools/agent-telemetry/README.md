# agent-telemetry — candidato O-5

Telemetria local de execuções de agentes (Codex CLI e Claude Code) por task, papel e
rodada. Lê um JSONL já capturado e produz um resumo JSON determinístico. **Candidato não
adotado**: não integra gates, não executa agentes, não transmite dados.
Registro: [TELEMETRIA-AGENTES-20261214](../../sdd/tasks/TELEMETRIA-AGENTES-20261214.md).

## Comandos

```bash
agent-telemetry summarize --format <formato> --input <arquivo.jsonl> \
  [--task <ID>] [--role <papel>] [--round <n>] [--agent-version <v>] [--model <m>] \
  [--started-at <RFC3339>] [--ended-at <RFC3339>] [--interventions <n>] \
  [--inputs <lista> --root <diretório>] [--max-line-bytes <n>] [--max-records <n>]
agent-telemetry aggregate <resumo.json>...
```

Exit: `0` estado `ok`; `1` estado `degradado` (JSON inválido, linha excessiva ou truncada,
registro incompleto, conflito, manifesto com problema); `2` erro de uso ou E/S
(`"estado": "erro"`). A saída vai sempre para stdout, sem caminhos absolutos nem horário
de execução: mesmos bytes de entrada e mesmos argumentos produzem os mesmos bytes.

| Formato | Fonte | Observa |
|---|---|---|
| `codex-exec` | stdout de `codex exec --json` | turnos, itens de ferramenta, uso cumulativo, resultado |
| `codex-rollout` | rollout de sessão do Codex CLI | + modelo, versão, tempo, raciocínio, pico de prompt, janela, compactações |
| `claude-stream` | stdout de `claude -p --output-format stream-json --verbose` | uso por requisição, ferramentas, compactações, `result` (duração, subtipo) |
| `claude-transcript` | transcrição JSONL de sessão do Claude Code | uso por requisição, mensagens humanas, tempo, compactações |

Valores declarados (`--task`, `--role`, `--round`, `--agent-version`, `--model`,
`--started-at`, `--ended-at`, `--interventions`) só preenchem lacunas; o observado
prevalece e a divergência gera o diagnóstico `declarado-divergente`.

## Contrato da saída

Toda métrica é `{"estado":"AVAILABLE","valor":…,"origem":…}` ou
`{"estado":"UNAVAILABLE","causa":…}`; ausência nunca vira zero. Seções: `identidade`,
`fonte` (formato, sha256, bytes, linhas, contrato presumido), `registros` (contadores),
`tempo`, `tokens.nativo` (campos e semântica do fornecedor), `tokens.normalizado`,
`atividade`, `resultado`, `intervencoes_humanas`, `manifesto_inputs`, `diagnosticos`.

Normalização sem dupla contagem: `total = entrada_total + saida_total`.

| Normalizado | Codex (OpenAI) | Claude Code (Anthropic) |
|---|---|---|
| `entrada_total` | `input_tokens` (inclui cache) | `input + cache_creation + cache_read` |
| `entrada_sem_cache` | `input_tokens − cached_input_tokens` | `input_tokens` |
| `cache_leitura` | `cached_input_tokens` | `cache_read_input_tokens` |
| `cache_escrita` | UNAVAILABLE | `cache_creation_input_tokens` |
| `saida_total` | `output_tokens` (inclui raciocínio) | `output_tokens` (inclui thinking) |
| `raciocinio` | `reasoning_output_tokens` (subconjunto), se presente | UNAVAILABLE |

- Codex: o uso é snapshot cumulativo; vale o último e regressão invalida os tokens.
- Claude: uma resposta ocupa várias linhas com o mesmo `message.id` e o uso repetido;
  conta-se uma vez por `message.id`, com a maior saída observada.
- `requisicoes_internas` só existe no Claude (`message.id` distintos); nunca é estimada
  por chamadas de ferramenta. `pico_contexto_tokens` é o maior prompt de uma requisição
  (cadeia principal no Claude), não o consumo acumulado.
- `result/total_cost_usd` é preservado como lexema nativo: estimativa do fornecedor por
  tarifa de API, não cota de assinatura nem fatura. Não há cálculo de custo.

Duplicatas: réplica exata da mesma identidade (`uuid`, item `id` ou linha de rollout) é
ignorada e contada em `duplicados`; mesma identidade com conteúdo diferente é conflito
(mantém o primeiro). Turnos do `codex exec` sem identidade são validados pela sequência
`turn.started` → `turn.completed`/`turn.failed`.

## Manifesto de inputs

`--inputs` lista caminhos relativos a `--root`, um por linha (`#` comenta). Antes de
qualquer E/S são recusados, sem reproduzir o caminho: `tools/auditor` em qualquer
posição e caixa (POL-11), `.git`, `.claude`, `.local`, `.cache`, `.aws`, `.ssh`,
`.gnupg`, áreas privadas de `.codex/` e nomes de segredo. Links simbólicos em qualquer
componente, ausentes e não regulares são problemas. `digest` é o sha256 das linhas
`"<sha256>  <caminho>\n"` válidas e ordenadas.

## Agregação

`aggregate` soma resumos `ox-agent-telemetry/1`. Réplica exata (mesma fonte e identidade)
é excluída; mesma task/papel/rodada/agente com fontes diferentes degrada. Soma com
rodadas sem a métrica é `PARTIAL` (`valor_conhecido`, `rodadas_conhecidas`); o pico usa
o máximo. A ordem dos argumentos não altera a saída.

## Limites

- Os contratos dos quatro formatos vêm do formato público conhecido, não de dados reais:
  validação com arquivos sanitizados fornecidos pelo mantenedor está pendente. A versão
  de cada fonte fica em `identidade.versao_agente` quando registrada.
- `codex exec --json` não traz tempo, modelo, versão, compactação, requisições nem pico;
  use os valores declarados ou o rollout.
- Mensagens humanas são classificadas pela estrutura (sem ler o texto); aprovações de
  permissão não são observadas.
- O veto de `tools/auditor` é lexical; links em diretórios ancestrais da fonte não são
  resolvidos. A separação é por instruções e não constitui sandbox (POL-10).
- Memória: cada linha é limitada por `--max-line-bytes` (padrão 16 MiB); conjuntos de
  identidades crescem com o número de registros, limitado por `--max-records`
  (padrão 5.000.000).

## Verificação

Toolchain 1.99.1, sem dependências externas. Build fora do checkout:

```bash
export CARGO_TARGET_DIR=<diretório temporário>
cargo fmt --check
CLIPPY_CONF_DIR=../../scripts/config/native/clippy cargo clippy --all-targets \
  --all-features --locked --offline -- \
  -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings
cargo test --locked --offline
```

`src/sha256.rs` é cópia byte a byte de `tools/verifier-package/src/sha256.rs`; as
fixtures de `tests/fixtures/` são sintéticas.
