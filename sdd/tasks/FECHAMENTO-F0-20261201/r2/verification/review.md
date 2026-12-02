# Revisão independente F0 r2 — origem e revisão transitiva

Observação de 2026-12-01 pelo verificador `verificacao_r2`, em contexto distinto
do implementador. Skills lidas: `software-testing` e `application-security`.
Este relatório observa T-07/T-08 e suas dependências; não implementa, adota fonte,
decide risco, altera critérios ou fecha o marco. Inclui inspeção documental
sucessora da spec/estado; o escritor do registro ainda executará os gates finais.

## Escopo efetivamente observado

Lidos constituição, workflow, project, task vigente/r2, spec f0-gate, ADR F0,
contrato Q01–Q13, mapa de cláusulas e controles. Depois da liberação dos artefatos
congelados, li os relatórios e scripts de origem/dependências, aquisição, seleção,
corpos primários arquivados e resultados derivados explicitamente indicados.
Operações delimitadas por paths exatos; corpos derivados limitados às listas
`acquisition.json`/`selection.json`, com rejeição de caminhos absolutos, `..`
e componentes symlink. Nenhum acesso a material POL-11, histórico, remotos Git,
varredura global ou atualização de base foi executado.

Comparei lock, manifesto raiz, toolchain e os 16 manifests próprios atuais com a
baseline `exec/sources-final.json`: 19 configurações estáveis. Não reexecutei
Cargo metadata, builds, testes do produto, GUI, cobertura ou medições. A revisão
não promove a declaração de ausência de mudança a uma nova execução desses
métodos. As observações anteriores de AC-01–04 e seus limites são preservados.

Comandos realmente executados, todos exit 0:

```text
python3 -B /tmp/ox-f0-r2-verify-observe.py
python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/test_review.py
sha256sum /home/rodrigo/Projetos/ox/.cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/iced_tiny_skia-0.14.1.crate
tar -tzf /home/rodrigo/Projetos/ox/.cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/iced_tiny_skia-0.14.1.crate
```

O script próprio e seu resultado estão congelados em
`/tmp/ox-f0-r2-verify-observe.py` e
`/tmp/ox-f0-r2-verify-result.json`. A coordenação preservou os mesmos bytes em
`r2/verification/observe.py` e `r2/verification/result.json`. A primeira
execução do script conferiu os textos e configurações; a execução final adicionou
o archive explicitamente liberado, cadeias e consistência do inventário de
licenças. Copiar esses bytes para evidência versionada não será replay adicional.

Não executei os mains dos coletores/revisores do implementador: escrevem nos
inputs congelados e relêem paths de terceiros fora do meu escopo. Os 11 testes
do comparador foram reexecutados com bytecode desabilitado; o import define
funções, sem chamar aqueles mains. O comparador próprio é um segundo oráculo,
independente da implementação SemVer desses testes, limitado às versões estáveis
de três componentes presentes no inventário observado.

## Resultados e limites materiais

**Origem.** Recompus a extração do manifesto original e VCS dos dois HTMLs Docs.rs
por método distinto do implementador. Os resultados coincidem com os arquivos
derivados arquivados. A publicação declara MIT; o manifesto original herda a
licença do workspace. O checksum declarado pelo registro coincide com o lock.

Em complemento explicitamente autorizado, conferi os componentes do único path
de archive permitido, sua regularidade e 32172 bytes. `sha256sum` corresponde ao
lock e `tar -tzf` lista 15 entradas, sem LICENSE/NOTICE em qualquer entrada.
O script próprio confirmou a mesma identidade e listagem em memória. Não houve
aquisição, extração ou leitura dos conteúdos dos membros. Essa observação é nova;
preserva a limitação anterior do implementador, que não recalculou o archive.
Não reli seus três arquivos de manifesto/VCS em cache; a alegação de igualdade
Docs.rs↔arquivos locais desses arquivos continua observação do implementador.

O endpoint LICENSE exato retornou 404 e o commit exato, 422 nos corpos arquivados.
A identificação da publicação avançou, mas não foi obtida a fonte Git e o notice
atribuível à revisão exata nem uma disposição expressa suficiente. Ausência de
notice no archive/endpoint não demonstra ausência de direitos, violação ou
inelegibilidade jurídica automática. MIT declarado também não fornece sozinho
o notice faltante nem uma decisão RQ-03 para integrar fonte modificada.

**Advisories.** Recompus localmente a seleção de nomes de todos os 213 pacotes,
16 próprios e 197 terceiros, sobre a árvore oficial arquivada: 2667 entradas,
1574 advisories de crates, `truncated=false`. O commit e a data da árvore
coincidem com `selection.json` e `head.json`; a data é 2026-12-01, 17:08:24 UTC.
Conferi integridade dos seis corpos de origem e dos 33 de dependências. Os 31
advisories selecionados também correspondem aos objetos Git blob da árvore,
vínculo além da igualdade com os hashes declarados pelo coletor.

O comparador independente recompôs todas as 33 comparações pacote/advisory,
inclusive as versões duplicadas de hashbrown/rustix, sem divergência: 30 em
intervalo corrigido, duas explicitamente não afetadas, uma afetada por aviso
informativo de falta de manutenção. Nenhuma comparação foi descartada por ser
informativa. Os 11 casos agrupados de SemVer do implementador passaram novamente.
Não se afirma ausência de vulnerabilidades desconhecidas.

O único aviso aplicável é `ttf-parser 0.25.1`, RUSTSEC-2026-0192, `unmaintained`,
sem intervalo corrigido ou retirada no snapshot. O ADR já contém disposição F0,
com mantenedor responsável, revisão mensal e expiração ao entrar distribuição
ou fontes não confiáveis. Revisão mensal não é expiração mensal automática.
Esta observação reexamina classificação, versão e cadeia no envelope de fixtures
locais controladas, sem distribuição ou ampliação autorizada. Não identifiquei
novo gatilho declarado que exija nova aceitação; isso não atesta a confiabilidade
de todas as fontes do sistema nem autoriza fontes arbitrárias. Conservam-se a
próxima revisão mensal e o reexame imediato em mudança de escopo/advisory.

**Grafo, licenças e fronteiras.** Todos os 213 pares nome/versão/fonte conferem
com o lock atual. Os 107 pares restantes do lock não pertencem ao inventário
Linux preservado e não recebem revisão para outra plataforma. A política inclui
dev/build e opcionais presentes conservadoramente. Não recompus o resolvedor,
configuração externa de Cargo ou ativação dinâmica das features.

Conferi 19 cadeias nativas reportadas contra as arestas do lock; conservam seu
caráter de união conservadora, sem inferir ativação ou chamadas reais. A narrativa
distingue apresentação, janela/entrada, memória/OS e fontes; não declara sandbox,
ausência de unsafe ou auditoria exaustiva de terceiros. Comparei os 348 registros
de licença derivados com o inventário anterior, sem divergência; há 199 pacotes
com texto local entre 213. Não reli os corpos de licença em cache nem revalidei
as 13 disposições complementares anteriores, preservadas como observações
anteriores. A lacuna exata de iced_tiny_skia permanece.

Não existe candidato qualificado nestes inputs. O checksum do archive base não
identifica um fork modificado. Um candidato futuro exige identidade própria,
fonte elegível, decisão aplicável, grafo/features pertinentes e novos vínculos
com equivalência e medições.

## Observação documental sucessora

Após a integração documental, reli `sdd/specs/f0-gate.md`, `sdd/project.md` e
a seção sucessora F0 de `docs/decisions/open-questions.md`. A spec conserva
AC-05 REJECTED e distingue a revisão de advisories concluída da lacuna de notice
ainda inconclusiva. O estado do projeto mantém F0 aberto, Q08 reprovado e a
retomada por fonte elegível/equivalência/matriz completa. As questões abertas
preservam os orçamentos adotados, a disposição ttf no escopo original e a
ausência de escolha nova de dependência. Não há afirmação de candidato integrado,
nova matriz ou aceite do marco nesses sucessores. Não identifiquei divergência
factual com os resultados desta observação. Os trechos históricos da spec/ADR
conservam sua sucessão explícita; não são promovidos a observação atual.

Essa inspeção é suficiente para a coerência semântica documental observada,
sem aprovar AC-05/AC-10: as condições de produto ainda falham. Não executei
`evidence --write`, `evidence --check --require-all` ou a matriz estrutural;
ficam a cargo do escritor após integração dos inputs, com exits reais no registro.

## Parecer por critério

Paths de artefatos abaixo são relativos a `sdd/tasks/FECHAMENTO-F0-20261201/`,
exceto autoridades/configuração explicitamente nomeadas. A task não é input de
si mesma. Os inputs são descritos por papel; o escritor calcula os hashes.

| AC | Método realmente executado nesta observação | Inputs e papéis | Resultado e estado |
|---|---|---|---|
| AC-01 | Inspeção de rastreabilidade existente e dependências documentais Q08/Q10; nenhuma reconstrução integral nova | Material: `clause-map.md`; oráculos: `contract-quality-proposal.md`, ADR F0 e spec f0-gate | Mapa continua identificando as lacunas obrigatórias; preservo **APPROVED** do mapa, sem transferir aprovação às cláusulas |
| AC-02 | Comparação das 19 configurações atuais com baseline; revisão das dependências afetadas, sem Cargo/testes de produto novos | Material: observações anteriores identificadas em `clause-map.md` e `r2/dependencies/package-review.json`; configuração: lock/root/toolchain/16 manifests próprios e `exec/sources-final.json`; oráculos: contratos Q01/Q02/Q07/Q09/Q11 preservados | Preservo **APPROVED** anterior do recorte de controles; revisão textual de dependências não reaprova novos binários nem candidato |
| AC-03 | Inspeção das dependências da jornada já observada; nenhuma nova operação GUI | Material: `clause-map.md` e observações anteriores nele referidas; oráculos: ADR F0 e contratos Q05/Q06/Q07 | Preservo **APPROVED** anterior, com limites nativos/visuais anteriores; não se aplica a um candidato futuro |
| AC-04 | Revisão das falhas preservadas e ausência de nova matriz corrigida | Material: `clause-map.md`; oráculos: ADR F0 e limites GUI adotados | **REJECTED** preservado: X11 150%/900×700 excede resposta; 200%/900×700 excede resposta e frame. Pilotos não sucedem a matriz |
| AC-05 | Revisão independente das condições obrigatórias ainda abertas e inspeção dos documentos sucessores; gates SDD não executados por mim | Material: `clause-map.md`, relatórios `r2/origin/report.md` e `r2/dependencies/report.md`, `sdd/specs/f0-gate.md`, `sdd/project.md`, seção F0 de `docs/decisions/open-questions.md`; oráculos: constituição GOV-05 e workflow | **REJECTED**: falha obrigatória de AC-04 persiste e Q10 continua incompleto. Documentos coerentes; gates finais pendentes do escritor |
| AC-06 | Extração HTML independente, comparação checksum registro↔lock, hash/listagem do archive exato e inspeção da lacuna | Material: `r2/origin/report.md`, `summary.json`, `acquisition.json`, derivados Docs.rs e seus seis corpos; configuração: lock e archive exato permitido; oráculos: Q10, metadado primário da publicação/Docs.rs/consultas exatas arquivados | **INCONCLUSIVE**: identidade da publicação confirmada e lacuna exata fundamentada; faltam notice/fonte suficientes ou disposição expressa aplicável. T-09 não liberado |
| AC-07 | Recomposição independente de seleção, vínculo Git blob, 33 intervalos, configurações e 19 cadeias; reexecução de 11 testes; revisão de exceção e inventário de licenças | Material: `dependencies.json`, relatório e derivados nomeados abaixo, seleção/aquisição e corpos nomeados; oráculos: 31 TOMLs RustSec oficiais arquivados, Q10 e disposição ttf do ADR; configuração: 19 arquivos atuais e baseline | **INCONCLUSIVE** para o critério Q10 completo: revisão transitiva atual de advisories verificada, único aviso disposto pela exceção vigente; lacuna obrigatória de origem/licença do renderer ainda impede o esperado sem pendência. Não há grafo candidato revisado |
| AC-08 | Inspeção dos gates condicionais e dos inputs disponíveis; nenhuma equivalência nova executada | Material: relatórios de origem/dependências e piloto anterior referido no mapa; oráculos: ADR F0 e condições de elegibilidade/equivalência do contrato | **UNVERIFIED**: candidato elegível ainda não produzido; funções, teclado e pixels do candidato não observados |
| AC-09 | Inspeção da ausência de candidato congelado/matriz nova; nenhuma medição reexecutada | Material: `clause-map.md` e relatórios r2; oráculo: ADR F0/AC-04 | **UNVERIFIED**: faltam as 12 células do candidato e corpus afetado. A falha baseline de AC-04 permanece |
| AC-10 | Revisão por cláusulas afetadas Q08/Q10 e dependentes P01/P02/P05/P06/Q13, preservando demais observações; inspeção dos documentos sucessores | Material: mapa, relatórios r2, recomposição própria, `sdd/specs/f0-gate.md`, `sdd/project.md` e seção F0 de `docs/decisions/open-questions.md`; oráculos: GOV-05, workflow e contratos P/Q | **REJECTED**: conjunto obrigatório não satisfeito. Documentos observados coerentes; gates estruturais/atualidade finais pendentes do escritor. Exit 0 desses gates não resolverá falha de produto |

Para a linha AC-07, os nomes exatos dos derivados são `report.md`,
`package-review.json`, `manifest-review.json`, `config-binding.json`,
`boundary-chains.json`, `license-recheck.json`, `summary.json`, `selection.json`
e `acquisition.json` sob `r2/dependencies/`; corpos primários somente os caminhos
individuais enumerados nessas listas e verificados pelo script próprio.

## Condição de retomada

F0 permanece incompleto. Resolver com fonte suficiente ou decisão expressa a
origem/notice exata e a elegibilidade da correção; depois qualificar candidato,
decisão RQ-03 aplicável, equivalência funcional/visual, grafo e matriz completa
afetada. Atualizar mapa, spec/estado e observar os gates focados com seus limites.
Nenhuma instalação, mudança de produto, commit, publicação ou verificação
completa ocorreu nesta revisão. A auditoria independente externa posterior
continua pendente e não foi acionada por este verificador.
