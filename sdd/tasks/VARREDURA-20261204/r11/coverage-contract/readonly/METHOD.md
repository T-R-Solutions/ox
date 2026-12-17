# Contratos de cobertura

source.py.txt e source-preimage.py.txt são dados de origem. method.extract
recompõe somente reserve_evidence, parse_coverage_json quando presente,
run, o corpo init, a chamada final coverage, o loop de exports e as três
atribuições de consumo. Nenhum main/summarize inteiro é executado.

Os bindings e testes r8/r10 permanecem históricos. A alteração de run e
reserve_evidence exige estes inputs atuais, sem renovar os pins antigos.

method.load exige Python -B, fonte com hash vinculado e igualdade de
hash/bytes da projeção com AST recomposta. SourceFileLoader carrega
apenas current.py.txt ou preimage.py.txt, irmãos fixos de method.py;
bindings.json também é irmão fixo. Globals controlados são instalados
antes da carga. Leitura dos módulos selados é IO real.

controller.observe aceita bytes da fonte e payload, exit bruto, perfil
coverage/changed, filename, exceção ou bytes de substituição do caminho.
O controlador modela files, streams e filhos em memória. Pode-se observar
o descritor original separadamente do novo conteúdo do caminho. Não há
asserções ou vereditos no controlador. Preimagem não recebe kwargs de
validação que sua assinatura não possui; a função extraída é preservada.

coverage-format.json.txt é somente exemplo de formato UTF8/JSON. Seus
paths privados são strings inertes; não devem ser abertos ou seguidos.
O consumidor geral precisa data[0].totals objeto; o perfil changed precisa
files de objetos com filename identificável e summary objeto no item
solicitado. LCOV é outro formato e não passa pelo parser JSON.

NaN/Infinity/-Infinity são rejeitados como constantes não JSON; strings
iguais a esses textos permanecem válidas. O contrato não impõe unicidade
geral de chaves ou filenames: chaves repetidas mantêm a última ocorrência
de json.loads, e files preserva o primeiro filename solicitado.

Recibos registram o exit bruto. A conversão histórica de summarize para
exit1 após run não zero permanece. Erro de conteúdo é distinto do exit
nativo. Simulação não demonstra Cargo, LLVM nativo, Git, GUI, durabilidade
ou proteção contra todos os escritores do mesmo UID. O observador pode
extrair a fonte e construir seus próprios globals e oráculos.
