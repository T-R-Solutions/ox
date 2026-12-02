# Parecer técnico independente — F0, r2

Sucessor limitado do [parecer r1](review-r1.md), observado em 2026-12-01.
Preserva r1, critérios e evidências anteriores. Não houve Cargo, GUI, benchmark
ou nova cobertura nesta rodada. Não altera implementação, entradas do gate ou
registro. Skills e limites de acesso de r1 permanecem.

**Resultado atual:** a extensão do teste desktop e suas capturas são adequadas
para observar os estados adicionais; a revisão visual final aprova seu recorte
Claro. AC-03 ainda é **INCONCLUSIVE**, porque os lotes de jornadas anteriores não
registraram os bytes do app e companions antes/depois da execução. A coordenação
decidiu repetir as jornadas com esses vínculos, preservando os lotes anteriores.
Não se atribui retroativamente ao lote antigo o hash atual dos executáveis.
AC-04/AC-05 continuam **REJECTED** pelos excedentes da matriz X11 e pelas condições
obrigatórias ainda abertas. O diagnóstico interno observado nesta rodada não
substitui a matriz e não fecha o desempenho.

## Inputs afetados e papéis para a integração

Todos os caminhos abaixo, exceto fontes e executáveis indicados expressamente,
são relativos a `sdd/tasks/FECHAMENTO-F0-20261201/`.

| Input exato | Papel | Dependências/uso nesta rodada |
|---|---|---|
| `verification/review-r1.md`, `exec/sources-before.json`, `exec/sources-summary.json` | resultado/configuração | Predecessor e bases para comparar a fonte atual, sem repetir controles ou métricas |
| `application/crates/ox-app/tests/desktop.rs` | material/oráculo instrumental | Código atual de coleta, navegação, assertivas de domínio, processos e cenários novos |
| `client/desktop.before.rs`, `client/desktop.observed-top.after.diff` | material/configuração | Comparação com o teste preservado antes das extensões |
| `client/draw-visual-final-bindings.json`, `client/draw-visual-report.md` | configuração/resultado | Identidade de fonte/teste e separação visual/diagnóstico |
| `application/target/debug/deps/desktop-c64b02931dbbe2e6` | oráculo/configuração | Bytes atuais conferidos com o teste original final declarado; não executado por este verificador em r2 |
| `client/desktop-observed-top-fmt.log`, `desktop-observed-top-clippy.log` e build/no-run referido em `draw-visual-report.md` | resultado | Inspeção dos checks do instrumento; sem nova execução Cargo |
| `gui/x11-local_task_rendered_flow-9407f7ac.log` | resultado | Jornada de sucesso/invalidação/rejeição/falha do produtor e encerramento |
| `gui/x11-cancel_verification_observes_oracle_exit_in_ui-4a4e46af.log` | resultado | Responsividade com oráculo vivo, cancelamento, segunda execução e fechamento |
| `gui/x11-native-details/manifest.json` e seus cinco PNGs `approved.png`, `stale.png`, `rejected.png`, `failed.png`, `cancelled.png` | resultado | Conteúdo apresentado e identidades; conferência de bytes e pixels com PPMs exatos indicados no manifesto |
| `gui/x11-visual-run-08eada15/x11-visual/summary.json` e `raw.log` das seis células nomeadas nele | resultado | Recontagem das seis execuções visual-only, sem métricas de orçamento |
| `gui/wayland-f735e5d1/wayland-app.log` e PNGs `wayland-{approved,stale,rejected,cancelled,failed-process}-evidence.png`, `wayland-invalid-path.png` | resultado | Protocolo de teclado/títulos e leitura direta dos estados apresentados |
| `gui/ox-f0-wayland-journey-final.py`, `ox-f0-mutter-probe-final.py`, `wayland-journey-evidence.patch`, `native-observations.md`, `final-script-bindings.json` | material/configuração/resultado | Método, ações e limites de reprodução; conferir o arquivo atual não retrovincula todas as revisões históricas |
| `visual/review-r2.md`, `visual/contraste.json`, `visual/packet-r2/manifest.json`, `visual/manifest-supplement-3.json` | resultado/oráculo/configuração | Parecer visual independente e fontes das amostras de contraste |
| `client/draw-renderer.diff`, `draw-storage.diff`, `draw-record.diff`, `draw-log-after-total.diff`, `draw-complete-src-lib.rs.diff`, `draw-complete-window-compositor.rs.diff` | material/oráculo instrumental | Revisão da fronteira real dos cronômetros e categorias aninhadas |
| Oito fontes exatas em `draw_sources` de `client/draw-visual-final-bindings.json` sob `/tmp/ox-f0-draw-20261201-1690k7sm/` | material/configuração | Bytes da cópia instrumental conferidos; leitura localizada do total winit antes de drenagem/log |
| `gui/x11-breakdown-run-22f93aa0/x11-diagnostic/{inputs.json,summary.json,draw-breakdown.json}` e `x11-2-900x700/{raw.log,app-stderr.log,summary.json}` | resultado/configuração | Reposição independente das vinte correlações e estatísticas do diagnóstico |
| `verification/r2-observations.json`, `desktop-r2-from-baseline.diff`, `r2-contrast-draw-recomposition.json` | resultado | Resultados próprios desta revisão; não são entradas de implementação ou gate alteradas pelo verificador |

Também foram conferidos os três caminhos exatos `source`, `test_binary` e
`app_binary` do objeto `visual_artifact` no manifesto final. Correspondem aos
bytes declarados. Não houve enumeração de outras áreas temporárias.

## Revisão de fontes e assertivas

A comparação atual com as 129 entradas da baseline identifica somente
`ox-app/tests/desktop.rs` e `ox-ui/examples/f0_measure.rs` alterados desde o início;
em relação ao corpus backend já observado, somente o teste desktop mudou.
Manifesto, toolchain, lockfile, perfis e produção permanecem iguais. A fonte
desktop e o binário original final conferem com o manifesto final. Não é
necessário repetir os controles backend, a cobertura ou seus benchmarks por
essas alterações apenas instrumentais.

As assertivas anteriores sobre conteúdo `request + result=42`, sentinela,
oráculo realmente vivo, desaparecimento do PID após cancelar/fechar e saída
limpa da aplicação permanecem. O novo caso da tarefa verifica uma nova request,
identidade de tentativa 2, ausência de result e ausência de produtor vivo. O
código não inventa um waitstatus 17 do produtor: esse valor é observado no
painel renderizado e rotulado como oráculo gráfico. A captura X11 `failed.png`
mostra a mesma identidade de tentativa 2 e a mensagem “falhou (código de saída
17); encerramento observado”, com estado não verificado e próximo passo.

O teste rolado agora envia PageUp até duas comparações iguais da ROI de conteúdo,
com limite de vinte entradas. PageDown precisa gerar alguma mudança real nessa
ROI e as capturas são feitas fora da medição. Nos dois logs finais houve retorno
à estabilidade em 4–5 entradas após rolar; todas as cinco comparações com a
imagem inicial continuam `false`, explicitamente preservadas como diagnóstico.

Esse procedimento é adequado para estabilizar uma captura suplementar e permitir
que a jornada continue pelos controles ancorados em navegação/foco. **Não é uma
prova autônoma de offset zero ou de igualdade do estado anterior:** PageUp
ignorado também pode produzir duas imagens estáveis; a ROI exclui parte da
janela e pixel diferente não determina sua causa. A interpretação válida é
estabilidade observada após entradas PageUp, corroborada pelas capturas. Não
reduz um oráculo de domínio ou um limite de desempenho; o contrato não exigia
igualdade integral dessas capturas suplementares. Não se deve promover
`observed_top=true` do marcador a uma garantia geral de restauração exata.

## Jornadas e capturas observadas

Recompus os dois logs X11: cada um contém um teste aprovado, zero falhas e exit 0.
O primeiro exercita agora a falha do produtor; o segundo confirma que o oráculo
continua vivo durante a mudança de UI, desaparece após cancelar e também após
fechar com nova verificação ativa. Estas últimas afirmações vêm das assertivas
e execução de processo registradas, não das imagens.

Li diretamente os cinco painéis X11 e conferi os cinco PNGs contra seus hashes
registrados e os pixels RGB dos PPMs originais exatos indicados no manifesto:

- Aprovação: critério da tentativa 1, referência run:1, oráculo/inputs e conteúdo
  produzido `result=42` visíveis.
- Invalidação: o mesmo critério fica não verificado, preservando a execução 1
  como histórico; o histórico não recolore o estado atual como aprovado.
- Rejeição: run:2 e código 17 do oráculo, com conteúdo alterado, preservando run:1.
- Falha do produtor: tentativa 2, saída 17, nenhum resultado e estado não verificado.
- Cancelamento da verificação: Inconclusivo, observação “cancelada”, sem aprovação.

Na jornada Wayland final, o protocolo mostra Tab físico, Shift com máscara ativa,
Tab e liberação da máscara, além de Space/keycode 57 imediatamente antes do título
Preferências. A seguir aparece a volta à Central e a abertura da fixture. As
capturas diretas mostram erro de caminho com orientação de recuperação e, depois,
critério da tentativa 1 aprovado/run:1, invalidação, rejeição/run:2, tentativa 2
cancelada sem resultado e tentativa 3 falhada com saída 17 sem resultado. A
ausência de aprovação após cancelamento está explícita. Causalidade de entrada e
limpeza dependem também do protocolo/script e dos checks de processo já revistos.

Os seis brutos da coleta X11 visual-only registram um teste/exit 0 por célula e
mudança de conteúdo por PageDown; o resumo lista cinco capturas por célula. Essa
rodada só acrescenta observação visual/rolagem. Não mediu vinte respostas, frame,
RSS ou três janelas CPU e não altera AC-04.

Permanece uma limitação de proveniência: os lotes de jornada anteriores não têm
vínculos pré/pós do app/companions. Os arquivos atuais dos seis scripts nomeados
em `final-script-bindings.json` conferem, mas isso não identifica todas as revisões
executadas anteriormente. Os lotes anteriores permanecem observações úteis,
sem alegação de replay byte idêntico. A nova execução vinculada decidida pela
coordenação é a retomada de AC-03; ela ainda não foi recebida neste parecer.

## Revisão visual e contraste

O revisor visual independente publicou APPROVED no recorte Claro das 82 capturas
atuais e duas referências históricas. A contribuição cobre apresentação dos
estados, composição, foco visível, recuperação de conteúdo e contraste amostrado.
Não converte imagens em prova de teclado, processo, assistive technology ou WCAG
integral. Seus limites de chrome pequeno e contornos secundários permanecem.

Recompus, por leitura dos PNGs originais mapeados em
`manifest-supplement-3.json`, as dezesseis amostras de `contraste.json`: em nove
imagens, os pixels de primeiro plano/fundo nas coordenadas declaradas conferem;
a fórmula sRGB/luminância reproduz todas as razões dentro do arredondamento
publicado. As dezesseis satisfazem seus alvos de 4,5:1 para texto e 3:1 para
input/foco. Essa confirmação matemática não amplia a amostragem nem transforma
os segmentos secundários abaixo de 3:1 em aprovação integral de todos os contornos.

## Diagnóstico Renderer::draw

A revisão dos diffs e das oito fontes vinculadas confirma blocos reais de
setup/clear/clip/quads/primitives/images/text/trim, contador zero para categoria
vazia, remoção de registro draw antigo ao iniciar o compositor e indicação
`draw_called` quando aplicável. O total winit é lido antes de drenar o registro
final e emitir logs. Instants/contadores e a transferência interna draw→compositor
ainda integram os intervalos observados, conforme limite já declarado.

Recompus diretamente de `raw.log` e `app-stderr.log` vinte respostas medidas:
selecionei o maior frame correlacionado por PID/intervalo e reuni draw, parent e
segments pelo mesmo PID/janela/timestamp. Todos os vinte registros derivados e
todas as medianas/máximos são idênticos a `draw-breakdown.json`.

Medianas: resposta 168,544325 ms; total winit 144,503998 ms; Renderer::draw
143,793002 ms; quads 119,793570 ms; texto 21,578986 ms; buffer 0,013775 ms;
hook 0,010975 ms; present 0,042830 ms. Quads têm mediana de 544 chamadas, máximo
580; primitivas têm zero chamadas. O máximo de resposta é 198,785967 ms e de
frame 168,530524 ms. O custo observado concentra-se nas chamadas de quads nesta
cópia/corpus. Isso localiza uma hipótese de trabalho; não demonstra sozinho que
uma alteração de damage terá equivalência funcional ou benefício causal.

Pais/filhos são aninhados e não se somam. `other` e `bookkeeping_other` são
resíduos derivados com saturating_sub, não categorias medidas autonomamente.
Este lote é diagnóstico em 200%/900×700 e não recebe aprovação de orçamento.
Nenhum candidato de união de damage ou perfil foi examinado/aceito nesta r2.

## Estados atuais e próximos inputs

| AC/cláusula afetada | Estado nesta r2 | Resultado/limite |
|---|---|---|
| AC-01 | APPROVED preservado | Nenhuma mudança de critério; mapa/rastreabilidade seguem a observação r1 até integração final |
| AC-02 | APPROVED preservado | Produção e contratos estáveis; extensões do instrumento compiladas pelos checks preservados e testes finais têm saída 0 |
| AC-03 | **INCONCLUSIVE** | Estados adicionais e teclado observados; aguarda repetição das jornadas com app/companions/scripts vinculados antes/depois |
| AC-04 / P01 / Q08 | **REJECTED preservado** | Matriz X11 obrigatória ainda falha; breakdown diagnóstico não é uma matriz sucessora ou correção integrada |
| AC-05 | **REJECTED preservado** | Q08 e demais condições abertas impedem a condição de todas as cláusulas aceitas |
| Q05/Q06 — contribuição visual | **APPROVED** no recorte do parecer visual r2 | Insuficiências visuais r1 resolvidas; contraste amostrado recomposto. Não aprova interação/processos por fotografia |
| Q05/Q06 — conjunto técnico composto | **INCONCLUSIVE** até a observação sucessora de AC-03 | Não promover a contribuição visual limitada a um veredito irrestrito de interação/proveniência |
| Q04 / Q07 | APPROVED preservado, com extensão observada | Oráculos de domínio/processos não relaxados; rotina de captura possui os limites explicitados acima |
| Q10 | UNVERIFIED preservado | Esta rodada não examinou disposição transitiva de dependências |
| Q13 / P05 / P06 | INCONCLUSIVE preservado | Provisão dos vínculos finais e integração do registro ainda pendentes; negativos anteriores conservados |

Os demais vereditos de r1 permanecem, sem nova observação desnecessária. Futuro
parecer deve receber apenas: caminhos dos lotes nativos vinculados pré/pós,
eventual candidato e sua comparação adequada (se autorizado), resultado final de
desempenho e os documentos/entradas de gate efetivamente alterados na integração.
Nenhuma revisão aqui autoriza integrar um candidato ou mudar limites adotados.
