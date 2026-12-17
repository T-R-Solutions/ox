# Projeção e identidade de reutilização

Gate matrix-projection-owner.json exit0 precedeu a atribuição. Foram lidas
somente as onze fontes positivas da pré-análise e a função source_projection
da receita autorizada, por AST/texto; a receita e as fontes não foram executadas.
Nenhum pacote R12, evento, parecer, Git ou conteúdo vedado foi aberto.

projection.py é puro: nenhum acesso a arquivos, subprocessos ou fontes em import
ou nas APIs. A leitura do catálogo e dos bytes permanece responsabilidade da
receita em escopo permitido. O módulo importa somente a biblioteca padrão.

APIs:

- validate_catalog(catalog) valida shape version/records/counter_labels, onze
  identidades únicas, pins individuais e mapa de labels. Não retorna parecer.
- project_python(raw, record) retorna bytes após conferir pin imutável do record,
  hash da fonte, linha/hash anterior, rota/coordenadas/kind/forma AST e hash final.
  Edita somente linhas nominadas; não faz replace global. O chamador seleciona
  record por path exato e mantém raw idêntico quando não existe projeção nominal.
- project_label(description) usa o mesmo mapa SHA256 UTF8 descrição→label do
  catálogo. Descrição desconhecida retorna idêntica; tipo inesperado é rejeitado.
- qualify_reuse(existing_row, path, source_bytes, delivered_bytes, role,
  expected_source_sha=None) valida identidade relativa, hashes de origem/entrega,
  tamanho e papéis e devolve deep copy. Conserva role original/extras conhecidos;
  roles é a união ordenada sem duplicatas. Sem source_sha256 no row, o fallback
  ao sha256 só permite origem e entrega idênticas. Papel desconhecido falha.

Para importar somente este helper com a biblioteca padrão, usar
importlib.util.spec_from_file_location para projection.py, module_from_spec e
spec.loader.exec_module. Isso carrega o helper; nenhuma fonte projetada é
importada ou executada. Catálogo é objeto JSON com version=1, records e
counter_labels; o campo nominal de cada record é path.

COUNTER_LABELS e counter_labels têm exatamente:

| SHA256 da descrição UTF8 original | Label entregue |
|---|---|
| 22292191ac47f46b923cc79b3ab3a0195198d2cece28a74d8d419f2608a706e6 | receipt-location-group |
| 7fe3deeac8cc14c1ab6d1741759ebe3ac67d8e5fcf75eeaa0938d2f327a7e2b5 | machete-location-group |

O catálogo registra path, source_sha256, delivered_sha256 e, por edição,
line/before_sha256/delivered_line; ast_changes contém rota, posições antes/depois,
hashes dos valores e contexto qualificado. Não contém textos escalares originais
excluídos ou nomes dos atores. Todas as onze constantes originais foram
confrontadas com o catálogo para verificar essa ausência.

Os campos normalizados são somente docstring do módulo, valores das quatro chaves
qualificadas, keyword authorization da configuração gravada em configuration.json
e duas chaves de Counter ligadas ao mapa acima. O comentário é linha sem código
e AST idêntica. O restante da AST permanece idêntico após normalizar apenas esses
escalares. Não é classificação de risco nem aprovação dos consumidores, da
política ou dos efeitos operacionais dessas fontes.

Resultado final: projection-test-complete exit0,14 métodos unittest. Onze fontes
produziram exatamente os onze hashes entregues da pré-análise: doze linhas,
onze constantes e um comentário. Os negativos cobrem path/hash/linha/rota/campo,
formas AST, chave/keyword/Counter/chamada operacionais, edições duplicadas,
contagem compensada, rehash local até o limite dos pins e conflitos de reuse.
Uma verificação independente por coordenada normaliza apenas constantes
permitidas e compara o restante da AST. APIs foram exercitadas com file IO
bloqueado após carregar os inputs em memória.

projection-test-ruff-complete exit0, JSON vazio, dois nomes exatos com configuração
canônica e --ignore-noqa --no-fix --no-cache. Os argv completos e streams estão nos
recibos homônimos. A primeira execução Ruff apontou E701/E702 somente nos testes;
a normalização de layout, com AST inalterada, expôs I001/UP034, depois corrigidos.
Tentativas e duas versões documentais do teste foram preservadas sob o prefixo
projection-test-. Todas as execuções dos testes passaram. Nenhum bruto foi
sobrescrito. O primeiro teste direto apareceu também na ferramenta; as observações
arquivadas seguintes têm seus próprios argv/exits.

Limites: os pins são a âncora de origem escolhida; AST equivalente não autoriza
trocar a fonte. Uma fabricação conjunta de row e bytes, sem expected_source_sha
independente, não autentica origem externa. qualify_reuse não valida o significado
de projection/extras: a receita deve sempre rederivar a projeção declarada antes
de reutilizar. Nenhuma política, produto, receita ou registro foi editado e
nenhum aceite foi atribuído. Somente dois Python novos foram criados.
