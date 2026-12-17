# AC-07 — procedimento para o mantenedor (scanners de contêiner com e sem `sdd/tasks/.ignore`)

Executor: mantenedor (Docker e Shared Toolbox). Não executado na r2: Docker/toolbox reservado
ao mantenedor. Nenhuma configuração de scanner é alterada por este procedimento.

## Por que só o `.ignore` aninhado

`source_selection` (`scripts/lib/files.sh`) monta `/project` com os diretórios de
`inputs.roots` (`application`, `tools`, `scripts`, `sdd`, `config`, `docs`, `.github`, `.codex`)
e, na raiz, só os nomes de `inputs.root_patterns` (`*.md`, `*.toml`, `*.json`, ...). O `.ignore`
da raiz não casa com nenhum padrão e nunca entrou em `/project` (r1 nem r2). Já
`sdd/tasks/.ignore` está sob `sdd` e **entra** em `/project/sdd/tasks/.ignore`.

Se algum scanner respeitar arquivos `.ignore` (semântica da crate `ignore`), deixaria de
examinar `/project/sdd/tasks/<ID>/`. Opengrep e Bandit já falham fechados se omitirem
entrada selecionada (`scripts/lib/backends.sh`, `SAST omitted selected input` e
`Bandit omitted selected input`); gitleaks `dir`, trivy `fs`, grype, syft (`sbom`) e
yara-x (`malware`) não têm essa verificação.

## Passos

Na raiz do Ox, com a receita do ambiente do mantenedor (`scripts/README.md`):

```bash
export TOOLBOX_BIN="$SHARED_TOOLBOX_BIN" TOOLBOX_SELINUX_LABEL=shared

# A. Estado atual (com sdd/tasks/.ignore)
sha256sum sdd/tasks/.ignore            # anotar; deve coincidir com o input do registro
./scripts/automate.sh run --surface security
# anotar o diretório de logs da execução informado pelo runner (em .local/logs/)

# B. Sem o .ignore aninhado (.local/ é ignorado pelo Git e excluído do snapshot)
mv sdd/tasks/.ignore .local/ruido-busca-sdd-tasks.ignore
./scripts/automate.sh run --surface security
mv .local/ruido-busca-sdd-tasks.ignore sdd/tasks/.ignore
sha256sum sdd/tasks/.ignore            # deve repetir o valor de A
```

## Comparação (A × B)

1. `selected-inputs.json` das duas execuções: idênticos, exceto a entrada
   `sdd/tasks/.ignore`, presente só em A.
2. Por scanner, o conjunto de alvos ou achados:
   - gitleaks (`dir`): achados (`report.json`) idênticos;
   - trivy (`fs`): `Results[].Target` e pacotes listados idênticos;
   - grype e syft (`sbom`): localizações de artefatos (`locations[].path`) idênticas;
   - yara-x (`malware`): arquivos examinados e achados idênticos;
   - opengrep e bandit: sem `INPUT_INVALID`.
3. Exit e status de cada check iguais entre A e B.

Esperado: nenhuma diferença além da própria entrada `sdd/tasks/.ignore`.

## Se houver diferença

Algum scanner leu `sdd/tasks/.ignore` e deixou de examinar evidências. A decisão é do
mantenedor; nada é alterado pelo executor. Opções: (1) remover `sdd/tasks/.ignore` e voltar
ao layout r1 (padrões só na raiz, fora de `/project`, com a limitação de subdiretório
documentada); (2) excluir `.ignore` do snapshot nos gates (`inputs.exclude_names` ou a
verificação `Source ignore requires review` em `source_inventory`), que é mudança de gate e
exige task própria.
