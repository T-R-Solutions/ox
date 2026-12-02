# Revisão independente — preflight T-08

Contexto independente do implementador, sem subdelegação. Escrita apenas nesta
pasta e em `/tmp/oxd14-v-pristine`. Leitura nominal das autoridades, task,
ADR/spec e artefatos de produto permitidos. Sem Git, GUI, Cargo, download,
instalação, persistência ou verificação completa.

Skills lidas: software-testing, software-delivery, rust,
performance-engineering e application-security. Referências lidas:
build-inputs-and-trust, release-and-state, visual-regression e
changes-and-comparisons. A revisão não constitui auditoria externa do mantenedor.

Os ACs definem condições, oráculos e esperados adequados: ponte normal/instrumental,
corpus raster e jornadas, matriz completa com máximos, grafo atual completo e
revalidação das vinte cláusulas. Nenhum AC recebe aceite neste preflight.

| Método executado | Material/oráculo/configuração | Observação e limites |
|---|---|---|
| `recover-renderer.py /tmp/oxd14-v-pristine`, exit 0 | Cache exato 0.14.1, deltas r3, bindings oficiais retidos e lock publicado histórico | Quinze membros regulares recuperados e LICENSE aplicável acrescentado; archive original ausente, checksum do container não reobservado. Saída `recovery-replay.json`. |
| `origin_replay.py`, exit 0 | Pristine próprio contra commit/árvore upstream não truncada retidos, índice, manifests e VCS | Quatorze blobs coincidem diretamente com a árvore oficial retida, inclusive LICENSE e herança MIT. Sem nova aquisição, autenticação de rede ou verificação criptográfica de assinatura. Saída `origin-independent.json`. |
| `patches_replay.py`, exit 0 | Pristine próprio e tiny-skia publicado checksum-qualificado, cinco patches D12, dois D14, módulos de teste e produto real | Hunk/contexto/contagens conferidos estritamente em memória; todos os bytes comparados. 190 arquivos tiny-skia, vinte arquivos renderer incluindo LICENSE/testes. OX-NOTICE lido separadamente. Sem compilação ou equivalência binária. Saída `patches-independent.json`. |
| `cache_replay.py`, exit 0 | Lock atual e cada archive/sparse entry exatos do manifesto offline | 325 pacotes registry coincidem com lock/índice retido, nenhum yanked na seleção observada. Cache também retém renderer 0.14.1 que o lock não resolve. Primeira execução exit 1 por exigir igualdade de conjuntos cache/lock; corrigida para registrar o extra e validar todos os resolvidos, sem mudar inputs. Saída `cache-independent.json`. |

A inspeção do patch e dos guards D14 confirma full-byte check da máscara atual,
alfa 1/LP, bordas físicas inteiras e fallbacks; não há unsafe novo nos diffs
locais. Isso ainda depende dos replays raster e do vínculo com o build congelado.

O primeiro `build-lock.diff` mostrava três mudanças de arestas Windows. A comparação
estrutural seguinte de `preflight/application__Cargo.lock` com o lock real já
mostrou apenas renderer e tiny-skia. O freeze final deve corresponder ao lock
efetivo; logs intermediários não substituem essa correspondência.

## Questão adicional de Q10: texto SVG

O grafo pré-ajuste tem resvg 0.45.1 com defaults text/system-fonts/memmap-fonts/
raster-images. usvg text habilita fontdb/rustybuzz e dependências Unicode;
Options.fontdb e conversão EId::Text são condicionais a essa feature.

A busca delimitada nos dezesseis crates encontrou um consumidor SVG próprio:
`ox-ui/src/desktop/identity.rs`, função `pub(super)` e dois handles de bytes
embutidos. Os XMLs reais logo-escuro/logo-branco contêm svg/title/g/path;
lettering é geometria, sem text/tspan ou referência de fonte. Não foi encontrado
loader de SVG do usuário ou API pública Ox que prometa texto SVG. Manter
raster-images e remover suporte a texto SVG pode preservar o contrato F0 atual,
mas altera a capacidade genérica do fork upstream e requer decisão/notices
explícitos, regressão dos dois assets e gatilho antes de futuro consumidor de
texto/dados dinâmicos. Não se transfere aprovação do upstream completo para o
fork reduzido.

Esse ajuste, se realizado, exige sucessor das observações afetadas de fonte,
patch, grafo, build e cobertura. As saídas acima preservam os inputs anteriores.
