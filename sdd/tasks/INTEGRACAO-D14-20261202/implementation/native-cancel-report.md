# Correção do picker do fixture nativo de cancelamento

O teste held/cancel resolvia o diretório de `env!("CARGO_BIN_EXE_ox")` e copiava
o arquivo `ox` desse diretório, ignorando a seleção `OX_F0_BINARY` usada pelo
lançador dos demais testes. A verificação independente não conseguiu atribuir
essa cópia ao normal congelado. A observação anterior desse caso não demonstra
uma jornada do normal selecionado.

O novo desktop.rs é byte-idêntico à cópia nativa anterior, exceto pelo picker
desse fixture: seleciona o caminho exato de OX_F0_BINARY, com fallback para o
normal congelado da configuração de compilação; copia esse arquivo para bins/ox
e procura local-task e held-task-oracle entre seus irmãos. Asserts, timeouts,
fluxos e o oráculo `ox_ui::workbench::Surface` não mudaram. O diff está em
`native-cancel-picker.diff`, com snapshots before/after e hashes no binding.
Nenhuma fonte canônica ou cópia histórica foi alterada.

Foi criada uma árvore independente `/tmp/oxd14-native-cancel/`. A tentativa
standalone Cargo metadata teve exit 0; check teve exit 101 por não resolver o
import real ox_ui::workbench::Surface. A saída foi preservada. Adicionar ox-ui
como dependência Cargo exigiria reconstruir produto, então não foi adotado.

A compilação final executou somente `rustc 1.99.1 --test` sobre o novo desktop.rs,
com os .rlib exatos de x11rb e ox_ui identificados na compilação nativa anterior.
Seus hashes, features e perfis originais, o diretório de dependências e o comando
completo estão em `native-cancel-rustc.json`. Os perfis do teste permanecem opt0,
debug0, assertions/overflow habilitados e features vazias, iguais ao teste
anterior. CARGO_BIN_EXE_ox foi explicitamente configurado para o normal congelado.
Rustc terminou com exit 0; não houve compilação de aplicativo nem renderer.
O Cargo.toml/Cargo.lock standalone pertence à tentativa de check; o conjunto
efetivamente ligado no teste final é o dos externs registrados pelo comando rustc.

Novo artefato: `/tmp/oxd14-native-cancel-frozen/artifact.json`. Todos os executáveis
são regulares e estão sob essa árvore, com helpers irmãos. Aplicativos normal e
instrumental e coletor são cópias byte-idênticas dos congelados originais; somente
desktop é novo. O artifact.json antigo, os quatro executáveis antigos e a fonte
histórica conservaram seus hashes. `native-cancel-binding.json` contém a ponte.
A matriz final já observada não recebe alteração de aplicativos/coletor por esta
correção de harness.

A invocação `desktop --list` teve exit 0 e enumerou os mesmos sete testes. Ela não
executa jornadas. As seis jornadas selecionadas devem ser repetidas pela raiz
com este novo artefato; este relatório não atribui aprovação às novas jornadas.
Não há processo Cargo, rustc ou teste do implementador ativo.
