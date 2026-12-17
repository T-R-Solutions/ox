# Alcance das operações da resposta r25

Leituras iniciais: AGENTS.md, seções aplicáveis da constituição, project, workflow,
pré-imagem do workflow, ADR público de separação, registro desta task, parecer público
r1 e os três arquivos nominalmente autorizados em escopo-autorizado.

Conferência de conteúdo: caminhos nominais de A, seus 174 arquivos, B e C; somente o
membro `scripts/config/native/bandit/bandit-baseline.json` do archive público de
validação ba-validation-02 da VARREDURA foi lido para os textos removidos de GB07.
O archive não foi extraído no checkout. O script de conferência rejeita caminhos
absolutos, traversal, componentes proibidos e ancestrais simbólicos.

Montagem interna por lista positiva: fontes públicas de scripts, sdd/tools, specs,
ADRs, templates, docs, skills e perfis Codex, tools/governance; registros canônicos
públicos, entradas do manifesto autorizado, runner da r24 e dependências nominais de
inputs e links locais. Não se percorreu a raiz do projeto para depois excluir o kit.
Além do parecer desta task, somente o parecer público da SDD-ENXUTO foi acrescentado,
após autorização expressa do mantenedor, como dependência de três links: sem julgar
seu conteúdo ou acessar sua fonte privada. O inventário registra hashes por caminho;
as omissões de destinos inexistentes ou diretórios estão em copia-omissoes.json e
não são silenciosamente declaradas resolvidas.

Execução: bwrap com /usr, /bin, /lib e /lib64 somente leitura, /proc e /dev próprios,
/tmp descartável, cópia montada em /material, somente esta pasta de evidência em
/saida e rede separada. O checkout e seu Git não são montados. Os comandos e montagens
exatos, exits e brutos estão nos JSON/stdout/stderr das execuções. Git eventualmente
acionado pelos testes opera em fixtures ou na cópia sem metadados do projeto.
As fixtures sintéticas não são cópias do kit. Não se afirma isolamento absoluto do host.

Escritas no repositório: somente este novo diretório de evidências e a revisão r25 do
registro, com comparação prévia do hash r24 e cópia integral preservada. Manifesto,
parecer público, pareceres congelados, fontes A/B, arquivos C, baseline e métricas
não são editados. A cópia pode receber dependências públicas faltantes, sempre com
manifesto complementar e preservação dos resultados anteriores. Não se modifica
teste, configuração, política ou runner para transformar falha em aprovação.

O material produzido é evidência de execução, não um novo parecer independente ou
pacote selecionado para o auditor. A designação excepcional não comprovada bloqueia
somente o acionamento dependente; o restante da resposta segue a autorização vigente.
