# Q03 — cobertura própria e dos deltas dos forks

Observação de implementação, sem aprovar AC. O alvo inicial de 80% aplica-se às
linhas executáveis alteradas; não foi criado um alvo de 80% para o total.

| Delta próprio em fonte de terceiro | Executadas / elegíveis | Percentual |
|---|---:|---:|
| renderer src/lib.rs | 42 / 47 | 89,36% |
| renderer src/layer.rs | 32 / 36 | 88,89% |
| renderer src/engine.rs | 374 / 456 | 82,02% |
| renderer src/vector.rs | 1 / 1 | 100% |
| tiny-skia src/painter.rs | 68 / 77 | 88,31% |
| tiny-skia src/pipeline/blitter.rs | 129 / 150 | 86,00% |
| **Total dos deltas** | **646 / 767** | **84,2243%** |

A base são os bytes pristine exatos: renderer recuperado offline e archive
tiny-skia checksum-qualificado. `impact-own-vendor-lines.json` conserva os números
das linhas adicionadas/modificadas e os hashes das bases e candidatos. O mapper
intersecta esse diff conservador com os registros DA do LCOV e remove explicitamente
itens `cfg(test)`. Conserva mudanças meramente de formatação no denominador quando
essas linhas têm mapeamento executável; não as elimina para melhorar a taxa.
Remoções não recebem denominador artificial: a retirada de fontdb/texto SVG tem
regressão própria de 12 rasters/metadados integrais e controle textual.

`coverage-summary.json` apresenta, por arquivo, linhas elegíveis, cobertas,
descobertas, exclusões de itens `cfg(test)` e linhas não executáveis. Não há
exceção ao alvo agregado de 80%. Isso não concede cobertura universal: permanecem
121 linhas elegíveis sem hit no corpus instrumental. Entre elas há o ramo
upstream de borda com raio pequeno em engine.rs:389–440, conservado/reformatado,
alguns retornos defensivos e caminhos de composição/mascara do rasterizador.
Os negativos e fallbacks exercitados são os dos 19 testes retidos, incluindo HQ,
frações, máscaras alteradas, identidade/dimensões/bounds, omissões futuras e a
limitação adversarial D13. Os 61 testes tiny-skia também passaram fora da coleta
LLVM. O percentual não substitui o julgamento dos cenários e das asserções.

Há três contagens de total, com convenções explicitamente diferentes:

| Convenção | Executadas / mapeadas | Uso |
|---|---:|---|
| Produção própria por LCOV DA, sem itens cfg(test) | 3536 / 5232 (67,5841%) | Total de produção dos 16 crates; exclui testes externos, exemplos/fixtures e upstream |
| Linhas src por LCOV DA, com cfg(test) inline | 5110 / 6811 (75,0257%) | Conferência do efeito da exclusão explícita dos testes inline |
| Convenção histórica: soma JSON summary.lines de src, com cfg(test) inline | 5239 / 7034 (74,4811%) | Mesma convenção do total anterior 5318 / 7156; sem vendor/tests externos/exemplos |

LCOV DA e JSON summary.lines têm convenções próprias de linhas e regiões; não
se subtraem nem se comparam os percentuais entre elas. Fonte e corpus mudaram
desde a observação anterior. Não se interpreta a diferença de denominadores
como regressão ou ganho controlado. O JSON bruto desta coleta também inclui
mapeamentos upstream dos vendors; esses totais brutos não são apresentados como
código próprio. A seleção de caminhos no mapper separa as categorias.

| Componente | Produção LCOV, executadas / elegíveis | Total na convenção histórica JSON |
|---|---:|---:|
| ox-agent | 145 / 165 | 146 / 166 |
| ox-app | 6 / 6 | 6 / 6 |
| ox-plugin | 243 / 276 | 248 / 281 |
| ox-task | 7 / 7 | 12 / 12 |
| ox-ui | 2848 / 4468 | 4458 / 6175 |
| ox-verification | 282 / 302 | 364 / 386 |
| ox-workspace | 5 / 8 | 5 / 8 |

As outras nove crates não têm linhas executáveis mapeadas nesta exportação e não
recebem percentual: ox-core, ox-policy, ox-storage, ox-context, ox-graph, ox-output,
ox-observability, ox-sdd e ox-skills. A parcela não executada concentra-se em ox-ui.
As jornadas gráficas são evidência separada: os sete testes desktop ignorados não
foram executados pela coleta LLVM. O helper de subprocesso ignorado é acionado por
seu teste pai. Perfis de filhos terminados por kill podem não ser emitidos; essa
limitação não é convertida em execução nem em cobertura zero comprovada.

Método reproduzível: cargo-llvm-cov 0.9.1 e ferramentas LLVM do Rust 1.99.1 pinado,
target exclusivo `application/target/ox-d14-coverage`, cache offline nominal e
jobs=2. `oxd14-coverage.py` e os JSONs de comando retêm a coleta; o ambiente
completo relevante está em `coverage-instrument-environment.json`. A opção
`--dep-coverage iced_tiny_skia,tiny-skia` foi usada com o wrapper oficial para
instrumentar próprios e os dois forks. Os helpers foram compilados com o ambiente
de `show-env`, antes de workspace/all-targets e renderer/f0_.

O relatório padrão não incluiu o objeto de teste da dependência excluída do
workspace; o filtro `--dep-coverage` produziu relatório vazio. Esses resultados
permanecem retidos. A exportação direta pelo llvm-cov pinado usa o executável
instrumental renderer-test e o mesmo application.profdata, incluindo seus hits.
O mapper usa união booleana por arquivo/linha entre essa exportação direta e o
LCOV do workspace, sem somar uma linha duas vezes. O comando exato está em
`coverage-renderer-direct-export.json`; `oxd14-coverage-analyze.py` recompõe a soma.

Falhas anteriores permanecem: dois argumentos internos não previstos inicialmente
no parser de show-env; a tentativa de instrumentar todas as dependências ativou
um atributo nightly sob cfg(coverage) em tiny-xlib e falhou E0554; a combinação
`--no-report --no-clean` foi rejeitada pela versão instalada. A coleta final usa
o wrapper com seleção nominal de crates, sem mudar fontes nem instalar ferramentas.

O bruto LLVM de 1.520.458 bytes foi movido sem alteração para
`/tmp/oxd14-retained-large/coverage-own.json`, SHA-256
`e57c48798ca41d7b1ad3570041dc245bdc8e8489d80aaf78bdf59fca0cfa4d24`.
`retained-large-artifacts.json` registra comando original, identidade, motivo e
retenção acima de 1 MiB. Não houve divisão ou truncamento para cumprir o gate.
O resumo e os LCOVs preservados ficam abaixo do limite. A revisão independente
deve recompor o mapper e avaliar as lacunas críticas antes do aceite.
