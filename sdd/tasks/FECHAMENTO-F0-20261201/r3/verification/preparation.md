# T-20 — preparação da observação independente r3

Observador independente do implementador. Escopo de escrita: `r3/verification/`
e arquivos próprios `/tmp/ox-f0-r3-verify-*`. Sem operação gráfica ou medição
concorrente. Sem alteração do produto, critérios, entradas de gate ou registro.
Nenhuma subdelegação. Todas as operações delimitadas às autoridades e artefatos
nomeados; nenhuma enumeração global, acesso a histórico ou conteúdo POL-11.

Autoridades lidas: `AGENTS.md`, `sdd/constitution.md`, `sdd/workflow.md`
(entrada, papel verificador, etapas 8–9 e permissões), `sdd/project.md`,
`sdd/specs/f0-gate.md`, task FECHAMENTO-F0-20261201 (especialmente r3) e
`docs/decisions/f0-boundary-20261102.md`. Skills lidas: `software-testing`,
`rust`, `performance-engineering` e `software-delivery`. Referências aplicadas:
regressão visual, medição, inferência de benchmark e confiança nos inputs de build.

## Origem reobservada

Método próprio `reobserve_origin.py`, sem executar ou usar os resultados do
verificador do produtor como oráculo. Inputs materiais: archive 0.14.0; índice
oficial preservado; respostas oficiais preservadas de commit, árvore recursiva,
workspace e LICENSE. Oráculos: SHA-256 declarado na publicação e formato de
objetos Git; declaração `license.workspace` vinculada aos bytes do workspace e
LICENSE na revisão exata. Configuração: parser TOML stdlib; leitura do tar em
memória, sem extração ou execução de conteúdo do pacote.

Foi recomposto o checksum do archive e comparado ao índice. Foram recompostos
211 objetos de árvore a partir das 786 entradas, comparando cada subárvore e a
raiz ao objeto referenciado pelo commit. Foram recalculados os objetos blob de
11 arquivos Rust do archive, manifesto original, workspace e LICENSE. As dez
dependências e as features do manifesto normalizado conferiram com o índice.
Não foi apenas uma comparação de hashes dos relatórios derivados do produtor.

Resultado em `origin-independent.json`: PASS. O archive contém 15 arquivos,
sem LICENSE; o texto MIT exato é atribuível via manifesto original e workspace.
O commit publicado é comparado à metadata VCS do archive; o objeto de commit
assinado não foi reconstruído e sua assinatura não foi verificada localmente.
São respostas oficiais arquivadas, sem nova consulta de rede. Identidade não
substitui disposição jurídica, qualificação de grafo ou decisão de adoção.

Comando final, exit 0:

```text
python3 sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/reobserve_origin.py /tmp/ox-f0-r3-origin-iN6qcGOQ
```

O primeiro ensaio do script próprio saiu com 1 porque exigia um título literal
`MIT License` inexistente. A leitura do texto mostrou copyright e concessão MIT;
o assert foi corrigido para essas condições observadas. Nenhum input upstream
foi alterado. O resultado final não depende do ensaio inválido.

## Observações ainda dependentes

AC-11 agregado depende do grafo efetivo A/B/C, inventário, riscos, patch e
bindings congelados. A origem, isoladamente, não aprova o critério agregado.
AC-12 depende do código efetivo do patch e consumidores, locks/features,
build/testes, raster e jornadas A/B/C. A equivalência técnica de raster não
renova parecer visual de layout.
AC-13 depende da matriz C completa e controles críticos A/B/C, contagens e
unidades de todas as amostras, três janelas ociosas de dez segundos por célula,
backend/histórico e recomposição independente das métricas derivadas.
AC-14 depende da síntese dessas observações e dos gates focados atuais.

Preservar AC-01–10 históricos: resultados de candidato não aprovam o produto
canônico. Q10 do mapa inicial deve ser lido com a sucessão r2 (revisão transitiva
executada); Q03 deve distinguir denominadores de produto próprio, patch terceiro
e fixture, e não equiparar testes geométricos à cobertura completa do renderer.
Não há veredito final nesta preparação.
