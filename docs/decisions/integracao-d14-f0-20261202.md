# Integração local do renderizador D14 no F0

Decisão adotada em 2026-12-02 no escopo de
[INTEGRACAO-D14-20261202](../../sdd/tasks/INTEGRACAO-D14-20261202.md), em resposta
ao pedido de executar todo o fluxo para corrigir Q08 e Q10. O aceite operacional
depende dos critérios e observações dessa task.

## Contexto e escolha

O produto usa `iced_tiny_skia 0.14.1`, com Q08 reprovado no corpus X11 e Q10
inconclusivo pelo notice da revisão exata. O candidato D14 da r5 do F0 passou
os dezenove testes de renderização e as doze células do experimento. Suas fontes
incluem correções em dois pacotes e um override do perfil dev.

Adotar no produto atual os forks locais de `iced_tiny_skia 0.14.0` e
`tiny-skia 0.11.4`, em `application/vendor/`, por `[patch.crates-io]` com caminhos
relativos e exclusão dos dois pacotes dos membros próprios do workspace. A
identidade de cada fork combina versão, origem, delta local e manifesto de bytes.
O notice de cada diretório identifica publicação, revisão e alterações locais.

O renderer incorpora a cadeia pristine→D12→D14 e seus testes. O tiny-skia incorpora
os dois patches D12 em `painter.rs` e `pipeline/blitter.rs`. O perfil dev mantém
`debug=0`, otimização própria padrão e `tiny-skia` em nível 3, acrescentando nível
3 para `iced_tiny_skia`. A configuração efetiva de assertions, overflow, flags e
features é conferida no build. Rust 1.99.1, edition 2024, Iced =0.14.0 e as features
atuais, incluindo SVG, delimitam este lote. O pin de Iced permite qualificar o
delta estreito e será revisto no ciclo mensal ou pré-release.

A integração usa o código atual da aplicação, incluindo navegação e marca. Os
patches existentes de cryoglyph/png e as demais dependências são preservados.
Qualquer diferença adicional indispensável recebe justificativa antes do aceite.

## Procedência e invariantes

A origem de `iced_tiny_skia 0.14.0` é o commit
`3997291f318a8bc06fa522f5579836fb3feb94df`, subdiretório `tiny_skia`, com notice MIT
exato já vinculado na r3. O checksum histórico da publicação é
`fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d`.
O tiny-skia usa a publicação `0.11.4` de checksum
`83d13394d44dae3207b52a326c0c85a8bf87f1541f23b0d143811088497b09ab`, revisão
`ce3fe9bab0659fb928d6c22c03b74e009a8a2b77` e notice BSD-3-Clause preservado.

As fontes podem ser recuperadas offline mediante reprodução byte-exata dos
arquivos usados e confronto com os bindings oficiais retidos. O relatório
identifica os insumos de reconstrução, as verificações realizadas e eventuais
arquivos da publicação omitidos por ausência de uso no build. O archive original
ausente conserva esse estado no registro.

Os guards do D14 limitam o caminho opaco ao pipeline LP, cor sólida com alfa 1,
retângulo físico inteiro elegível e máscara cujo suporte é validado integralmente
no uso. A identidade, dimensões e bounds da máscara fazem parte da verificação.
HQ, transparência, frações, máscaras parciais ou alteradas e falhas de guard usam
os fallbacks. O corpus exige igualdade final RGBA e metadados, com diferenças
intermediárias limitadas ao suporte exato dos clears futuros do D12. Máscaras
geradas válidas usam D2 como controle. A limitação adversarial herdada de D13 fica
documentada e seu fallback literal é conservado.

Q10 exige recompor o grafo Linux efetivo completo, incluindo o SVG já integrado,
conferir notices, deltas e fronteiras nativas/unsafe e revisar os advisories no
snapshot oficial retido, com data e cobertura explícitas. A disposição de
`ttf-parser 0.25.1` continua limitada ao F0 controlado, sob responsabilidade do
mantenedor e os gatilhos do ADR de fronteira. A revisão anterior de `0.14.1` fica
registrada como inconclusiva. A aprovação do novo build exige demonstrar qual
fonte é realmente resolvida.

## Alternativas avaliadas

| Alternativa | Resultado da avaliação |
|---|---|
| Manter a fonte canônica 0.14.1 | Conserva as pendências observadas de notice e orçamento |
| Resolver apenas o notice 0.14.1 | Ainda exige correção e ensaios de desempenho próprios |
| Novo upgrade upstream | Exige novas fontes e qualificação fora deste lote estreito |
| Override isolado ou AA isolado | Os controles D12P e D13 excederam o máximo de resposta |
| Perfil release ou otimização global | Altera o perfil e mais variáveis do contrato adotado |
| Integrar somente engine.rs | Omite a API modificada do tiny-skia e as correções de composição |

## Aceite, manutenção e retorno

### Features SVG e rustybuzz

A revisão do grafo atual encontrou `rustybuzz 0.20.1` via `resvg → usvg/text`,
com o aviso RUSTSEC-2026-0206 de falta de manutenção, sem faixa corrigida. O
produto alcança o parser SVG somente em `ox-ui/src/desktop/identity.rs`, função
interna que carrega os dois assets embutidos da assinatura. As inspeções
independentes dos consumidores e do XML identificaram apenas `svg`, `title`,
`g` e `path`, com o lettering já convertido em geometria.

Adotar `resvg` com `default-features=false` e `features=["raster-images"]` no fork
do renderer, retirar a inicialização de fontdb em `vector.rs` e usar as opções
disponíveis nesse conjunto. Isso retira a cadeia de shaping textual SVG que
alcança rustybuzz no executável. A comprovação usa as units compiladas e suas features: Cargo.lock e metadata conservam o superset que inclui a aresta opcional inativa `iced_renderer → iced_wgpu?/svg → resvg`. Essa presença documental recebe disposição explícita de dependência inativa; a ausência exigida é no grafo efetivamente compilado do produto. Não se apaga a entrada do lock nem se acrescenta outro fork para alterar os metadados.
O processamento de texto da interface por cosmic-text conserva seu contrato.

O fork passa a ter uma restrição explícita de suporte a elementos textuais SVG.
Os consumidores atuais usam contornos, e o aceite exige comparar ambos os assets
em 100%, 150% e 200%, com e sem filtro, pelo pipeline efetivo antes e depois da
mudança, com igualdade RGBA integral e rasters não vazios. Um SVG de texto de
controle documenta a restrição. A documentação de origem e alteração local
acompanha o vendor.

Um futuro carregador de SVG do usuário, API pública para SVG genérico ou asset
com `text`, `tspan` ou `textPath` exige reabrir esta decisão e selecionar suporte
de texto qualificado antes de integrar o consumidor. O resultado anterior do
build com texto habilitado fica preservado como controle. O build final recebe
novo grafo, checks, freeze e matriz nativa.

### Manutenção das dependências — VARREDURA r2 (2026-12-04)

A varredura estrita também julga o superset do lockfile. A disposição anterior
sobre uma aresta opcional inativa não resolve o aviso de manutenção de rustybuzz
nessa cobertura. Adotar o fork local `usvg 0.45.1` com troca real do shaping para
`harfrust 0.3.2`, já usado por cosmic-text, preservando a API geométrica, o recurso
`text` funcional e `ttf-parser 0.25.1` para métricas e outlines. A exceção vigente
de ttf-parser não muda. O perfil do produto continua sem texto SVG.

Este é um sucessor técnico da escolha de manter rustybuzz apenas como dependência
inativa: não se apaga a entrada do lock nem se adiciona um fork só para alterar
metadados. O código de shaping é substituído e a resolução Cargo remove o pacote
que deixa de ser necessário. Atualizar toda a pilha para resvg/usvg 0.48 exigiria
novas gerações de tiny-skia e kurbo e uma migração maior dos patches D14; desabilitar
uma regra ou uma feature apenas para esconder o pacote não é alternativa aceita.

O renderer usa kurbo 0.11.3 com as mesmas chamadas geométricas. O fork tiny-skia
usa PNG 0.18.1 com adaptação explícita de Cursor e buffer de saída verificado;
isso elimina miniz_oxide 0.8 sem alterar o pipeline de rasterização. Não há novo
unsafe próprio, novo backend, mudança do Iced, dos guards, perfis ou budgets.
O mínimo do fork usvg passa a Rust 1.82 por HarfRust; o produto mantém 1.99.1.

O aceite desta manutenção exige os gates Clippy/Deny e scanners vigentes, testes
funcionais de PNG e do shaping opcional, os oráculos F0 atuais, comparação RGBA
integral das duas assinaturas em 100/150/200% com e sem filtro e requalificação
nativa proporcional no mesmo corpus e limites. Logs, origem, deltas e limites
ficam na [revisão r2](../../sdd/tasks/VARREDURA-20261204/r2/dependencies/README.md).
Os gatilhos de manutenção e recuperação acima continuam aplicáveis; esta decisão
não amplia o suporte a consumidores SVG do usuário nem renova evidência histórica.

### Condições operacionais

O build dev normal é congelado antes de compilar testes nativos. A variante de
medição segue a geometria e o timer do protocolo F0, com cada delta identificado
e perfis, features e renderer confrontados com o dev normal. Jornadas do build
normal e a matriz instrumental fundamentam a ponte. Os registros discriminam
pixels observados, retorno do cliente, RSS amostrado e CPU por janela.

Aceitar a integração exige os ACs da task, os checks focados, os oráculos raster,
jornadas, doze células dentro dos limites adotados e parecer independente. O
fechamento do F0 também exige rever todas as suas cláusulas e a validade dos
inputs anteriores. Cobertura total própria e cobertura dos deltas locais são
relatadas com denominadores, exclusões e lacunas pertinentes ao contrato Q03.

O Ox assume a manutenção dos dois deltas locais. O mantenedor é responsável por
revisão mensal e pré-release, e por reabrir a decisão quando mudar o renderer,
toolchain, features, workload, host ou plataforma, surgir advisory aplicável ou
regressão, ou houver sucessor upstream qualificado que permita retirar os patches.

As bases dos arquivos editados são preservadas antes da integração. Retorno seguro
usa restauração condicional dos arquivos atribuídos, após conferir os bytes
atuais e conservar qualquer versão inesperada. A recuperação mantém evidências e
o estado de aceite correspondente ao build efetivo. A fonte anterior conserva
suas pendências Q08/Q10. A política de atualização adotada orienta futuros lotes.

Referências locais são o [ADR de fronteira F0](f0-boundary-20261102.md), a
[política de versões](version-update-policy.md) e a
[r5 experimental](../../sdd/tasks/FECHAMENTO-F0-20261201.md#revisão-r5--2026-12-01).
