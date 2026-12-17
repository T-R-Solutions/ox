# Contexto da validação

CLI observada: codex-cli 0.172.0, mesma versão da qualificação de referência
VALIDACAO-CODEX-20261203. Sessões efêmeras separadas fora do checkout, com cópias
nominais dos arquivos autorizados e destino de retorno via stdout JSONL. Modelo
gpt-6.1-sol e esforço high conferidos no perfil existente ec_verificador.toml.

Comando nativo (cwd do pacote temporário de cada rodada):

```bash
codex -a never exec --strict-config --ephemeral --ignore-user-config \
  --skip-git-repo-check --sandbox read-only \
  --disable multi_agent --disable multi_agent_v2 --disable apps --disable plugins \
  --disable hooks --disable memories --enable skip_host_skill_discovery \
  -c 'project_doc_max_bytes=0' -c 'web_search="disabled"' -c 'agents.enabled=false' \
  -m gpt-6.1-sol -c model_reasoning_effort=high --json - < package.txt
```

A inicialização no sandbox retornou filesystem somente leitura e exit 1; a
repetição recebeu aprovação explícita para inicializar externamente, preservando
as ferramentas internas em modo read-only. Configuração do projeto temporário
não foi confiada. Não se criaram wrapper, lançador ou sandbox adicionais.

Rodada 1: pacote e trilha preservados. A sessão declarou inicialmente ausência de
equipe/histórico, mas interrompeu ao ler o campo reason do registro estático, que
continha histórico de revisões anteriores. Todos ACs UNVERIFIED; nenhuma revisão
ou repin decorre dessa rodada. Não houve acesso a conteúdo privado vedado.

Rodada 2: diretório novo, sem retorno da rodada 1, sem qualquer campo reason;
static-bindings.json contém somente sources/policy_files. Bases Python conhecidas,
fontes atuais, recorte de workflow, skills e configuração necessária seguem no
pacote. Relatórios de execução e registro integral da task não são enviados.

O pacote cobre revisão estática e regressões focadas. O corpus de links, histórico
de segredos, scripts históricos e bases completas de scanners não são entregues;
a ausência deve permanecer como limite por AC. Separação por instruções e flags
nativas, sem alegação de isolamento absoluto. Contexto recebido é classificado
pela sessão; a qualificação de referência observou os flags de lançamento em
captura controlada, que não foi repetida nesta task.

Rodada 2 interrompida antes de ler material por interpretar uma referência nominal
em metadado de ambiente como identidade vedada. Nenhuma análise, teste ou repin.
A análise confrontou isso com o contrato: a proibição é informação sobre quem
analisou, planejou, executou ou testou a entrega; metadado genérico de ambiente não
estabelece essa relação. Rodada 3 inicia em outro diretório e processo, com a
distinção literal no prompt e sem o parecer anterior. A vedação a identidades
operacionais, conversa, plano e resultado da execução permanece intacta.

Rodada 3 concluída com exit 0 da CLI e parecer REJECTED. A sessão confirmou
contexto permitido, comparou bases/pins e aprovou a adequação estática dos dois
testes modificados para repin. Executou 13 testes próprios em memória com exit 0.
Os 28 testes baseados em TemporaryDirectory falharam na preparação do ambiente
read-only, sem exercitar o comportamento. AC-01/02 INCONCLUSIVE, AC-03 REJECTED
pelo recibo expirado e AC-04 UNVERIFIED por pacote insuficiente. Nenhum aceite
integral decorre dos testes em memória. AC-05 foi explicitado no retorno à análise
e aguarda nova observação. A raiz conferiu os 25 bindings após o repin restrito.
