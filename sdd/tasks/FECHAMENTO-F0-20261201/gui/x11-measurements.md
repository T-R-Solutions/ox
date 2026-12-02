# Matriz X11 via Xwayland

Mutter 51.1 headless e Xwayland 24.1.14 rootful em sessão descartável de 2400×1800 físicos. O binário é o mesmo da matriz Wayland, SHA-256 `596420a3776f7ac41651ddb8bfab9328a51f989b98d16a773da04d51788f8d1e`. O teste de coleta roda em binário separado e verifica o tamanho observado por X11 e a escala registrada pelo próprio cliente. As seis células executaram os comandos e produziram 20 amostras válidas após três aquecimentos. Duas excederam limites. [Contrato adotado](../contract-gui-decision-proposal.md) · [Entradas e identidade](x11-run-9c3f9f74/x11-matrix/inputs.json) · [Resumo bruto](x11-run-9c3f9f74/x11-matrix/summary.json)

| Escala | Cliente lógico | Cliente físico | Resposta máxima ms | Frame cliente máximo ms | RSS KiB | CPU ociosa em % de um núcleo | Limites |
|---|---:|---:|---:|---:|---:|---:|---|
| 100% | 640×480 | 640×480 | 37,950 | 31,790 | 29.116 | 0 / 0 / 0 | Atendidos |
| 100% | 900×700 | 900×700 | 63,307 | 54,932 | 30.924 | 0 / 0 / 0 | Atendidos |
| 150% | 640×480 | 960×720 | 65,713 | 56,111 | 31.368 | 0 / 0 / 0 | Atendidos |
| 150% | 900×700 | 1350×1050 | 120,546 | 100,742 | 35.080 | 0 / 0 / 0 | Resposta excedida |
| 200% | 640×480 | 1280×960 | 97,702 | 85,912 | 34.156 | 0 / 0 / 0 | Atendidos |
| 200% | 900×700 | 1800×1400 | 179,152 | 153,691 | 40.736 | 0 / 0 / 0 | Resposta e frame excedidos |

O clique no controle de navegação usa XTEST com ponteiro previamente posicionado. A amostra começa antes de pressionar e soltar o botão. O coletor espera alteração de pixels fora da região de hover e confirma que ela persiste após 120 ms. A espera de confirmação ocorre depois do tempo de resposta registrado. A amostragem de memória e os três intervalos de CPU de dez segundos usam `/proc/<pid>`. Cada pasta de célula contém `raw.log` com input, respostas, CPU e RSS, e `app-stderr.log` com os tempos internos do cliente. A correlação usa PID, tempos de parede e dimensões do frame. O máximo numérico conserva cada excedente sem arredondar o veredito.

```bash
python3 /tmp/ox-f0-mutter-probe.py --x11-matrix --resolution 2400x1800
```

O lançador retornou 1 devido aos dois excedentes. Na tentativa anterior o teste de coleta da primeira célula completou 23 amostras de latência e três intervalos de CPU, mas o sampler encontrou um status de processo em término sem VmRSS. Registros de stderr de dois processos também se entrelaçaram e o parser interrompeu a agregação. Na matriz desta página o sampler termina antes do fechamento da janela, o cliente e o test driver gravam arquivos separados e marcadores inválidos são registrados como falha. A correção afeta o instrumento. [Observação anterior preservada](x11-run-caeabaad/x11-matrix/x11-1-640x480/raw.log)

## Repetição diagnóstica com temporizador desligado

As duas células de 900×700 foram reexecutadas com o mesmo aplicativo e coletor congelados, mesma ação XTEST, mesma região de captura e `OX_F0_MEASURE=0`. O teste e o lançador terminaram com exit 0. O modo diagnóstico informa os limites por métrica e mantém frame cliente sem observação.

| Escala | Máximo de resposta com timer em ms | Máximo de resposta sem timer em ms | Respostas acima de 120 ms com e sem timer |
|---|---:|---:|---:|
| 150% | 120,546069 | 119,509531 | 1/20 e 0/20 |
| 200% | 179,151755 | 184,428615 | 20/20 e 20/20 |

A repetição confirma o excedente a 200% com o timer desligado. A diferença de 1,04 ms dos máximos a 150% mostra sensibilidade entre rodadas próximas ao limite. O resultado original integra a matriz preservada. [Resumo da repetição](x11-diagnostic-run-70294325/x11-diagnostic/summary.json)

## Localização do custo

Uma cópia com os mesmos pacotes, versões, features e perfil mediu três trechos dentro da apresentação do Tiny-Skia. O instrumento separou a obtenção do buffer, a rasterização com cálculo da área alterada e o envio do buffer. Os registros foram emitidos depois de capturar o limite total do cliente. O comparador ligou o maior frame de cada intervalo de resposta aos trechos internos pelo mesmo PID e timestamp. Houve 20 correspondências nas duas células.

| Escala a 900×700 | Frame total mediano ms | Espera de buffer mediana ms | Rasterização mediana ms | Envio mediano ms | Rasterização máxima ms |
|---|---:|---:|---:|---:|---:|
| 150% | 92,326 | 0,014 | 91,977 | 0,043 | 106,513 |
| 200% | 141,756 | 0,014 | 141,569 | 0,043 | 155,317 |

O máximo observado de espera pelo buffer a 200% foi 1,318 ms e o maior envio foi 0,071 ms. Com esse padrão, a investigação passou a testar otimização de compilação apenas em `iced_tiny_skia`, o pacote que executa o trecho dominante no perfil de desenvolvimento. [Resumo diagnóstico](x11-diagnostic-run-816824b1/x11-diagnostic/summary.json) · [Fronteira do instrumento](../client/x11-segments-report.md)

## Candidato de configuração

Com apenas `iced_tiny_skia` adicionalmente em `opt-level=3`, a 150% houve máximo de 116,121 ms de resposta e 100,999 ms de frame. A 200%, os máximos foram 178,348 ms de resposta e 159,774 ms de frame. As duas células executaram suas repetições e o lançador diagnóstico terminou com exit 0. A configuração candidata foi descartada porque a célula 200% permaneceu fora de orçamento. [Resumo do candidato](x11-diagnostic-run-b71d7a56/x11-diagnostic/summary.json)

## Interferência da leitura de pixels

Com o binário-base e o mesmo clique, o diagnóstico trocou a leitura cronometrada por um recorte de 16×16 lógicos, fora do botão e do tooltip. A posição foi validada nas capturas das seis células. A leitura de toda a região original permaneceu como confirmação de estabilidade realizada após o tempo registrado. A 200%, cada leitura cronometrada passou de 6.624.000 para 4.096 bytes.

Na sequência de 20 amostras após os aquecimentos, 150% chegou a 102,751 ms de resposta e 96,802 ms de frame. A 200%, chegou a 160,587 e 152,459 ms. A coleta de resposta e CPU chegou ao fim, mas os dois testes retornaram 101 na captura adicional de rolagem, após comparar o frame restaurado pixel a pixel. Os tempos anteriores à falha foram preservados como diagnóstico. A repetição manteve o excedente a 200% e não substitui a matriz oficial. [Validação do recorte](../client/small-roi-validation.json) · [Dados diagnósticos](x11-diagnostic-run-1f995b3d/x11-diagnostic/summary.json)

## Custo por operação de rasterização

A segunda cópia de diagnóstico mediu o desenho a 200% e 900×700. O teste executou as 20 amostras após três aquecimentos e terminou com exit 0. Em cada intervalo de resposta, o frame mais demorado foi ligado aos registros internos pelo PID, pela janela e pelo timestamp. As 20 correlações têm todos os segmentos. A diferença entre a soma dos segmentos filhos e cada tempo pai ficou abaixo de 0,005 ms por frame.

| Operação | Mediana em ms | Máximo em ms |
|---|---:|---:|
| Frame cliente | 144,504 | 168,531 |
| Rasterização | 143,878 | 168,343 |
| Desenho de quadriláteros | 119,794 | 143,847 |
| Texto | 21,579 | 23,431 |
| Limpeza e recorte, respectivamente | 1,169 / 1,438 | 2,094 / 1,945 |
| Obtenção e envio do buffer, respectivamente | 0,014 / 0,043 | 0,931 / 0,051 |

O desenho de quadriláteros teve mediana de 544 chamadas no frame. A contagem inclui chamadas com geometria fora do recorte, pois a medição abraça `Engine::draw_quad`. O resultado localiza o custo no desenho e mantém a apresentação fora do trecho dominante. O tempo instrumentado tem finalidade diagnóstica. [Fronteira e binário](../client/draw-visual-report.md) · [Frames correlacionados](x11-breakdown-run-22f93aa0/x11-diagnostic/draw-breakdown.json) · [Resumo bruto](x11-breakdown-run-22f93aa0/x11-diagnostic/summary.json)

## Candidato com uma região de redesenho

Em cópia isolada de `iced_tiny_skia`, o candidato usa o retângulo que cobre todas as regiões de dano quando há mais de uma. Conservou o perfil, as versões, as features, o temporizador total e a ação do coletor. O teste geométrico passou. O piloto a 200% mediu máximos de 96,538 ms de resposta e 62,374 ms de frame. A repetição das duas células X11 de 900×700 coletou três aquecimentos e vinte amostras por célula. Os comandos e todos os checks do diagnóstico passaram. [Mudança e controles](../client/union-report.md) · [Piloto](x11-union-run-140abad3/x11-diagnostic/summary.json) · [Repetição](x11-diagnostic-run-9f9fc65c/x11-diagnostic/summary.json)

| Escala a 900×700 | Resposta original → candidato, máximo em ms | Frame original → candidato, máximo em ms | RSS candidato em KiB |
|---|---:|---:|---:|
| 150% | 120,546 → 60,863 | 100,742 → 39,454 | 35.108 |
| 200% | 179,152 → 92,379 | 153,691 → 56,978 | 40.712 |

Na comparação de três pares de PNG de 1800×1400, os frames em repouso e de recuperação coincidiram fora dos textos com caminhos de fixture. Após alternar a navegação, 4.204 pixels fora desses textos diferiram em, no máximo, uma unidade RGB por canal nas bordas de controles. A comparação sustenta proximidade nessas cenas. A ampliação da região limpa e redesenha também os espaços entre danos originais. Para adotar a mudança, a fonte e o notice precisam de disposição, e a matriz completa e as transições com recorte e transparência precisam ser reobservadas. O diagnóstico é de uma cópia e os vereditos da matriz original seguem aplicáveis ao produto atual. [Comparação de pixels](x11-union-run-140abad3/pixel-comparison.json) · [Lançador](ox-f0-mutter-probe-union.py)
