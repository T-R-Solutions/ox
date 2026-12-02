# T34 — preparação independente r5

Contratos lidos: AGENTS, constituição, workflow (papel verificador e etapa 8), projeto,
task FECHAMENTO-F0-20261201/r5, spec f0-gate, ADR F0 e open-questions.
Métodos lidos: software-testing, software-delivery (incluindo build-inputs-and-trust),
performance-engineering (measurement-and-diagnosis e changes-and-comparisons), rust.

Escopo: autoridades nomeadas, ferramentas SDD focadas e artefatos nominais r4/r5
autorizados pela coordenação. Escrita exclusivamente em r5/verification. Sem
Git, download, enumeração global, promoção, persistência ou acesso vedado pela POL-11.

AC-19: conferir controle D12 atual nos 389 caminhos do manifesto congelado,
candidato/delta único de configuração e binários identificados; recompor contraste
contemporâneo e decomposição frame pesado/leve/tempo restante. O contraste isola
o efeito do perfil sob o workload observado; não separa CPU de espera por wall-clock.

AC-20: replay direto dos treze testes do renderer congelado, comparar vinte RGBA
com D12, validar asserts de metadados e recompor grafo a partir de Cargo metadata
offline quando coordenado. Inspecionar comandos e perfil efetivo do app e do teste
separadamente: profile.test pode ter configuração diferente de profile.dev.
Recompor foco RGB exato e jornadas a partir dos brutos arquivados pela raiz.

AC-21: recompor todas as doze células a partir dos brutos: 3 warmups, 20 samples,
3 janelas CPU de pelo menos 10s por célula; PID/geometria/tempo/frames bem-sucedidos,
resposta máxima, frame máximo, RSS amostrado e ticks/Hz/wall. Não filtrar amostras
válidas ou substituir a matriz por piloto. +2ms de correlação X11 preservados.

AC-22: conferir patch/configuração/grafo/impacto, entrega reproduzível e gates
focados depois da integração pelo escritor. Parecer sem hashes; o escritor grava
evidence e hashes. Produto/F0 mantêm decisão e critérios próprios.

Estado inicial: AC-19–22 UNVERIFIED; candidato e GUI ainda não entregues.
Nenhuma execução Cargo, renderer ou GUI realizada nesta preparação.

Atualização de método: o primeiro ensaio do reducer próprio contra a célula r4
X11 saiu 1 por exigir igualdade entre elapsed monotônico e diferença dos timestamps
epoch. Os clocks são amostrados separadamente. O parser foi corrigido para preservar
elapsed_ms como stopwatch observado e usar epoch apenas na correlação/decomposição;
nenhuma amostra foi descartada ou alterada. O segundo ensaio saiu 0 e recompôs
135,395624 ms de resposta e 101,195720 ms de frame. Wayland saiu 0.

Extensões autorizadas pela coordenação: inputs vigentes nominais da task para
preflight/gates focados; diagnóstico `/tmp/ox-f0-r5-diagnostic-B` nos 390 caminhos
do manifesto; D13 e D14 nos caminhos dos respectivos manifestos. D12P e D13 tiveram
sondas negativas preservadas. Os replays independentes pesados aguardam o candidato
final e a reserva de CPU. Não houve execução do replay preparado para D12P ou D13.

Skill adicional lida para instrumentação: observability-and-diagnostics, com
signal-design e hypothesis-and-evidence. Visual-regression foi lida para o futuro
comparativo exato de retorno de foco; não renova revisão de layout.
