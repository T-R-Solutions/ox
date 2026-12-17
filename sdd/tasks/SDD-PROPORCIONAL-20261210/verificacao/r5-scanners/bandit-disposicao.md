# Disposição dos 498 achados do Bandit (S1) — proposta do executor, 2026-12-15

Origem: relatório nativo de `ox-run-45Xv7TUa`. Cada achado está em [bandit-classes.tsv](bandit-classes.tsv),
com classe dada por [bandit_classes.rs](bandit_classes.rs), que falha se algum ficar sem classe.
As 182 fontes históricas têm os mesmos bytes que foram varridos ([hashes](bandit-fontes.sha256)).

Contexto comum das 495 ocorrências históricas: são scripts de evidência em `sdd/tasks/`, citados por
hash; nenhum código ativo (`scripts/`, `tools/`, `.codex/`, `application/tools/`) os executa; nenhum usa
`shell=True`, `eval`, `pickle` ou rede. Argumentos e caminhos vêm do próprio script ou do operador local.

| Classe | Achados | Regra | Por que não é, ou é, vulnerabilidade |
|---|---:|---|---|
| S0-IMPORT | 17 | B404 | Só o import; as chamadas são tratadas abaixo |
| S1-ARGV-LITERAL | 50 | B603 | Lista literal, sem shell; metacaractere não é interpretado |
| S2-ARGV-LISTA-SEM-SHELL | 77 | B603 | Lista montada no arquivo ou recebida por função local, sem shell |
| S3-BASH-PROGRAMA-CONSTANTE | 4 | B603 | `bash -c` com programa constante; dados entram como posicionais |
| S5-BASH-EM-LISTA-VARIAVEL | 1 | B603 | `qualify.py:199` (r24): a lista recebida é `bash -c` com uma linha lida de arquivo do repositório e conferida contra constante; sem entrada externa |
| S4-GIT-PELO-PATH | 2 | B607 | `git` resolvido pelo PATH do operador, mesma confiança já aceita em `governance_support.py` |
| T1-API-SEGURA | 14 | B108 | `mkdtemp`/`TemporaryDirectory`: nome aleatório, modo 0700 |
| T2-COMPARACAO | 66 | B108 | O literal só é comparado ou usado como prefixo; nada é criado por ele |
| T3-AMBIENTE-DO-FILHO | 7 | B108 | `TMPDIR=/tmp` ou limite do Git para o filho; um arquivo usa `HOME=/tmp` |
| T4-NOME-PREVISIVEL-LEITURA | 3 | B108 | Lê caminho fixo criado antes pelo operador; o arquivo não escreve nem executa nada |
| T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO | 247 | B108 | **Fragilidade real (CWE-377), inerte.** O arquivo usa nome previsível em `/tmp` e escreve ou executa algo; inclui binários executados a partir de `/tmp` |
| X1-EXEC-DE-FONTE-DO-REPOSITORIO | 4 | B102 | `exec(compile())` de arquivo do repositório com caminho fixo, em teste |
| X2-CONTINUE-EM-EXCECAO-TIPADA | 2 | B112 | Exceção específica e esperada (arquivo ausente; log que não é JSON) |
| X3-SHA1-DE-OBJETO-GIT | 1 | B324 | Identidade de blob Git, não segurança |
| Corrigidos no código ativo | 2 | B603 | `test_snapshots.py` e `test_gitleaks_manifest_exceptions.py` usam o adaptador revisado |
| Fonte arquivada | 1 | B101 | `mutate.py` → `mutate.py.txt`, mesmos bytes; substituto em Rust |

T5 (e, em grau menor, T4 e T3) não é falso positivo: com outro usuário hostil na mesma máquina, um
nome previsível em `/tmp` permite pré-criação ou troca do conteúdo e, quando o script executa o que
está lá, execução de código alheio. A classe cobre 120 arquivos e é conservadora: sem análise de fluxo,
basta o arquivo escrever ou executar algo para o caminho contar aqui. O que reduz o risco: ninguém executa esses scripts, a máquina
tem `fs.protected_symlinks=1` e `fs.protected_regular=2`, e corrigi-los mudaria evidência citada por hash.
Condição: quem retomar a task de origem não deve reexecutar o original; deve partir de cópia com
diretório temporário exclusivo.

Mecanismo: objeto nativo na baseline por ocorrência e sha256 de cada fonte em `automation.json`.
Byte alterado, arquivo recriado com outro conteúdo ou achado de outra regra volta a falhar.
Nenhuma regra, severidade ou diretório foi desligado.

Correção após a primeira revisão em contexto novo: a versão inicial contava 164 em T5 e 66 em T4. A
revisão achou escrita e execução dentro de T4 e leitura dentro de T2; a regra ficou mais conservadora
e o total de T5 subiu para 236. A segunda passagem recusou 11 linhas de T2 que exigem o caminho do
binário executado em seguida; movidas, T5 ficou com 247 e T2 com 66, e as treze demais classes já
estavam aprovadas.
