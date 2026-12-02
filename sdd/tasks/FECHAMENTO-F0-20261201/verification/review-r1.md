# Parecer técnico independente — F0, r1

Observação em 2026-12-01, por contexto distinto do implementador. Este parecer é
parcial: a produção, o lockfile e os perfis permaneceram na baseline observada;
o coletor/teste desktop ainda recebe alterações e a revisão visual final ainda
não foi entregue. Não fecha F0. Não altera critérios, implementação ou registro.
O escritor do registro deve vincular os inputs abaixo e reobservar os que mudarem.

**Resultado:** AC-01 e AC-02 aprovados no alcance descrito; AC-03 inconclusivo;
AC-04 e AC-05 rejeitados. Os excedentes X11 são suficientes para impedir o
fechamento. Q10 e a revisão visual ainda têm lacunas independentes.

## Método e alcance

Foram lidas as autoridades comuns e o registro exato desta task; os três contratos
recuperados; o ADR F0, política de versões e decisões abertas; specs F0, runtime,
host, verificação, UI de tarefa e persistência; README e contratos/arquitetura
da aplicação. Houve revisão dos consumidores reais `Controller`, `Desktop`,
`Runtime`, `Host` e `Engine`, dos executáveis de fixture e dos testes relacionados.
Não se tomou resumo de agente como evidência de funcionamento.

Skills lidas: software-testing, rust, performance-engineering,
application-security, autonomous-verification-engineering,
agent-runtime-engineering e plugin-protocol-engineering. Foi lida também a
referência Rust concurrency-and-safety.

Ferramentas receberam escopo de caminhos explícito. Não houve acesso Git,
verificação completa, downloads, GUI, sessão pessoal ou outra task. Nenhuma
produção ou entrada do gate foi editada. Escritas deste verificador ficam em
`verification/`. Os testes rodaram somente depois da liberação da janela pela
coordenação; não houve nova medição pesada ou coleta de cobertura.

## Inputs e papéis

| Grupo de inputs | Papel | Uso efetivo |
|---|---|---|
| `sdd/constitution.md`, `workflow.md`, `project.md`, template da task e registro FECHAMENTO-F0 | contrato/configuração | Autoridade, ACs, roteiro e limites; registro ainda sem integração da etapa 8 |
| `contract-f0-matrix.json`, `contract-quality-proposal.md`, `contract-gui-decision-proposal.md`, ADR F0 e política de versões | oráculo/contrato | Condições 7P+13Q, exclusões adotadas e limites; estados históricos não usados como observação atual |
| Specs de runtime/host/verificação/UI/persistência; README; `docs/architecture/{application,contracts}.md` | contrato/material documental | Comportamento declarado e honestidade do histórico |
| Manifestos, toolchain, fontes próprias e dois vendors declarados em `application/` | material/configuração | Código, consumidores, precondições de build e comparação de conteúdo |
| `exec/sources-before.json`, `sources-summary.json`, `client/source-inputs.json` e seus arquivos exatos permitidos | material/configuração | Conferência atual de 129 entradas do backend e 178 entradas do cliente, incluindo assets/registry do cliente |
| `exec/{fmt,check,clippy,test,toolchain,cargo-version}.*` | resultado/configuração | Inspeção de comandos, saídas, skips e versões; não reexecução independente de todos esses comandos |
| Fontes/testes de ox-agent, ox-plugin, ox-verification e ox-ui; `verification/focused-controls.log` | material/oráculo/resultado | Revisão e nova execução independente dos controles |
| Harnesses, `exec/backend-measure.log`, logs de `/usr/bin/time`, três logs de histórico e corpus | material/oráculo/resultado | Reposição das estatísticas e exame das asserções do workload |
| `exec/coverage.json`, `coverage-changed.lcov`, `f0_measure.after.diff`, ambientes/comandos de cobertura | resultado/configuração | Soma por arquivo/componente e cálculo independente das linhas adicionadas executáveis |
| `runner_client.py`, `runner_x11.py`, instrumentos preservados em `client/`, manifestos e binários exatos referidos | material/configuração | Fronteira do timer, isolamento da instrumentação, identidades e limites |
| `gui/matrix-3650a321` e `gui/x11-run-9c3f9f74/x11-matrix` | resultado | Reposição de 240 respostas, frames por PID/geometria/tempo, RSS e CPU |
| `gui/summarize-wayland.py`, `summary-revised.json`, `wayland-measurements.md` | material/resultado | Execução do resumo sucessor e comparação exata com a derivada publicada |
| `gui/native-observations.md`, scripts de jornadas, logs nativos e fontes do teste desktop | resultado/material | Inspeção das jornadas e da correlação de ações, artefatos, processo e teclado; não nova interação GUI |
| `threat-controls.md`, `dependencies.json`, `license-files.json`, `native-boundary-inventory.json`, `dependency-review.md` | material/resultado | Confronto com controles e contagem do inventário; não revisão transitiva completa ou conferência de todas as licenças/advisories |
| `visual/review-r1.md` | resultado de especialista | Limite conhecido da revisão visual parcial; não foi convertido em prova de interação |

## Resultados por AC

| AC | Método executado e resultado | Estado e limite |
|---|---|---|
| AC-01 | Comparação do mapa com as sete condições P recuperadas, as treze condições Q e o ADR. Todas estão identificadas com condição/oráculo, adoção ou aplicabilidade, inputs/método, resultado e estado; P04 conserva Q12 e P07 conserva Q11. As falhas não foram transformadas em inaplicabilidade. Matriz derivada confirma cinco REQ e seis itens sem órfãos. | **APPROVED** para rastreabilidade do mapa observado. A aprovação do mapa não aprova suas cláusulas. Mudança do mapa exige inspeção sucessora. |
| AC-02 | Fontes de produção atuais conferem com a baseline dos checks registrados; lockfile, manifesto e toolchain conferem. Build/check/fmt/clippy/workspace tests têm saídas preservadas de sucesso. Reexecutei testes de runtime/host/engine/UI locked/offline, exit 0. Grants negados não enviam CALL; cancelamento do host e Engine observa desaparecimento do PID; Engine cancelado/obsoleto não aprova; histórico e identidade permanecem. | **APPROVED** no envelope de fixtures locais, filhos diretos e produção estável observada. A edição posterior do teste desktop não faz parte da nova execução focada; seu build/oráculo final precisa do handoff. Não demonstra sandbox, contenção de descendentes ou operação sob I/O ilimitado. |
| AC-03 | Inspeção do teste nativo e scripts/logs preservados confirma execução correta, verificação incorreta, invalidação, processos supervisionados, fechamento e Tab/Shift+Tab. Wayland tem protocolo e artefatos de sucesso/mudança/cancelamento; X11 tem seis testes anteriores e repetição focal com Shift real. A extensão atual de falha do produtor e captura rolada ainda está em trânsito; diagnósticos anteriores terminaram 101 após as medições. | **INCONCLUSIVE** para o conjunto final. Falta conferir o handoff atual do desktop, as jornadas sucessoras, seus bindings e o resultado visual final. Capturas ou diferença genérica de pixels isoladamente não estabelecem o estado semântico. Não reoperei GUI. |
| AC-04 | Recompus amostras backend, RSS e três históricos; os limites correspondentes passam. Recompus as seis células de cada backend: seis Wayland e quatro X11 passam. Em X11 150%/900×700 resposta máxima 120,546069 ms; em 200%/900×700 resposta 179,151755 ms e frame 153,690749 ms. Limites são 120/125 ms. | **REJECTED**. Os três excessos em duas células permanecem; testes da matriz terminarem 0 não aprova o orçamento. Diagnósticos de timer/perfil/ROI não substituem a matriz nem alteram limites. |
| AC-05 | Revisão independente por cláusula abaixo, matriz estrutural exit 0 e freshness antes da integração exit 1 por cinco ACs ainda sem observação registrada. Há falha obrigatória Q08, lacuna Q10 e revisão visual/final pendente. | **REJECTED**: o esperado de todas as cláusulas obrigatórias aprovadas/inaplicáveis não se cumpre. Integração e checks finais ainda cabem ao escritor; mesmo um futuro exit 0 estrutural não remove falha de produto. |

## Resultados por cláusula P

| Cláusula | Método/oráculo e observação | Estado/limites |
|---|---|---|
| P01 | Cargo preservado, comparação de fontes, testes focados, cobertura recomposta e matrizes contra o ADR; teclado/jornadas inspecionados. | **REJECTED** por Q08; Q05/Q06 ainda inconclusivos. Nenhum suporte adicional ao Linux/ambiente identificado. |
| P02 | ADR e ameaça → controle → teste confrontados com implementação e resultados; inventário resolvido conferido por contagem. | **INCONCLUSIVE** por Q10. Riscos excluídos têm envelope explícito; não há autorização tácita para plugins hostis ou distribuição. |
| P03 | Host real testado: echo correlacionado, grants/capability, incompatibilidade, frame inválido/maior, resposta errada, timeout/crash, cancelamento e recuperação. Inspeção do fixture que sai 21 se receber CALL proibido e do cleanup. | **APPROVED** para ASCII 1.0/Unix socket e fixtures confiáveis. Socket/diretório são removidos no Drop; o teste explicitamente faz Drop após o recolhimento do filho. Não é SDK geral, sandbox nem compatibilidade de protocolo futuro. |
| P04 | ADR D2, spec de persistência, Engine/Controller, UI, README e teste de Engine reiniciado vazio. Histórico de tarefa/evidência é descrito como memória; recentes são metadados separados. | **APPROVED** para adiamento adotado e honestidade atual. Implementação durável permanece fora do F0 e UNVERIFIED; a cláusula inteira não foi marcada inaplicável. |
| P05 | Engine e consumidor reais revistos e testados: sem evidência não aprova; snapshot/critério/oráculo alterado invalida; observações anteriores e rejeição contraditória permanecem. Inspeção dos bindings atuais do F0. | **INCONCLUSIVE** para o gate composto: controles do Engine passam, mas evidência completa por cláusula e integração final do F0 faltam. Não há transferência de aprovação do Engine ao marco. |
| P06 | Comparação de sucessões no ADR, autoridades atuais e política de versões; arquivos anteriores e negativos desta execução permanecem; ausência de publicação explícita. O adendo de 2026-12-01 em decisões abertas explicita o F0 aberto e as duas células X11 falhas. | **INCONCLUSIVE** por Q10 e gates documentais finais. Não foi auditada uma distribuição/ZIP nem reaceita evidência histórica removida. |
| P07 | D3, contratos atuais e limites conferidos; motores completos, agentes reais, SDK/distribuição e plataformas adicionais continuam adiados, com reavaliação quando ampliados. | **APPROVED** para a exclusão adotada e preservação dos contratos limitados Q11. Não aprova as capacidades futuras. |

## Resultados por cláusula Q

| Cláusula | Método e observação | Estado/limites |
|---|---|---|
| Q01 | Toolchain/log Cargo identificam 1.99.1, alvo Linux; manifesto/lockfile/profiling preservados, checks registrados e testes focados atuais passam. Features e diferenças instrumentais estão delimitadas. | **APPROVED** no perfil/alvo observados; não valida 1.99.0, builds bit a bit, atualização candidata ou o teste desktop final ainda em edição. |
| Q02 | Leitura de asserts/fixtures e execução real dos casos críticos de estado, protocolo, identidade, negativos, cancelamento e preservação; UI usa worker serializado com geração. | **APPROVED** para controles backend e testes de estado atuais; a aceitação nativa integral continua em AC-03/Q05/Q06. Ausência de agente real/produção hostil é exclusão adotada. |
| Q03 | Soma independente do export por arquivo: 5318/7156 linhas; tabela por sete componentes confere. Diff e LCOV dão 45 linhas adicionadas, 35 executáveis e todas as 35 executadas, dez sem mapeamento. Só instrumentos/testes mudaram; produção alterada tem denominador zero. | **APPROVED** para medição e transparência. Percentual de produção alterada é **NOT APPLICABLE**, não 100%. 74,3153% global não é meta adotada; UI domina a lacuna e jornadas nativas não compõem esse corpus LLVM. Filhos mortos podem perder perfis. |
| Q04 | Defeito do harness reproduzido no log anterior: expectativa inglesa `Success` falha; fonte anterior e diff preservados. Novo harness valida estado, identidade, conteúdo produzido e oráculo, passando no corpus. Falhas do teclado/coletor e candidatos são mantidas. | **APPROVED** para as correções instrumentais observadas; não houve correção de produção nesta baseline. O desktop em edição ainda exige sua sucessão própria. |
| Q05 | Inspeção do mapeamento frontend/backend, workers, mensagens de erro/cancelamento e verificação explícita; testes de UI passam; jornada e teclado nativos têm registros. | **INCONCLUSIVE**: parecer visual parcial e handoff nativo atual pendentes. Não se infere sucesso semântico apenas de mudança de pixels. |
| Q06 | Matriz de geometria/escala conferida e capturas nativas identificadas; parecer visual parcial disponível. | **INCONCLUSIVE**: suplemento visual e contraste não foram julgados neste contexto; sem alegação de WCAG completa, tecnologia assistiva ou sessão primária. |
| Q07 | Runtime só termina após try_wait observar saída; Host/Engine cancelam e recolhem filho. Barreiras de prontidão e `/proc` comprovam trabalho real. Geração/ordem/estado rejeitam eventos antigos; Desktop serializa worker e espera término ao fechar. | **APPROVED** no limite de filhos diretos e I/O cooperante. Não há prazo total para FS/reap nem garantia de descendentes. Cleanup de Drop do runtime/host é best effort; não é prova de recuperação após falha de SO. |
| Q08 | Reposição independente de três warmups/20 medidas por célula, frames correlacionados, RSS amostrado e três janelas ≥10 s por célula. Limites não alterados. | **REJECTED** pelas duas células X11. Zero CPU significa zero delta na resolução de ticks observada. Retorno do cliente não mede scanout. |
| Q09 | Ameaças/grants/efeitos negados confrontados com fixtures independentes: CALL não enviado, marcadores de efeito ausentes antes de launch recusado, sentinela preservada, cancelamento recolhe filho. | **APPROVED** para controles declarados e fixtures confiáveis. API denial não demonstra isolamento de SO e não foi apresentado como tal. |
| Q10 | Recontados 213 pacotes, 16 próprios, expressão de licença em 213 e arquivos locais listados para 199; 14 sem texto localizado nessa coleta. Inventário de fronteiras nativas e exceção ttf-parser identificados. | **UNVERIFIED** para a revisão transitiva exigida. Não executei scanner, não adquiri base, nem confirmei as fontes upstream específicas ainda pendentes. Exceção ttf-parser existente não é nova aprovação mensal; notice ausente não demonstra ausência de direitos. |
| Q11 | Host/protocolo/consumidores e fixtures revistos e testados; versão 1.0 estrita no transporte, limite de frame/token, admissão única por `&mut Host`, shutdown fecha admissão, novo host tem socket novo e grants explícitos. | **APPROVED** no contrato limitado. O tipo ProtocolVersion de compatibilidade geral não amplia a negociação exata 1.0 adotada pelo transporte. Não garante zero redesign. |
| Q12 | Fontes/UI/README dizem memória e atualização explícita; Engine novo sem observações não aprova. Recentes não restauram aceite nem são apresentados como histórico durável de tarefas. | **APPROVED** para honestidade atual; não é aprovação da persistência futura nem ensaio de power loss. |
| Q13 | Brutos, observações negativas, fontes anteriores, comandos e manifestos existem; derivadas principais recompostas. Freshness atual da etapa 8 não está pronto; desktop e visual ainda têm inputs em trânsito. | **INCONCLUSIVE** até integração e revisão limitada dos inputs finais. Estrutura e hashes não atestam adequação do oráculo nem aprovam produto. |

## Derivadas recompostas e o que foi só inspecionado

Recompus diretamente, por `verification/recompose.py`:

- Os 20 registros backend e seus máximos: execução 10,231699 ms, verificação
  2,827535 ms, cancelamento runtime 0,081650 ms e cancelamento Engine 2,063913 ms.
  O código mostra três warmups anteriores, não impressos no CSV.
- RSS de `/usr/bin/time`: backend 5996 KiB; históricos 34672/33708/33328 KiB.
  Os três brutos registram duas observações, recusa antes de novo launch e
  payload anterior acumulado de 63869984 bytes. A reserva máxima do pós-capture
  e o limite lógico de 128 MiB foram conferidos em código e teste de efeito negado.
- Soma por arquivo/componente LLVM e interseção diff/LCOV do exemplo alterado.
  Não reconstruí perfis LLVM nem executei nova cobertura.
- Os 120 registros medidos Wayland e 120 X11, seus máximos, correlação de PID,
  dimensões/escala e timestamps com frames, picos nas amostras RSS e CPU das 36
  janelas a partir de ticks/Hz/tempo de parede. Não refiz benchmarks.
- O resumo sucessor Wayland por execução do método revisado; a saída própria é
  idêntica a `summary-revised.json`.
- Contagens de pacotes/declarações/notices no inventário. Isso não recompõe o
  Cargo metadata original ou estabelece a correção de cada termo de licença.

Foram somente inspecionados os comandos/saídas antigos de workspace
build/fmt/check/clippy, a geração original de cobertura e os diagnósticos gráficos;
os controles selecionados receberam execução independente nova. Jornadas nativas
foram examinadas por suas fontes, logs e artefatos, sem nova GUI; a decisão visual
pertence ao revisor visual. Não se atribui aprovação a um resumo de diagnóstico.

## Identidade, captura e limites observados

Nos 129 inputs do backend, a diferença entre início e resumo é apenas
`ox-ui/examples/f0_measure.rs`; frente à fonte atual, apenas `ox-app/tests/desktop.rs`
diverge do resumo. Os 178 inputs originais do cliente, inclusive assets e fontes
registry exatas do winit declaradas no manifesto, também diferem hoje somente
nesse teste. Isso permite reusar observações backend sem reexecutar métricas.

O app congelado `frozen-596420/ox` e o coletor do manifesto
`x11-sampler-desktop-artifact.json` conservam seus vínculos de bytes. O caminho
mutável de app em `client/artifact.json` foi recompilado depois e já não contém
os mesmos bytes; deve ser vinculado ao app congelado ao registrar a evidência
das matrizes, em vez de apresentar o caminho antigo como atual. Os seis samples
Wayland identificam a mesma identidade de app preservada no congelamento.

O timer fica em cópia instrumental e mede de antes do desenho da interface até
o retorno de present, sem incluir layout anterior ou scanout físico. Resposta
inclui injeção, captura e polling. X11 usa mouse no toggle; Wayland usa Ctrl+B na
mesma mudança de barra lateral; resultados são separados por backend. RSS é
amostrado e não garante capturar um pico entre amostras. A sessão é nested/headless.

A coordenação informou que alguns launchers Python evoluíram entre lotes sem
snapshot da revisão inteira. Os brutos, comandos, app/teste por lote e diffs
instrumentais preservados sustentam as observações delimitadas; não se estabelece
replay byte idêntico do launcher antigo nem se deve vincular retroativamente seu
arquivo atual a todos os lotes. Este limite continua em Q13 e na retomada nativa.

O primeiro resumo Wayland omitia duas linhas partidas de timer na inicialização
de 150%/640×480. A recomposição própria primeiro interrompeu por registro parcial;
as duas linhas foram então explicitamente identificadas. O resumo revisado
registra ambas, localiza frame válido posterior ainda antes do primeiro warmup,
e conserva frames válidos nos vinte intervalos medidos. O reparo melhora a
honestidade da captura sem mudar os máximos e sem apagar o resumo anterior.

## Comandos independentes e exits

| Comando | Exit | Resultado |
|---|---:|---|
| `CARGO_HOME=/home/rodrigo/Projetos/ox/.cache/ox/cargo-home cargo test -p ox-agent -p ox-plugin -p ox-verification -p ox-ui --lib --tests --locked --offline` em `application/` | 0 | `focused-controls.log`; testes reais de runtime, host, verificação, UI e helpers. Um helper da UI fica ignorado no pai e é executado por subprocessos do próprio teste; não é cenário GUI aceito por skip. |
| `python3 .../verification/recompose.py` | 0 | `recomposition.json`, `recomposition-run.log`; asserts sobre derivadas e fontes. A primeira tentativa interrompida antes de produzir relatório foi corrigida para registrar os marcadores parciais. |
| `python3 .../gui/summarize-wayland.py .../gui/matrix-3650a321` | 0 | `wayland-summary-recomputed.json`, idêntico ao resumo sucessor. |
| `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix` | 0 | `matrix.log`; inspecionado antes: rota `--task` não enumera outras tasks/specs. |
| `python3 sdd/tools/sddtask.py evidence --root . --task FECHAMENTO-F0-20261201 --check --require-all` antes da integração | 1 | `evidence-before-integration.log`: cinco ACs sem observação. Não é falha descoberta de implementação; registra que a etapa 8 ainda não foi integrada. |

## Retomada necessária

1. Conservar os dois excedentes X11 e resolver o desempenho dentro do envelope,
   ou obter decisão explícita própria antes de qualquer mudança contratual.
2. Concluir Q10 com fontes e disposições suficientes para o conjunto resolvido;
   manter as lacunas, exceções e direitos distinguidos.
3. Entregar teste/coletor desktop final, provas nativas sucessoras e parecer visual
   final; reexaminar somente AC-03/Q05/Q06 e bindings dependentes.
4. Integrar o mapa, este parecer e os estados em spec/projeto/registro. O sucessor
   documental de decisões abertas já foi observado e preserva as afirmações
   anteriores como históricas. Executar novamente os gates focados após a integração.

Nenhum defeito material adicional de produção foi demonstrado nesta revisão.
As lacunas acima impedem fechar F0 com os inputs atuais.
