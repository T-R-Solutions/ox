# Collector X11 e diagnóstico de modificadores — 2026-12-01

Preparação concluída, sem execução GUI por este implementador. A raiz opera o compositor privado, autoriza a janela de execução exclusiva e observa os resultados reais. Este documento não atribui aprovação às seis células.

## Callback e artefatos estáveis

Importar `sdd/tasks/FECHAMENTO-F0-20261201/runner_x11.py`; callable `run_matrix(directory, x11_env, resolution)` cria exclusivamente um novo `directory/x11-matrix/`, executa as seis células sequenciais e retorna o mesmo objeto gravado em `summary.json`. Não cria compositor. `x11_env` contém o ambiente Xwayland privado do chamador; resolução solicitada é registrada, e a resolução real do root X11 é capturada pelo teste.

O teste adicional `f0_x11_measurement_cell` existe somente na cópia instrumental de `ox-app/tests/desktop.rs`. Binário: `/tmp/ox-f0-client-20261201-nflmesyc/application/target/debug/deps/desktop-175ecdcdad3c22c3`, SHA-256 `500a03e3cda8e87036880f55e308e96f53eef59234160e87550fd9ac96049ee8`.

O aplicativo é lançado explicitamente por `OX_F0_BINARY=/tmp/ox-f0-client-20261201-nflmesyc/frozen-596420/ox`, SHA-256 `596420a3776f7ac41651ddb8bfab9328a51f989b98d16a773da04d51788f8d1e`. Esta cópia congelada foi preservada pela raiz com fixtures vizinhas. A compilação de teste Cargo também recompilou o binário mutável `application/target/debug/ox` do clone para hash `3ff3a712…`; essa variante não é o aplicativo da matriz. A divergência foi comunicada antes da execução. O callback confere os hashes do teste e do aplicativo congelado antes de começar.

Bindings finais deste lote: `x11-modifier-desktop-artifact.json`, `modifier-bindings.json` e `sources-modifier-current.json`. Os manifestos instrumentais e backend anteriores permanecem intactos. Diffs e snapshots `x11-collector*`, `x11-modifier-collector*` e `desktop.modifier.after.diff` preservam as duas preparações e a revisão do driver. O app frozen e suas dependências não foram reescritos por este lote.

## Método de medição

Escalas 1/1,5/2 × tamanhos lógicos 640×480/900×700. O teste exige a geometria física correspondente e registra tamanho real/root, PID, janela, período de amostragem e CLK_TCK. Abertura do projeto usa teclas e recuperação manual existente, sem coordenadas dependentes de escala. O ponteiro é colocado fora do cliente e a posição externa é observada antes do corpus.

Cada célula produz 23 entradas Ctrl+B: três warmups, vinte medidas. Ctrl é pressionado e sua máscara X observada **antes** do timer; a janela inteira é capturada como baseline; o tempo cobre tecla B até pixels alterados por GetImage, com sleeps de 2 ms entre polls. Ctrl permanece pressionado até a observação e é liberado inclusive em erro. O custo do comando XTEST e da captura/leitura faz parte da resposta observada; 2 ms é o sleep pedido, não uma garantia de resolução temporal total. Cada amostra registra `OX_F0_X11_RESPONSE` com fase, índice, tempo e timestamps UNIX de ação/mudança.

O stderr do aplicativo conserva os frames `OX_F0_CLIENT_FRAME`. O resumo associa frames ao mesmo PID entre a ação e a mudança observada, com tolerância explícita de 2 ms após a captura, e usa o maior tempo dos candidatos por entrada medida. Ausência de correlação deixa o check falso. Todos os frames continuam no log, incluindo aquecimento, outros estados e erros.

Uma thread RAII amostra VmRSS a cada sleep de 50 ms; o resumo conserva contagem, pico e maior intervalo real entre amostras. O sampler termina/junta também no retorno de erro ou unwind do teste. Após estabilização, são medidas três janelas separadas de dez segundos, usando utime+stime de `/proc/<pid>/stat` e `getconf CLK_TCK`; os logs expõem ticks, tempos e porcentagem de um núcleo. Encerramento usa WM_DELETE_WINDOW e exige exit bem-sucedido. A sentinela do workspace continua intacta.

Logs brutos e resumos ficam separados por célula. Um timeout externo termina somente o grupo de processos recém-criado do teste. Capturas PPM completas permanecem em diretórios próprios de `/tmp`; o callback gera PNG RGB lossless e registra caminhos, tamanhos e SHA-256 dos dois formatos. Assim os logs versionáveis ficam abaixo de 1 MiB e as imagens PNG são entregues sem perda dos pixels. O resumo guarda checks separados para comando, contagem, resposta ≤120 ms, cliente ≤125 ms, RSS ≤64 MiB, CPU ≤5%, geometria e captura completa. Não há descarte de amostras medidas nem truncamento de log.

## Falha real de Shift+Tab e ajuste do driver original

A raiz observou exit 101 no teste original: File→Tab→View→Shift+Tab avançou visualmente a Tools. A observação anterior, imagens e hash do bruto de 41,6 MB permanecem sob custódia de `gui/x11-shift-tab-failed-summary.log` e dos caminhos ali identificados. Os dumps de arrays foram substituídos por asserts booleanos; o oráculo de reversão exata dos pixels não foi relaxado.

Hipótese: a entrega/processamento da combinação com soltura imediata do modificador pode não acompanhar a intenção do driver. **Não há causa comprovada por inspeção.** Winit atualiza modificadores a partir do estado do evento X, e iced_winit consulta os modificadores no processamento; isso impede concluir a corrida apenas pela sequência de chamadas do driver.

O driver agora descobre o keycode pelo mapa real, deriva o slot/máscara pelo modifier mapping X11 e registra `OX_NATIVE_MODIFIER_MAP`. Após XTEST pressionar o modificador, observa a máscara efetiva via query_pointer e registra `OX_NATIVE_MODIFIER_HELD`; conserva o modificador até alteração renderizada, libera inclusive no caminho de erro e observa/loga a máscara após liberação (`OX_NATIVE_MODIFIER_RELEASED`). A rodada nativa da raiz é necessária para verificar máscara, foco e resultado, e para distinguir hipótese de causa. Este ajuste também é refletido no clone, enquanto o collector usa prehold fora da região medida.

Original atualizado: `application/target/debug/deps/desktop-c64b02931dbbe2e6`, SHA-256 `c585f9011686284c46bdcfa0715b4163f72c814f316d843a21b3e656fab3583c`. Source SHA-256 `7636dc5a5861987de14df168e1b13fc720edc397838acc9a85ae2412a6faf383`. As únicas fontes originais alteradas no conjunto da task continuam `ox-app/tests/desktop.rs` e `ox-ui/examples/f0_measure.rs`.

## Verificações executadas

- Clone: rustfmt do arquivo, Clippy do teste com `-D warnings` e `cargo test -p ox-app --test desktop --locked --offline --no-run`: exit 0, tanto na preparação quanto na revisão do modificador; logs `x11-*.log` e `x11-modifier-*.log`.
- Original: fmt check, Clippy do teste com `-D warnings`, compilação no-run e seleção padrão do teste: exit 0; logs `desktop-modifier-*.log`. Seleção padrão conserva seis ignorados; não constitui observação nativa.
- Não houve downloads, novas dependências, execução GUI autônoma nem mudanças adicionais de código de produto/dependência. Permanecem os limites de compositor aninhado, RSS amostrado e retorno do cliente sem scanout físico.

## Revisão vigente — ponte física, clique e correções após a primeira execução

As preparações Ctrl+B/modifier acima são anteriores e não constituem medidas aprovadas. O método vigente da matriz é **clique XTEST no controle da barra lateral**, centro lógico (28,24), multiplicado pela escala. O ponteiro é preposicionado, observado e estabilizado por 300 ms antes do timer. A captura cronometrada cobre uma faixa de conteúdo lateral e central entre y=160×escala e altura−80×escala: botão, chrome e hints ficam fora do oráculo. Além da primeira mudança observada, o teste exige que o conteúdo continue diferente após 120 ms de estabilização, fora do timer. A confirmação final usa assert booleano para impedir dumps gigantes dos pixels.

No driver original foi acrescentada a ponte opcional `OX_NATIVE_MODIFIER_SOCKET`: UnixStream envia `shift down\n`/`shift up\n` ou `control down\n`/`control up\n`, exige ACK exato `ok\n`, com read/write timeout de dois segundos. Sem a variável, conserva XTEST. A raiz observou que XTEST Shift não registrava a máscara efetiva; isso substitui a hipótese anterior de soltura curta como explicação suficiente. A rodada com modificador físico de Mutter e Tab XTEST passou: `gui/x11-shift-tab-mutter-bridge.log`, exit 0, 5,85 s; mostra máscara SHIFT durante hold e zero após release, com reversão dos pixels e Enter aprovados pelo teste. O implementador leu esse log, mas não operou a GUI.

Bindings originais posteriores à ponte: `sources-bridge-current.json` e `bridge-bindings.json`. Source desktop SHA-256 `3e3adaa7ed903363da7bf0ec9ef24e7266d55ce393f1b46460160627bebf496d`; binário do teste original SHA-256 `7baf22b76f4f3a15bd4a968038c27f4fbc0cd20f2dde728459ebf244f7a6519c`. Fmt, Clippy, compilação e seleção padrão originais: exit 0; seis ignorados na seleção padrão.

A primeira célula operada pela raiz terminou exit 101 após as três janelas CPU: o sampler leu `/proc/status` de processo já encerrando, sem VmRSS. Além disso, a montagem do resumo encontrou linha com bytes entrelaçados do stderr de dois processos, misturando `OX_F0_CLIENT_FRAME` e `OX_F0_X11_RSS`; a ausência de `rss_kib` causou KeyError. O bruto anterior permanece intacto em `gui/x11-run-caeabaad/x11-matrix/x11-1-640x480/raw.log`, SHA-256 `795865b2aedb0b69734be7e05187ce84cfc3a57978ca66c585bd10b36c9dcdda`. Essa execução não foi convertida em aprovação.

Correções vigentes, somente no teste do clone e runner:

- O sampler é parado/juntado **antes** de native_close, depois da sentinela e das três janelas CPU. Sua fronteira de medição termina explicitamente antes do encerramento; falha de leitura continua erro, nunca zero.
- O harness do clone redireciona o stderr do aplicativo diretamente a `OX_F0_X11_CLIENT_LOG` com Stdio/File. Não há wrapper. O callback fornece `app-stderr.log`; teste/RSS/CPU ficam em `raw.log`. Os dois brutos têm tamanho e SHA-256 próprios no resumo. PID e executável frozen permanecem os mesmos.
- Parser reconhece tokens exatos, valida campos obrigatórios e números finitos. `RSS_END` não é `RSS`. Registros inválidos são preservados como diagnósticos; rejeição torna o check de captura completa falso. Não há reparo por interpolação de bytes.
- Hashes do teste e aplicativo são conferidos antes da matriz e novamente por célula, após as medições.

Artefato final para rerun: `x11-sampler-desktop-artifact.json`; teste clone SHA-256 `32783776a5ff81150daea0864bc08ea59b73dc3792eccface18cdb3e41863a7b`, source SHA-256 `671e4cf113ff3a378991a23350ee6211e10a8ddecc405af4e42f234bbdc25882`. Aplicativo frozen continua `596420a3…`. Rustfmt do teste, Clippy e compilação finais: exit 0, logs `x11-sampler-*.log`. Um check anterior de fmt do clone inteiro falhou nas fontes instrumentais fora do teste; foi preservado em `x11-mouse-bounded-fmt.log`; o arquivo de teste final passou no check focado, e o produto original passou fmt global.

Checks do parser em `x11-parser-checks.log`: exit 0, incluindo exclusão exata de RSS_END e rejeição de campo ausente. Releitura do primeiro bruto em `x11-first-run-parser-diagnostics.json`: 726 RSS e 129 frames válidos, 23 respostas, três janelas CPU; uma linha entrelaçada gera duas rejeições explícitas. O exit 101 anterior permanece falha. Callback e binário corrigidos foram entregues à raiz; a matriz seguinte depende de sua observação real.
