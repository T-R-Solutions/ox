# Lote neutro T-04 — fontes preparadas, execução aguardando sinal

Este texto registra a entrega inicial de fontes. A execução posteriormente
autorizada está em [execution-report.md](execution-report.md), com resultados reais.

Na entrega inicial, estas fontes não haviam sido compiladas ou executadas. Não há candidato,
encoder, banco, confirmação de commit ou aceite de persistência. A coordenação
libera compilação/testes após as medições GUI F0 e disponibilidade de vaga.

`fixture.rs` é Rust std, edition 2024, toolchain adotada 1.99.1, sem unsafe.
Recebe somente novo diretório RUNS/run-id/case-id, operation ID ASCII restrito e
outcome exit0/exit17/wait. READY bloqueia antes de efeito; ADMIT cria e sincroniza
um arquivo novo. EFFECT bloqueia após efeito até RELEASE/CANCEL. wait exige
CANCEL e retorna130; os outros outcomes retornam0/17 de fato. Nenhuma declaração
ADMIT representa commit ou intent durável de candidato.

`supervisor.py` executa seis casos finitos: sucesso, falha, cancelamento antes/depois
do efeito, SIGKILL antes/depois do efeito. Usa pipes e readiness frames, sem guesses
por sleep; drena stdout/stderr simultaneamente com limites e watchdog5s. Mantém
bytes brutos, eventos, efeitos e acks em arquivos externos ao filho e reconcilia
após morte sem relançar efeito. `effect_observed` é distinto de futuro commitack;
candidate_commit_ack_count permanece0. Só o próprio Popen é morto/reaped; fixture
não cria descendentes. A passagem desses testes não prova um backend ou power loss.

`admission.py` materializa três arquivos imutáveis e identifica o executável real
compilado. Cada snapshot de prefixo cobra16MiB, incluindo oracle: duas observações
com quatro snapshots cobram64MiB; um after com1byte adicional cobra64MiB+1. O novo
before contém dois inputs<=16MiB, mais oracle, total32MiB; reservaafter32MiB. As
contas finais são128MiB e128MiB+1, com esperados admit/refuse-before-effect. A reuse
dos mesmos arquivos não reduz cobrança lógica. Manifesto lista toda ocorrência,
paths, tamanhos, hashes e capturas. Isto prepara inputs; não executa admissão Engine.
Cap4GiB é conferido sem apagar histórico antes de cada arquivo grande novo.

Comandos preparados, **a executar somente após sinal explícito**, CWD raiz:

```
mkdir -p .local/build/persistence-experiment-preflight-20261201/neutral
rustc --edition=2024 -C opt-level=1 -C debuginfo=0 -C strip=symbols sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/fixture.rs -o .local/build/persistence-experiment-preflight-20261201/neutral/fixture
python3 -B sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/supervisor.py --run-id neutral-20261201-01
python3 -B sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/admission.py
```

Registrar toolchain/source/binary identities, comandos/exits e bytes brutos na
execução. Um run-id existente falha, preservando observação anterior. Não substituir
fixtures divergentes. Revalidar configs Cargo ancestrais e do CARGO_HOME antes de
executar a checagem do pacote isolado vazio já existente; comando preparado:

```
cargo check --offline --locked --target x86_64-unknown-linux-gnu --jobs 2
```

CWD do último comando: `.local/build/persistence-experiment-preflight-20261201/`;
ambiente permitido explícito PATH/HOME/RUSTUP_HOME/TMPDIR, CARGO_HOME absoluto do
cache do repo, CARGO_TARGET_DIR próprio e CARGO_NET_OFFLINE=true; sem herdar
RUSTFLAGS/CC/CFLAGS/SQLITE/LIBSQLITE overrides. Capturar log completo/exit, não usar
resultado de metadata como compilação. Não alterar application, lock histórico,
registro/spec ou ledgers já corrigidos por revisão independente.
