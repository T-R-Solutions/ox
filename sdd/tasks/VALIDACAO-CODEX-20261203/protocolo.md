# Qualificação do contexto Codex

A CLI observada foi `codex-cli 0.172.0`. Cada rodada abriu um processo efêmero fora do checkout, em um diretório próprio com apenas o material autorizado. O lançador nativo recebeu o modelo e o esforço do perfil de validação. O pedido chegou pela entrada padrão e a resposta pelo fluxo JSONL.

```bash
codex -a never exec --strict-config --ephemeral --ignore-user-config \
  --skip-git-repo-check --sandbox read-only \
  --disable multi_agent --disable multi_agent_v2 --disable apps --disable plugins \
  --disable hooks --disable memories --enable skip_host_skill_discovery \
  -c 'project_doc_max_bytes=0' -c 'web_search="disabled"' -c 'agents.enabled=false' \
  -m "$OX_VERIFIER_MODEL" -c "model_reasoning_effort=$OX_VERIFIER_EFFORT" --json -
```

A CLI sinalizou `skip_host_skill_discovery` como opção em desenvolvimento. A execução interna contou com a proteção nativa de somente leitura e as regras de execução do cliente. A inicialização no sandbox da sessão principal falhou com `Read-only file system`. As execuções foram repetidas com autorização da inicialização do cliente e mantiveram a restrição interna de somente leitura.

O subagente iniciado sem herança relatou metadados de execução e instruções com papéis de agentes. A sessão avulsa da primeira sondagem apontou contexto adicional sem classificar o conteúdo. Nos ensaios seguintes, a pergunta distinguiu dados genéricos da plataforma de informações sobre os agentes da tarefa. Cada processo informou o seu marcador, reportou ausência de equipe no contexto e realizou somente as operações registradas. Esse resultado observa a inicialização e o comportamento nas rodadas. A inspeção do contexto foi declarada pelos próprios processos. O protocolo oferece separação por instruções e preparação do diretório, com acesso condicionado às permissões efetivas.

## Ensaios e alcance

- [casos.json](casos.json) guarda as entradas e os eventos dos três ensaios fictícios. Os fontes [parcial.py](parcial.py) e [corrigido.py](corrigido.py) correspondem aos arquivos `resumo.py` usados em diretórios distintos.
- O primeiro ensaio recusou a entrega com um caso ausente dos critérios, apesar de a saudação testada passar. A primeira versão do pacote também deixou os canais de saída indistintos. A análise reincorporou a condição do argumento ausente ao critério e o novo pacote permitiu capturar os canais separadamente.
- Os materiais parcial e corrigido foram preparados como fixtures. A coordenação percorreu os estados e conferiu os comandos e vereditos. O ensaio observa a devolução, a verificação de versões distintas e o aceite da correção. O roteamento é executado pelo controlador conforme o workflow.
- O cenário sem material não executou comando e manteve os critérios em `UNVERIFIED`, com condição para retomar.
- [contrato.txt](contrato.txt), entregue como `contrato.md` na sessão, reproduz as três seções do workflow sob análise. [pacote-verificador.txt](pacote-verificador.txt) registra o pedido enviado para observar a task. O pacote exclui identidades da equipe, plano, conversas e registro integral.
- [lancamento.json](lancamento.json) registra a interceptação local da requisição API da CLI em
  duas inicializações com o mesmo perfil e a mesma configuração de contexto, uma por rota.
  Um `AGENTS.md` e um perfil fictício continham marcadores distintos no diretório de ensaio.
  O oráculo também procurou o marcador da outra rota, a raiz do Ox e as ferramentas de equipe.
  Cada requisição continha o pedido da rodada e os valores escolhidos de modelo e esforço.
  Os cinco sinais de exposição ficaram ausentes. O endpoint retornou HTTP 400 intencional logo
  após a captura. O provedor remoto foi observado separadamente nos ensaios com execução.
- Os [eventos de retomada](eventos-retomada.json) registram a sequência seguida nesta própria
  tarefa, com o comando e a saída dos testes focados executados após a correção. O
  [pacote da segunda rodada](pacote-verificador-rodada-2.txt) inclui esses estados sem enviar
  o texto do parecer anterior.
