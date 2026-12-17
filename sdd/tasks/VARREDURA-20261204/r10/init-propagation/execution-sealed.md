# Transporte selado e executor focal

Retorno à análise após integração identificar execução manual na versão anterior
do método. O adendo/matriz matrix-adendum-corrected.json, exit0, autorizou a troca
por SourceFileLoader/exec_module de duas projeções fixas, sem importar o backend
inteiro. O backend conserva SHA256
3d19b42ae6a24a2924ffa8d7355ce1e0e8ca4e1a38741f566e3f162e8e98d2a4.
O teste r8 também não recebeu nova alteração nessa retomada.

manual-exec-preimage/ preserva onze versões anteriores por bytes, com hashes e
mapeamento em preservation.json. As tentativas intermediárias do novo método,
harness e exportador têm sufixos .txt. Nenhum stream bruto foi sobrescrito.

O método recomputa a extração AST e verifica fonte/projeção por hashes antes de
carregar init-current.py.txt ou init-preimage.py.txt. Globals controlados são
instalados antes da carga, preservando os metadados dunder do loader. Python -B
é obrigatório. Os nomes dos módulos e do manifesto são fixos, relativos ao
próprio diretório do método; nenhuma chave do manifesto vira caminho livre.
Carregar módulos selados e seus bindings é IO real. O ramo init é executado
com filesystem, ambiente, plataforma e filhos modelados em memória.

Pacote neutro final: readonly-sealed/, dez arquivos, com material.json contendo
os hashes finais. Inclui fontes atual/original, duas projeções fixas, extrato,
bindings, dois métodos e documentação. Não inclui resultados, testes, parecer,
identidades ou atribuições de itens. readonly/ é a tentativa anterior selada,
preservada; não é o pacote final para observação.

Resultados finais, com argv e streams nos arquivos homônimos:

| Execução | Exit | Observação |
|---|---|---|
| sealed-final-current | 0 | Oito métodos focais |
| sealed-final-regression | 0 | Oito métodos r8 em projeção fixa |
| sealed-final-preimage | 1 | Quatro falhas esperadas de propagação, sem erro |
| sealed-final-ruff | 0 | Seis métodos operacionais, JSON vazio |
| sealed-ruff-final | 0 | Oito arquivos: seis métodos, backend e teste r8 |
| sealed-readonly-qualification | 0 | Bindings/ASTs das duas fontes e cinco casos atuais; leituras Path restritas a bindings/projeções irmãs; streams fechados e repetição preservada |
| capture-stable-final | 0 | Quatro métodos de preservação do executor |
| capture-stable-preimage | 1 | Quatro falhas esperadas, sem erro |
| capture-stable-ruff | 0 | Seis métodos atuais, JSON vazio |

Falhas preservadas: sealed-01-regression terminou com ImportError porque os
metadados __name__ do harness sobrescreveram os do loader. Filtrar metadados
dunder corrigiu o transporte; essa tentativa não validou a regressão. Ruff de
sealed-02 apontou B007 no nome da variável usada após o loop; foi substituída
por lookup explícito da variante. A primeira contraprova ampliada de capture
registrou quatro falhas e um NotADirectoryError: o teste foi ajustado para
aceitar ambas as rejeições válidas de ancestrais, mantendo a exigência de zero
filho. A corrida passou a interceptar os modos x e xb; a contraprova final
expõe execução indevida anterior à reserva sem erros de infraestrutura.

Um novo retorno à análise, com matrix-executor.json exit0, corrigiu run_checks:
preflight e reserva exclusiva de stdout, stderr e recibo antes do filho;
conferência lstat de HERE/ancestrais; ausência de flag Opengrep incompatível.
O controle de corrida cria um recibo concorrente entre preflight e open xb:
zero filhos, bytes do concorrente intactos e descritores próprios fechados.
Não há promessa de transação ou proteção contra troca posterior por mesmo UID.

Duas tentativas de shell falharam antes de executar por quota do mount sintético
da sandbox, exit101. Esses diagnósticos apareceram somente nos retornos da
ferramenta; não há streams locais arquivados dessas tentativas. A geração
inicial selada foi executada com aprovação. Uma chamada posterior aguardando
aprovação foi abortada, sem session_id ou prova de execução. Após a recuperação,
os testes e controles acima executaram na sandbox padrão.

Pendências: Bandit e Opengrep focais não foram executados nesta retomada,
conforme pausa de carga da coordenação durante a janela GUI. Inspeção AST dos
seis métodos não encontrou chamadas diretas a exec/eval/compile; isso não
substitui os scanners pendentes. O runner contém somente os argumentos
nominais, sem baseline nova ou alteração de política.

inputs-sealed-stable.json lista hashes finais e todos os dez novos Python
canônicos, incluindo os dois pares de cópias dos métodos neutros. Não houve
Git, main histórico, Cargo, Rustfmt, GUI, cache operacional ou scan agregado.
São resultados de execução/qualificação focal, sem atribuição de aceite.
