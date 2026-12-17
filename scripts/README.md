# Verificações do Ox com execução nativa central

Bash 4.4+, jq 1.6+ e utilitários GNU executam a automação modular. A CLI
Shared Toolbox usa Python 3.11+ e Docker; o Ox não instala scanners durante gates.
As regras do guia canônico de integração são obrigatórias neste consumidor.

## Perfis e comandos

Contrato de uso: [verificação do workflow](../sdd/workflow.md#verificação). Referência da CLI:

```bash
./scripts/automate.sh plan --profile quick          # mostra a seleção, sem executar
./scripts/automate.sh run --profile quick           # superfícies alteradas, sem Docker
./scripts/automate.sh run --profile standard        # alteradas + segurança/dependências
./scripts/automate.sh run --profile quick --surface scripts   # amplia explicitamente
./scripts/automate.sh run --profile standard --reuse-from RESULTS.json
```

| Perfil | Superfícies | Exclusões | Saída |
|---|---|---|---|
| `quick` | alteradas (`git status` com pathspecs literais por diretório e arquivo de topo, e só pelas entradas de `tools/` declaradas em `selection.surface_paths`) e `docs`, obrigatória | executor `toolbox` (Docker), `ox`, `history`, `rust-check`, `rust-build`, `machete`, `deny`, `audit`, `geiger`, `coverage` | uma linha por check |
| `standard` | alteradas, `docs` e `security` | `ox`, `history`, `rust-check`, `rust-build`, `geiger`, `coverage` e os `complete_only`, salvo `bandit` acrescentado por mudança Python | uma linha por check |
| `complete` | todas; idêntico a `run --scope complete` | nenhuma | progresso detalhado |

- Python alterado (inclusive apagado ou não rastreado) sob `selection.python_paths` (`sdd`,
  `tools/governance`) acrescenta `selection.profiles.<perfil>.python_checks`, embora esses
  caminhos sejam da superfície `docs`: `ruff` no `quick` e `ruff` e `bandit` no `standard`,
  que já inclui `security`. Vale só para mudanças detectadas e sem `--check`. As exclusões de
  executor continuam: no `quick`, `ruff` sai em `profile_omitted` como executor `toolbox`
  fora do perfil, nunca como aprovado. O `complete` segue integral.

- Os motivos das exclusões ficam em `selection.profiles.<perfil>.exclude` e em
  `profile_omitted`/`omitted` do `results.json`. `ox` (`check-ox.py`) e `history`
  alcançam o repositório inteiro ou o histórico Git e por isso ficam com o mantenedor
  (POL-11). Em `quick`/`standard`, `governance-tests` roda
  `run-tests.py --group fast --only governance --only sdd`, sem os testes que enumeram o
  checkout real, porque `scripts-tests` cobre `scripts/` quando essa superfície muda.
- Arquivo alterado, novo ou apagado fora das raízes de `selection.surface_paths` seleciona
  `selection.unmapped_surfaces`. Um `.md` na raiz seleciona `docs`. As saídas do próprio
  runner (`.local`, `.cache`) nunca entram nas pathspecs. `tools/` não é listado: só as
  entradas declaradas no catálogo são observadas, então um diretório novo em `tools/` precisa
  ser declarado em `selection.surface_paths` para ser detectado (POL-11).
- Saída compacta (stdout): `<estado> <duração> <check> <log retido>`, onde o estado é
  `passed`, `failed`, `error`, `blocked`, `recorded`, `findings` ou `reused`. Depois vêm as
  linhas `omitted - <check> <motivo>` e `results <results.json> product_acceptance=false`.
  O bruto fica retido em `.local/logs/<data>/` e o progresso detalhado sai em stderr.
- Cada resultado traz `duration_ms` e `inputs_sha256`, uma identidade única do run. Ela é o
  sha256 dos bytes atuais, rastreados e não rastreados, de toda a árvore permitida (as
  dependências entre superfícies são incertas), de todo `scripts/` (runner, adaptadores,
  catálogo e políticas) e das versões de `python3` e `cargo`.
  `--reuse-from` reaproveita só resultados `passed` com o mesmo check e a mesma identidade,
  gerados há no máximo `selection.reuse_max_age_hours` (24 h). Ficam fora do reuso os
  checks com base de vulnerabilidades (`dataset`) ou executor `toolbox`, porque suas bases
  envelhecem sozinhas. O resultado reaproveitado sai marcado `reused`, com `reused_from` e
  sem nova data de execução.
- Check indisponível (toolbox, toolchain) aparece como `blocked` ou `error`, nunca como
  aprovado; nada é instalado ou baixado.

## Configurar o ambiente consumidor

A documentação da instalação fica em `shared-toolbox/README.md`, dentro do
workspace `dev_audit/`. O procedimento canônico é
`shared-toolbox/docs/consumer-integration.md`; operação e preparo pertencem a
`shared-toolbox/docs/application.md`. Os antigos guias temáticos encaminham para
esses dois documentos. Esta integração foi conferida contra seus bytes em
09/11/2026.

Configure no ambiente local ou no CI, substituindo o caminho da instalação:

```bash
export TOOLBOX_ROOT="/caminho/da/shared-toolbox"
export TOOLBOX_BIN="$TOOLBOX_ROOT/bin/toolbox"
# Alternativa: disponibilizar toolbox no PATH, sem definir TOOLBOX_BIN.
```

`TOOLBOX_ROOT` é apenas uma conveniência para montar o caminho acima; o wrapper
do Ox descobre exclusivamente `TOOLBOX_BIN` ou PATH. Nenhum caminho pessoal,
scanner de `tools/` ou volume é selecionado diretamente pelo consumidor.
`tools/<ferramenta>/` contém receitas/documentação e `volume/` operacional da
plataforma; a entrada pública é `bin/toolbox exec`. `TOOLBOX_STATE`/`--state`
mudam índices/locks gerais e não deslocam esses volumes nem criam uma instalação
isolada. Quando usado, `--state` precede o subcomando da CLI.

O operador fornece Linux/amd64 no mesmo host dos bind mounts, Python 3.11+,
Docker acessível e imagens/bases preparadas, qualificadas e ativas. Para inspecionar
essa instalação, quando a tarefa autorizar comandos operacionais:

```bash
bash scripts/toolbox.sh doctor
bash scripts/toolbox.sh central list
bash scripts/toolbox.sh central status --tool ruff
```

`doctor` consulta Docker; list/status não homologam scans, e status não inspeciona
o daemon. Versões centrais ativas podem mudar: não copie o inventário datado da
plataforma para um pin no Ox. Rust/Cargo, dependências e testes do produto continuam
no consumidor. Imagens e bases pertencem ao operador. A exceção operacional
prevista no guia é a renovação automática central de OSV descrita abaixo.

## Executar as operações escolhidas pelo Ox

A interface padrão é a mesma do Ec, a partir da raiz:

```bash
./scripts/automate.sh plan --scope complete
./scripts/automate.sh run --scope complete
```

`plan` produz JSON sem executar Cargo/scanners ou preparar recursos. `run` prepara
o ambiente temporário e executa a mesma seleção. Sem `--scope complete`, todas
as superfícies são incluídas, exceto Grype, Bandit, Syft e YARA-X. `complete`
inclui esses quatro e rejeita `--surface`/`--check`, como no Ec.

### Acompanhar fases e resultados

`run` apresenta o andamento humano em stderr, em português. O total de fases é
calculado a partir dos checks realmente selecionados, mais preparação e
finalização/publicação dos logs. A contagem não é fixa e não altera a seleção.
Cada fase tem o mesmo peso: o percentual total é a parte inteira de
`100 × (fases concluídas + fração observável da fase atual) / total de fases`.
Isso mede trabalho concluído, não tempo estimado nem proporção de checks aprovados.
Uma fase com falha também pode estar concluída. O total só chega a 100% depois
de confirmar a publicação dos resultados; cancelamento e falha de publicação
não representam conclusão normal.
Durante a publicação, o indicador de atividade atualiza apenas o terminal: não
lê nem grava estado no diretório temporário que está sendo copiado e removido.

Quando há unidades observáveis, elas determinam o percentual da fase. No Geiger,
as unidades são os membros do workspace processados e a avaliação final; a tela
também mostra o contador de membros. As demais ferramentas, quando não fornecem
eventos mensuráveis, exibem `fase: indisponível`, atividade e tempo decorrido.
O relógio nunca inventa avanço percentual. Em TTY, a linha de atividade pode ser
atualizada; os blocos finais permanecem. Redirecionamento produz texto sem
sequências de controle. Em terminal compatível, todos os escopos usam títulos de
fase destacados, detalhes alinhados e recuados, e estados em caixa alta: SUCESSO
em verde escuro, FALHA em vermelho escuro e WARNING em amarelo escuro. São as
cores ANSI normais 32/31/33; a paleta do terminal define o tom efetivo. Os nomes
continuam identificando o estado quando a cor está desativada. A preferência
`NO_COLOR` do chamador e `TERM=dumb` desativam as cores; o padrão `NO_COLOR=1`
das ferramentas continua independente da apresentação humana.

Cada fechamento informa estado, duração, resumo e referência ao diagnóstico.
`passed` aparece como SUCESSO da execução; `findings` como FALHA por ocorrências;
`failed`/`error` como FALHA; `blocked` como BLOQUEADA; `recorded` como REGISTRADO,
sem aprovação de medição/inventário. Estados de skip e cancelamento são distintos.
O aviso “A aceitação funcional do produto é avaliada separadamente” explica o
limite desta execução; não indica falha ou reprovação. O estado de cada fase e o
código de saída informam seu resultado. Problemas são
enumerados com código/sinal, localização disponível, causa comprovada ou
`causa não determinada` e referência ao bruto. Contagens agrupadas não descartam
ocorrências: o relatório original continua sendo a fonte completa.

A apresentação não despeja saída arbitrária de ferramentas no terminal nem
transforma mensagens em comandos. Os streams originais continuam nos logs,
com a redação de segredos do Trivy já prevista no contrato. O JSON de `plan` e
os relatórios estruturados mantêm seus formatos. Quando recebe um sinal, o registro
de processo acrescenta `cancelled: true` e `signal`; `exit_code` e a saída pública
do runner usam 128 + número do sinal (INT 130, TERM 143, HUP 129), inclusive durante
a publicação. `child_exit_code` preserva o código observado do filho cancelado,
que pode ter seu próprio tratador de sinal. A limpeza do filho termina antes da
publicação. Contagens de avisos/skips só aparecem quando foram registradas;
ausência não significa zero. Falhas sem categoria conhecida usam `UNKNOWN`,
projetado como `causa não determinada`. Os arquivos auxiliares `progress.json` e
`progress-observed.json` registram contadores de apresentação; eles não substituem
o assessment nem modificam os gates. Durante a execução, os caminhos
temporários são válidos até a publicação; os logs publicados seguem a codificação
de caminhos da retenção. Se a publicação falhar, o runner informa falha e um log
emergencial temporário, quando sua captura for possível; esse diagnóstico não
contém cópias de fontes/datasets e não integra a retenção automática por datas.

No check de governança Ox, falhas de links reconhecidas são resumidas a partir
do stream que realmente as contém; stderr vazio não oculta diagnósticos de stdout.
Quando ambos contêm falhas, a projeção conserva a origem por stream. O resumo usa
somente metadados limitados e sanitizados, com indicação de omissões/truncamento;
saída desconhecida continua disponível no bruto e não se transforma em sucesso.
Após publicar, cada referência confirmada deve apontar a um arquivo retido existente.
Os caminhos publicados permanecem disponíveis durante a retenção vigente de duas
datas, sem promessa de armazenamento permanente.

Superfícies: `docs`, `scripts`, `application` e `security`. `--surface` e `--check`
são repetíveis; governança (`docs`) permanece obrigatória. Sem superfície explícita,
o check determina sua superfície; `coverage` exige `--surface application`.
Aliases: `fmt`, `check`, `build`, `test`, `clippy`, `syntax`, `tests`, `secrets`,
`sast`, `dependencies`, `syft` e `yara-x`. Os nomes anteriores também são aceitos.
`secrets` seleciona arquivos atuais e histórico. A aceitação gráfica permanece
um protocolo separado.

O runner respeita `TOOLBOX_BIN`, depois `TOOLBOX_ROOT`, PATH e os caminhos relativos
locais declarados em `config/automation.json`, incluindo `../dev_audit/shared-toolbox`.
Override explícito inválido não recebe fallback. O runner usa o label SELinux
`shared` por padrão (altera os xattrs dos mounts) e reutiliza `.cache/ox/cargo-home`
quando disponível; overrides do operador prevalecem. Não instala ferramentas nem
baixa crates. `scripts/toolbox.sh` continua portátil: somente `TOOLBOX_BIN` ou PATH,
com label controlado pelo chamador. Geiger pode precisar de dependências de outras
plataformas já presentes no cache.

Plugins Cargo sem seleção explícita no catálogo seguem a descoberta do Ec: o `PATH` do chamador tem prioridade;
o runner acrescenta `OX_CARGO_BIN` ou `${CARGO_HOME:-$HOME/.cargo}/bin` ao final
da busca. `OX_CARGO_BIN` permite selecionar o diretório de plugins separadamente
do cache de dependências; um valor explicitamente vazio é rejeitado. Para usar
uma instalação específica mesmo quando há outro plugin no `PATH`, coloque seu
diretório no início do `PATH`. Os testes de adaptadores usam `CARGO_HOME` e
plugins descartáveis, sem depender dos scanners instalados no ambiente do mantenedor.

O check Geiger tem seleção explícita em `checks.geiger.executable` no catálogo:
usa `.cache/ox/cargo-home/bin/cargo-geiger` com o SHA-256 da versão local corrigida
`0.14.0+ox.1`. O adapter verifica o caminho relativo, recusa symlinks e exige arquivo
executável com hash idêntico antes de invocá-lo. Essa seleção precede o `PATH`
somente nos checks que declaram `executable`; os outros plugins mantêm a descoberta
acima. Ausência, permissões inválidas ou hash divergente bloqueiam o check, sem
fallback para outro Geiger. O planejamento mostra o caminho declarado sem executar
nem preparar a ferramenta. Não é necessário exportar um `PATH` especial para a
execução normal; outra instalação exige seleção e revisão explícita do caminho/hash.

Geiger e a descoberta de membros usam todas as features. O parâmetro
`runtime.geiger_stack_bytes=16777216`, como no Ec, define `RUST_MIN_STACK` somente
no processo do scanner. Os relatórios continuam em JSON, com validação estrita
de omissões e tentativa de todos os membros, preservando os códigos e logs nativos.

Neste checkout, a seleção explícita do mantenedor para verificações completas
continua sendo:

```bash
TOOLBOX_BIN="$SHARED_TOOLBOX_BIN" \
TOOLBOX_SELINUX_LABEL=shared \
CARGO_HOME="$PWD/.cache/ox/cargo-home" \
  ./scripts/automate.sh run --scope complete
```

`SHARED_TOOLBOX_BIN` guarda, no ambiente do mantenedor, o caminho absoluto do executável
`shared-toolbox/bin/toolbox`; a receita canônica é a do
[workflow](../sdd/workflow.md#verificação-completa).

Compatibilidade: as chamadas antigas `--scope governance|rust|security|quality|full|complete`
e `--plan` continuam aceitas sem subcomando, com sua seleção e filtragem anteriores.
Elas não definem mais o padrão recomendado; `run --scope full` é inválido.

Somente `history` usa `scripts/config/native/gitleaks/gitleaks-history.ignore`: 1.753 fingerprints
históricos revisados, com commit, arquivo, regra e linha. O adapter verifica os
bytes desse conjunto antes de executar. São hashes de evidência, identificadores
SQLite, prosa e um teste sintético; nenhum diretório ou regra foi excluído.
Novos commits não herdam essas exceções; `gitleaks` sobre arquivos atuais não as
usa. A revisão inicial, de 11/11/2026, classificou 1.606 fingerprints.
Em 15/11, 147 ocorrências adicionais foram comprovadas como hashes SHA-256 de
arquivos em evidências JSON, incluindo `tokens.rs` no resultado citado da tela de
boas-vindas. `history` é o Gitleaks sobre commits,
incluindo documentação; não é uma execução de todos os analisadores sobre `docs`.
Trivy recebe o cache e o Checks Bundle da Toolbox; não redefine `--cache-dir`.
Geiger continua recusando relatórios com arquivos usados sem métricas, inclusive
Rust gerado: obter exit zero da ferramenta não basta para aprovar a medição.
Bandit usa `--quiet` para manter stdout como JSON, sem barra de progresso.
As ocorrências de subprocesso dos auxiliares nativos e testes de retenção também
estão vinculadas por hash à revisão estática; estilos e imports foram corrigidos
diretamente. O relatório acima registra os casos e os controles de detecção.

A política de licenças e as duas exceções temporárias de manutenção ficam em
[dependency-policy-20261109.md](../docs/licensing/dependency-policy-20261109.md).
Audit/OSV ignoram somente os dois IDs aprovados, mantendo os outros avisos ativos.

```bash
./scripts/automate.sh plan --surface security
./scripts/automate.sh run --surface security
./scripts/automate.sh run --surface scripts
./scripts/automate.sh run --surface scripts --check shellcheck
bash scripts/checks/run.sh --check history
bash scripts/toolbox.sh exec --tool ruff --project-root "$PWD" --timeout 120 -- check --config scripts/config/native/ruff/ruff.toml --no-fix --no-cache scripts/
python3 -m unittest discover -s scripts/tests -v
OX_REAL_SECURITY=1 python3 -m unittest discover -s scripts/tests -p test_real_security_backends.py -v
```

`TOOLBOX_BIN`, quando definido (inclusive vazio), precisa ser executável. Caso
ausente, o wrapper procura `toolbox` no PATH. Um override inválido falha sem
fallback. O wrapper deriva do template `templates/consumer/toolbox-native.sh`.
Mantém dois guards locais já existentes: Bash 4.4+ e recusa de override vazio.
O template aceita vazio como ausência; no Ox, remova a variável com
`unset TOOLBOX_BIN` para usar PATH. Não há fallback para um override inválido.
`OX_TOOLBOX_BIN` e `OX_SCANNER_BACKEND` foram removidos: os checks rejeitam essas
variáveis para evitar uma segunda autoridade. Remova-as dos ambientes anteriores.

| Check | Ferramenta / comando nativo | Papel |
| --- | --- | --- |
| gitleaks | gitleaks dir, redact=100, ignore-gitleaks-allow, exit-code 10 | obrigatório security |
| history | gitleaks git, log-opts=--all, mesma política | opcional; Git completo |
| osv | osv-scanner scan source --offline --all-packages --lockfile | obrigatório security |
| opengrep | opengrep scan, regras locais, strict, no-git-ignore, disable-nosem, exclusão ancorada de `application/vendor/` na raiz explícita do snapshot ([ADR](../docs/decisions/verification-repair-20261123.md)) | obrigatório security |
| bandit | bandit, YAML + INI explícitos, ignore-nosec, arquivos explícitos | somente complete no runner plan/run |
| ruff | ruff check --ignore-noqa --no-fix --no-cache | obrigatório quality |
| shellcheck | shellcheck --format=json, rcfile explícito | selecionado pelo catálogo no runner plan/run; opcional no CLI legado |
| trivy | trivy fs --scanners vuln,misconfig,secret, offline, skip-db-update e skip-java-db-update | opcional |
| grype | grype dir:/project -o json | opcional |
| sbom | syft scan dir:/project -o syft-json | inventário sem aprovação |
| malware | yara-x (entrypoint yr), scan JSON recursive | indicadores locais; sem detecção universal |
| audit / deny / machete | cargo-audit / cargo-deny / cargo-machete locais | security / quality |
| coverage / geiger | cargo-llvm-cov / cargo-geiger locais | medições opcionais |

`config/automation.json` conserva escopos security/quality/full/complete/governance/rust, a lista
de opcionais e os parâmetros dos scanners. `lib/registry.sh` lê o catálogo e monta argv nativo por scanner central. Comandos
locais ficam restritos à governança e às ferramentas Cargo do consumidor. `automate.sh` seleciona checks; `checks/run.sh` prepara entradas e
assessment; `lib/backends.sh` constrói o mesmo argv para plano/execução e avalia diagnóstico;
`lib/files.sh` conserva snapshots/manifests; `lib/reports.sh` valida relatórios.
`lib/lifecycle.sh` é responsável pela publicação, limpeza e status final;
`lib/progress.sh` apresenta os estados e diagnósticos.
ShellCheck seleciona todos os scripts .sh do manifesto efetivo, inclusive
security/prepare-datasets.sh e toolbox.sh, sem lista estática paralela.

A plataforma controla versões, imagens imutáveis, runtimes, instalação, bases e
cache. O Ox controla comandos, regras, configurações, fontes, dependências,
serviços e aprovação. Não há config/lock de consumidor no novo fluxo; os dois
arquivos obsoletos foram removidos de scripts/config. Evidências históricas
continuam intactas. Nenhum adapter ou import privado Python é necessário.

Snapshots privados incluem fontes selecionadas, configurações e regras. `.git`,
`.local`, target/dist e ambientes Python são excluídos da análise
de arquivos. Escopo: arquivos raiz reconhecidos e application/tools/scripts/sdd/
config/docs/.github/.codex; conteúdo fora dele não recebe certificação.
Links, especiais e ignores não revisados nas fontes selecionadas bloqueiam.
Os hashes e modos são conferidos antes/depois; cada execução tem pasta exclusiva.
History copia .git completo e verifica origem/destino; shallow, alternates,
commondir, links e worktrees externos bloqueiam. Não faz fetch.

Fontes ficam em /project:ro, resultados explicitamente em /out:rw; /db, /cache
e /data pertencem à plataforma. Não há project-write, rede, socket, devices ou
credenciais de host implícitos. Correção é operação separada e requer autorização
explícita de escrita restrita. Não há eval nem reescrita heurística de paths.

O diretório de `--project-root` é montado em `/project`; caminhos nativos relativos
partem dali, ou do `--workdir` explícito. Paths absolutos do host após `--` não são
convertidos. `--results` monta `/out`; `--stdout-file`/`--stderr-file` redirecionam
streams para arquivos novos no host, sem tee. Os gates Ox já capturam os streams
separados em diretórios exclusivos, portanto não precisam desses redirecionamentos.
O diagnóstico JSON permanece separado do relatório nativo. Rede default é none;
OSV recebe também --offline e os outros scanners conservam seus controles offline.

Antes de cada análise OSV por `exec`/`run`, o gerenciador central baixa e valida
a base se ela estiver ausente ou tiver aquisição de mais de 12 horas. Se a
aquisição necessária falhar, a análise não prossegue. Isso pode usar rede no
gerenciador, embora o scanner receba `--offline` e o container use rede `none`.
Essa é a única regra temporal de validade do OSV: conta desde o último download
bem-sucedido, inclusive atualização manual ou download de conteúdo idêntico.
Exatamente 12 horas ainda reutiliza; executar uma análise não reinicia o relógio.
A aquisição e a identidade são publicadas juntas no ponteiro central `current.json`;
um registro legado de aquisição vinculado à mesma base migra preservando seu
valor exato. Sem timestamp confiável, a base é adquirida novamente. Falha de
download/validação preserva a base anterior e impede a análise solicitada.
A substituição é lógica e atômica: snapshots imutáveis em uso não são apagados.
Datas upstream/advisories continuam como proveniência, sem expiração OSV por idade.
Não há pin, bloqueio ou atualização local de OSV em scripts; os demais scanners
continuam com manutenção explícita. CI e operadores precisam prever esse efeito
antes de executar os gates que selecionam OSV.

stdout/stderr são bytes da ferramenta, preservados em tool/*.log. A saída não é
JSON da plataforma. backend_record.json separado valida outcome native, código
nativo, versão, imagem sha256 e cleanup removed. Timeout/cancelamento/infra ou
cleanup incompleto nunca aprovam; o supervisor encaminha sinal e espera o prazo
de limpeza do executor. Não existe timeout externo que mate prematuramente a CLI.
assessment.json mantém tool_exit_code separado de runner_exit_code e exit_code
(classificação Ox). Achados precisam concordar com exit; schemas incompletos,
inventário ausente ou fontes omitidas falham. SBOM permanece recorded, sem aceitar
produto; todos os assessments têm product_acceptance=false.

Não registramos argv em process.json/command.json/assessment.json: comandos podem
conter credenciais. O transporte não seleciona env do host para containers.
Credenciais futuras devem usar --env KEY ou arquivos explicitamente montados ro,
com revisão específica. Streams brutos podem conter segredos impressos pela
ferramenta; ficam sob umask 077, sem truncamento e sem exclusão automática. Acesso
e remoção/retencão exigem revisão do proprietário. Gitleaks recebe redação nativa;
teste real com segredo sintético ainda depende de imagens ativas.

Trivy e Grype mantêm idade máxima de 120h. O diagnóstico público de exec
vincula database_metadata à identidade da base realmente montada. OSV conserva
a criação da geração publicada no GCS, origem, geração e SHA256 como proveniência;
o Ox exige metadados consistentes, sem compará-los com um limite de idade.
Trivy usa UpdatedAt nativo de cada base, nunca DownloadedAt; timestamps ausentes,
inválidos, futuros, inconsistentes ou vencidos bloqueiam. Grype mantém
validate-age=true e max-allowed-built-age=120h no YAML nativo. Nenhum consumidor
fixa snapshots. Exceções de advisories existentes permanecem inalteradas.

Rust 1.99.1, fmt/Clippy/build/test e dependências Cargo continuam responsabilidade
do produto, sempre locked/offline. cargo-audit, cargo-deny, cargo-machete,
cargo-geiger e cargo-llvm-cov estão fora do catálogo central inspecionado e usam
preparo local separado com proveniência. Não há suporte central simulado.
Machete, Geiger e cobertura executam sobre uma cópia de `application/`, incluindo
os crates e dependências vendorizados. A conferência de integridade usa os arquivos
selecionados da aplicação e as entradas de configuração do check.
RustSec usa prepare-datasets.sh --review ... --import ... --only rustsec ou
--download somente com autorização específica. Os comandos Cargo locais não fazem download, fetch ou instalação em gates;
a renovação central de OSV segue a regra acima. Cache não comprova cobertura.

A disponibilidade e as versões centrais devem ser conferidas na instalação.
Testes simulados validam somente o contrato.
A qualificação do Ox ainda precisa demonstrar, nos inputs atuais,
operações reais limpas/com achados/config inválida, supressões, segredos sintéticos,
concorrência, cancelamento, bases vencidas e integridade por Docker.

Recuperação de código usa o histórico Git. Não criar backups locais de scripts.
Logs seguem a retenção de duas datas descrita abaixo. Bases de ferramentas são
inputs operacionais em `.cache/ox/`, não cópias de recuperação.

### SELinux em hosts enforcing

O wrapper `scripts/toolbox.sh`, quando chamado diretamente, não seleciona rótulo
automaticamente. O runner `plan/run` aplica os defaults de `automation.json`,
incluindo `shared`; são interfaces distintas. Na chamada direta, ausente/vazia, a variável
`TOOLBOX_SELINUX_LABEL` deixa os mounts sem relabel; os contextos já precisam
permitir acesso. Após revisar os caminhos dedicados com o operador, selecione
explicitamente `export TOOLBOX_SELINUX_LABEL=shared` no ambiente que executará
os gates: fontes e bases ro,z; resultados/cache rw,z. A Toolbox precisa
suportar esse modo. Rótulos compartilhados permitem leitores concorrentes sem
relabel privado conflitante; permissões Unix e mounts somente leitura continuam
válidos. Definição explícita vazia preserva --mount sem relabel; private usa Z e
é adequado somente a diretórios exclusivos. Relabel altera xattrs dos caminhos
montados no host: use snapshots/resultados limitados e volumes da ferramenta,
nunca /home ou /usr inteiros. Nenhuma política SELinux global é desativada.
Se exec retornar Permission denied, examine modos Unix, travessia, contextos e
AVCs autorizados; errno 13 isolado não identifica a causa. Não renove bases nem
ative imagens para contornar uma falha de acesso.

### Revisão de falsos positivos — 09/11/2026

Fixtures deliberadamente inseguras de regras são dados .py.txt/.rs.txt em
scripts/tests/rules, não fontes executáveis. Para testar detecção, copie-as para
uma árvore descartável com extensões .py/.rs e execute as mesmas regras.
Bandit usa baseline de ocorrências revistas e Ruff ignora somente códigos em
paths exatos. scripts/config/automation.json (reviews.static) vincula fontes e políticas por
SHA-256: qualquer mudança exige nova revisão antes da análise; ausência da
revisão com baseline presente falha. Não há corte global de severidade, nosec/noqa
ou exclusão geral de testes. Bandit B404/B603/B607/B108/B405/B314 e seus espelhos no
Ruff, nas ocorrências anteriores a 2026-12-15, foram revistos como falsos positivos
(subprocess sem shell, ferramentas do PATH local, `/tmp` controlado, corpus SVG
versionado), sem vulnerabilidade aceita.

Em 2026-12-15, 495 ocorrências de scripts históricos em `sdd/tasks/` entraram na baseline,
cada uma com classe e fonte presa por hash. Nem todas são falsos positivos: 247 são nomes
previsíveis em `/tmp` com escrita ou execução possível, aceitos só porque nenhum código ativo executa
esses scripts. Não os reexecute; parta de uma cópia com diretório temporário exclusivo
([disposição](../sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/bandit-disposicao.md)).

`check-ox.py` aceita duas exceções, ambas só em evidência sob `sdd/tasks/<ID>/` e presas ao
sha256 do arquivo: link declarado indisponível em `tools/governance/config/link-origins.json`
(`unavailable`) e membro não regular nomeado em `tools/governance/config/sealed-archives.json`.
Arquivo alterado, ocorrência não declarada, declaração sem uso ou link que resolve falham. A
saída aprovada informa quantas exceções estão em vigor.

### Cache Cargo local desta instalação

O gate local usa `CARGO_HOME="$PWD/.cache/ox/cargo-home"`, conforme AGENTS.md.
O preparo explícito, fora dos checks offline, é:

```bash
CARGO_HOME="$PWD/.cache/ox/cargo-home" cargo fetch --manifest-path application/Cargo.toml --locked
```

O preparo de 09/11 importou archives já revistos e adquiriu os itens ausentes pelo
Cargo com lockfile preservado. Os checks continuam `--locked --offline`; não
fazem instalação, atualização de versões ou download implícito de crates.

## Caminhos e retenção local

`lib/common.sh` resolve caminhos; `lib/logs.sh` publica somente diagnósticos em
`.local/logs/AAAA-MM-DD/`, com arquivos por execução/ferramenta e no máximo duas
datas. Antes de publicar uma terceira data, apaga a mais antiga. Snapshots e builds
dos scanners ficam em diretórios temporários descartados ao encerrar a execução.
Evidência bruta de task fica em `.local/evidence/<ID>/`. O diretório cujo arquivo mais
recente passou de `retention.evidence_days` (30) é removido, salvo se contiver `.pin`
(auditoria pendente ou retomada dependente). Use `bash scripts/local.sh` para simular a
rotação dos logs e da evidência, ou `--apply` para aplicá-la.
Não há requisito de cópia preservada. Detalhes e limites no
[guia canônico](../docs/development/local-artifacts.md).

## Configuração centralizada — 13/11/2026

`config/automation.json` é a autoridade para escopos, opcionais, ferramentas,
executores, políticas, timeout nativo, idade das bases, seleção de fontes, caminhos
locais e revisões de exceções. `config/native/<ferramenta>/` contém os formatos
nativos; `rules/opengrep/` e `rules/yara-x/` contêm regras próprias. Não há cópias
ativas nos caminhos antigos. YAML/INI Bandit são complementares: o INI explícito
impede descoberta de configuração ambiente. O baseline permanece vinculado à revisão.

A organização segue Ec; suas credenciais, serviços web/PostgreSQL, suítes de
browser e exceções específicas não se aplicam ao desktop Rust/Iced. A interface padrão segue `plan|run`, com a sintaxe antiga preservada para compatibilidade. Mudanças no catálogo são dados, nunca código avaliado pelo shell.

As evidências atuais dessa feature usam entradas presentes na distribuição de
governança. Observações anteriores que também dependem de `application/`, bases
locais ou bytecode ficam preservadas como histórico, sem serem reusadas para
aprovar novos bytes. A feature continua incluída e verificada nas cópias
independentes.


## Padrões dos analisadores — sucessão de 13/11/2026

Ruff adota os grupos do Ec (segurança Python permanece no Bandit integral);
ShellCheck habilita todas as verificações opcionais; Clippy usa all/pedantic/nursery/cargo,
todas as features e keep-going. Bandit verifica também exceções tipadas vazias.
Syft amplia o inventário de arquivos/archives e Grype mantém achados não corrigidos.
Trivy habilita vuln/misconfig/secret, inclui dependências de desenvolvimento e
conta os três tipos de achado. Seu relatório persistido remove valores/trechos de
segredos, conservando hash/tamanho do bruto e indicação da perda. Relatório inválido
falha sem publicar seu conteúdo. Opengrep incorpora os indicadores Rust do Ec e
YARA-X inclui a assinatura de teste EICAR, além das regras existentes do Ox.

As políticas próprias de licenças, exceções Audit/OSV, fingerprints históricos e
baseline Bandit continuam específicas do Ox. Os catálogos externos adicionais e
o executor CodeQL do Ec são capacidades distintas e não estão implementados neste
runner. Não há alegação de equivalência da cobertura inteira dos dois produtos.
Padrões mais amplos podem revelar achados no código existente; a migração de
configuração não declara a suíte completa aprovada.

## Correções da execução de 13/11

O planejamento legado também dispensa Rust/Cargo instalados. A sucessão de
paridade com Ec substitui a antiga prioridade do cache pela busca PATH primeiro,
descrita acima. Nenhum gate compila ou instala ferramentas. A correção de 15/11
declara o Geiger corrigido localmente por caminho/hash no catálogo, como descrito
acima; a antiga seleção manual por `PATH` fica substituída para esse check.
SC2310 foi revisto por chamada: predicados propagam falhas explicitamente; os
produtores de inventário têm seus códigos conferidos antes de carregar arrays.
As regras dos linters continuam ativas. As disposições de duplicidade/licença
estão na [política de dependências](../docs/licensing/dependency-policy-20261109.md).

### Seleção complete: interfaces distintas

No catálogo atual, `run --scope complete` seleciona 26 checks pelas superfícies,
incluindo `scripts-syntax` e `scripts-tests`. A interface legada `--scope complete`
usa a lista `scopes.complete` de 24 checks. Esses números descrevem seleção,
não execução ou aceite. `plan --scope complete` permite inspecionar a seleção
atual sem executar scanners. Os defaults do runner (incluindo a descoberta
relativa `../dev_audit/shared-toolbox/bin/toolbox`) implementam a paridade
registrada em scripts-centralization; o wrapper público preserva override/PATH.
A verificação completa deste checkout continua usando a seleção explícita do
mantenedor em AGENTS.md.

## Correções da análise de scripts — 17/11/2026

As duas interfaces conservam suas seleções documentadas e agora aplicam os mesmos
padrões de ambiente e a mesma precedência de resultado: erro (2), bloqueio (3),
achado/falha de check (1), sucesso (0). Os códigos brutos das ferramentas continuam
nos relatórios. Achados do cargo-deny usam 1 no agregado mesmo quando o código
nativo é uma máscara 2/4/8. Variáveis explicitamente definidas pelo operador,
inclusive vazias, são preservadas; os comandos Cargo conservam `--locked --offline`.

`reports/summarize.sh RESULTS.json` lê o `check`, estado e código efetivamente
publicados pelo runner, sem exigir nem reproduzir argv. Retorna o mesmo agregado.
`omitted` registra os checks das superfícies escolhidas não selecionados pelo filtro
ou escopo; governança continua obrigatória. Categorias estáveis `reason_code`
permitem explicar falhas de bases, entradas, ferramentas, políticas, executor e
relatórios sem imprimir mensagens livres das ferramentas no terminal.

`local.sh --path` processa todos os argumentos antes de resolver o caminho; a ordem
de `--root` é indiferente. Valores ausentes, raiz inexistente e ações conflitantes
retornam erro de uso. O catálogo rejeita tipos/caminhos inválidos nos seletores,
caminhos locais e bindings de revisão antes da execução.
