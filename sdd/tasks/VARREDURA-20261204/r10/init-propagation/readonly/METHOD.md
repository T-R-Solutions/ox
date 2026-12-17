# Método de observação

As fontes atual e original são dados, nunca módulos importados. extract(source)
recompõe somente reserve_evidence, run e o corpo init por AST. O observador
pode comparar esses bytes com as duas projeções fixas e seus hashes.

load/bind exigem Python -B, conferem hash da fonte, hash da projeção e
igualdade byte a byte com a extração AST recomputada. SourceFileLoader
carrega somente init-current.py.txt ou init-preimage.py.txt, nomes fixos
relativos ao diretório deste método; os globals controlados são instalados
antes da carga. A leitura dos módulos selados e do manifesto é IO real.
A carga define funções; não executa init ou o módulo histórico inteiro.

memory_adapter.observe(source, responses) carrega a projeção qualificada
antes de simular init com respostas inteiras ou OSError fornecidos pelo
observador. Destinos, reservas, streams, snapshot, filhos, CPU e ambiente
são representados em memória; não há IO real durante a execução do ramo.
O retorno contém bytes, chamadas, streams, snapshot, resultado e exceção
capturada (OSError ou SystemExit). Outras exceções escapam do adaptador.
Para repetir sobre o mesmo estado, chamar state.namespace["init"]().

O observador deve examinar o modelo e pode construir seus próprios globals.
Não há asserções ou vereditos nos métodos. Hashes não autenticam origem
externa. Simulação não comprova processos nativos, sinais físicos,
durabilidade, concorrência entre UIDs, Cargo, Rustfmt ou GUI.
