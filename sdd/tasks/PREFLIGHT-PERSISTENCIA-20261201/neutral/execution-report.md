# T-04 — observação do lote neutro

Após sinal explícito da raiz/coordenação e encerramento das medições X11 F0,
o lote neutro foi compilado e executado. **Todos os comandos deste lote tiveram
exit 0**, sem correção após a execução. Não houve candidato, encoder, banco,
confirmação de commit ou execução Engine. A observação reduz as lacunas de
fixture executável e admissão concreta; não aceita a persistência do produto.

Comandos observados, CWD raiz:

```
python3 -B sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/execute.py --phase neutral --observation neutral-20261201-01
python3 -B sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/inspect.py
```

`execute.py` registrou os subcomandos e exits reais: rustc -vV; rustc edition2024
opt-level1/debuginfo0/strip=symbols; supervisor de seis casos; materializador de
admissão. Fontes exatas da execução, configurações, raw stdout/stderr, hashes,
comandos e exits estão em `observations/neutral-20261201-01/`. A inspeção separada
reabriu os arquivos reais e os manifestos, reconferiu hashes, cobranças por
ocorrência e logs após morte, com exit 0; resultado em `inspection.json`.

## Fixture e supervisão observados

Rust std 1.99.1, sem unsafe. Binário
`.local/build/persistence-experiment-preflight-20261201/neutral/fixture`, **364248
bytes**, SHA-256
`b718a162e5bce9800ced3c762b7a1646cbe15ba0140c691f843e24e0f35e12b4`.
Seu protocolo restringe ID, frames e diretórios novos de casos no build próprio.
READY bloqueia antes de admissão do efeito, EFFECT após criar/sincronizar um arquivo
novo, RELEASE permite resultado e CANCEL produz saída real130. SIGKILL foi dirigido
somente ao filho criado por Popen e aguardado/recolhido; o fixture não cria filhos.

| Caso | Exit real | Efeitos externos observados | Ack de commit de candidato |
|---|---:|---:|---:|
| success | 0 | 1 | 0 |
| failure | 17 | 1 | 0 |
| cancel_before | 130 | 0 | 0 |
| kill_before | -9 (SIGKILL) | 0 | 0 |
| cancel_after | 130 | 1 | 0 |
| kill_after | -9 (SIGKILL) | 1 | 0 |

Todos observaram contador zero no READY antes de ADMIT. Nos casos com efeito,
o supervisor leu e conferiu o arquivo real antes de registrar contador externo e
`effect_observed`; os logs de efeitos e acks pertencem ao supervisor. Em seguida,
os arquivos e contadores foram reabertos após morte/saída do filho, sem reinício ou
replay. As sequências de eventos ficaram contíguas. Acks de efeito não representam
intent durável nem commit de candidato: estes mecanismos continuam ausentes neste
fixture neutro. O watchdog usado foi5s; pipes stdout/stderr foram drenados juntos,
com frames limitados e bytes brutos preservados. Os logs pequenos foram copiados
sem alteração para `observations/neutral-20261201-01/supervisor/`, com origem,
tamanho e hash em `inspection.json`; os originais permanecem no build.

## Admissão concreta preparada e conferida

`admission-manifest.json` lista paths, tamanhos e hashes dos três arquivos grandes,
do executável real e de cada captura lógica. Os arquivos ficam em
`.local/build/persistence-experiment-preflight-20261201/neutral/admission/`.

| Vetor | Prefixo lógico | Novo before | Reserva after | Total | Esperado futuro |
|---|---:|---:|---:|---:|---|
| equal | 67108864 | 33554432 | 33554432 | 134217728 | admit |
| plus_one | 67108865 | 33554432 | 33554432 | 134217729 | refuse-before-effect |

Cada prefixo contém duas observações com before/after, quatro ocorrências de
snapshot de16MiB; somente o último after de plus_one tem um byte adicional.
Cada ocorrência cobra o oracle compilado inteiro e seu input. Novo before contém
dois inputs de16777216 e16412968 bytes mais o oracle364248, total32MiB. Todo input
individual cabe16MiB, toda captura cabe32MiB. Reutilizar o mesmo arquivo em várias
ocorrências mantém cada cobrança. O tamanho físico distinto dos três inputs é
49603153 bytes; isso não substitui a cobrança lógica. after é reserva de32MiB,
nunca uma captura inventada. A inspeção recontou esses valores desde as referências
e reconferiu todos os arquivos por streaming SHA-256. Os esperados admit/refuse são
inputs preparados: nenhum Engine, candidato ou efeito foi lançado por esses vetores.

## Ambiente, escopo e continuidade

XFS foi reobservado antes do lote, aproximadamente948GiB livres. Configurações Cargo
ancestrais e do CARGO_HOME foram reconferidas ausentes; ambiente explícito sem
RUSTFLAGS/CC/CFLAGS/SQLITE/LIBSQLITE overrides. `configuration.json` contém espaço,
limite4GiB e identidades das fontes; o build próprio usava **191469719 bytes lógicos
de arquivos** ao final da fase neutra, sem atingir o cap. O controle é monitoramento
do diretório próprio, não quota rígida do filesystem. Nenhum histórico foi apagado.
O lock isolado permaneceu com SHA-256
`21c161d8dc4e38ae617c2df9a0d300ab91f5ac0d3299f7c9d132604e04da5207`.

A coordenação assumiu separadamente o `cargo +1.99.1 check --offline --locked
--target x86_64-unknown-linux-gnu --jobs 2`, mantendo processo e logs
`cargo-check.log/json` de sua propriedade. O implementador não o iniciou nem atribui
resultado antes do retorno. `execute.py --phase deps` continua apenas alternativa
preparada e não foi executado neste lote; evitar duplicar o processo em andamento.

Permanecem revisão do notice específico, protocolo de snapshot e hooks físicos de
candidatos, observações nativas de banco/configurações efetivas e revisão pré-ensaio.
F0 fechado, congelamento e revisão continuam sendo pré-condições dos ensaios.

Skills efetivamente lidas: `database-engineering`, `software-testing` na primeira
preparação; neste lote, `rust` com referência `service-engineering` e
`agent-runtime-engineering` com referência `process-supervision`. O implementador
escreveu somente fontes/artefatos próprios, preservando metadata/notices/ledgers
integrados por outros agentes, registro, spec e aplicação.
