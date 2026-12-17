# Execução do contrato de cobertura

A matriz r11 corrigida retornou0 antes da atribuição. A preimagem do backend
conserva SHA256 3d19b42ae6a24a2924ffa8d7355ce1e0e8ca4e1a38741f566e3f162e8e98d2a4.
As referências r8/r10 selecionadas foram copiadas byte a byte para esta pasta,
com origem/hash em preimages.json. Nenhuma fonte r8/r10 foi alterada e seus
bindings/testes dependentes do backend antigo permanecem históricos.

O backend atual tem parser compartilhado com perfis coverage/changed, UTF8/JSON
estrito contra NaN/Infinity/-Infinity e invariantes apenas dos campos consumidos.
Coverage exige raiz objeto, data não vazia com primeiro objeto e totals objeto.
Changed exige esse envelope, files de objetos com filename identificável e summary
objeto no primeiro item com filename solicitado. Campos extras são preservados.
Sem política nova de unicidade: chaves JSON repetidas mantêm a última ocorrência;
filenames repetidos conservam o primeiro item escolhido pelo consumidor anterior.

Somente destino JSON com perfil explícito usa x+b. Os demais destinos, logs e
recibos continuam xb. O recibo recebe e faz flush do exit bruto antes da validação.
Após filho0, o mesmo FD do destino é flush/seek/read; não há reabertura por caminho
ou regravação dos bytes. Erro de conteúdo lança ValueError com diagnóstico próprio,
conservando recibo0, stdout e log. Filho não zero não valida payload parcial e
retorna seu código bruto. Exceção conserva reservas próprias/parciais. Os dois
consumidores JSON posteriores reutilizam o parser. LCOV fica separado.

O loop histórico de summarize ainda converte run não zero em exit1: um filho7
retorna7 por run e fica7 no recibo, mas summarize conserva seu mapeamento para1.
Essa orientação foi confirmada antes dos controles; nenhum summarize/Git real
foi executado. As projeções contêm somente as definições necessárias, corpo init,
chamada final coverage, loop de exports e três atribuições do consumidor.

Resultados finais, com argv completo e streams nos arquivos homônimos:

| Observação | Exit | Resultado |
|---|---|---|
| strict-final-tests | 0 | 18 métodos unittest, cobrindo os dois perfis, parser/consumidor, FD, recibo/bytes, falhas, colisões, corridas, repetição, LCOV e init |
| strict-final-preimage | 1 | Dois métodos,31 payloads inválidos (14 coverage+17 changed),31 falhas esperadas e nenhum erro |
| final-ruff-all | 0 | Sete Python novos (incluindo duas cópias neutras) e backend, oito nomes absolutos; JSON vazio |
| readonly-final-qualification | 0 | Fonte/projeção/bindings de ambos os lados;16 invocações em memória,14 atuais e2 da preimagem; dois perfis e constantes não JSON, raw0/7, exceção, troca de caminho e streams |
| checks-qualification | 0 | Oito controles stub do executor: três colisões, corrida final de reserva, dois ancestrais, sucesso7 e exceção |

Tentativas anteriores preservadas: o primeiro teste direto teve três falhas no
harness de corrida, pois contabilizava também o stream concorrente como próprio.
Sua saída inicial apareceu apenas na ferramenta; initial-tests-replay captura
uma repetição daquela mesma fonte, e test_contract.attempt-01.py.txt conserva os
bytes. Corrigido o contador,17 métodos passaram; Ruff apontou B023/UP020 nos testes.
As closures e o open concorrente foram ajustados, com tentativa02 preservada.
Depois da borda JSON estrito,18 métodos passaram e a contraprova aumentou de25
para31 falhas. before-strict-constants/ preserva backend/projeção/bindings/teste e
todos os dez arquivos neutros anteriores. As qualificações foram repetidas somente
após alterações dos seus inputs, inclusive documentação/bindings de papéis.
Nenhum stream anterior foi sobrescrito.

O novo checks.py reserva stdout/stderr/recibo exclusivamente antes do subprocesso,
com preflight dos três destinos e lstat dos ancestrais. Corrida conserva o peer e
fecha descritores próprios sem iniciar filho. Não promete transação, durabilidade
ou proteção contra troca posterior por escritores de mesmo UID.

Pacote neutro atual: readonly/, dez arquivos exatos:

1. source.py.txt
2. source-preimage.py.txt
3. method.py
4. controller.py
5. current.py.txt
6. preimage.py.txt
7. bindings.json
8. coverage-format.json.txt
9. METHOD.md
10. material.json

material.json liga a origem canônica do backend aos arquivos de fonte/projeção
current/preimage com hashes explícitos e registra método/controlador pelo hash.
METHOD explica os limites e o caráter histórico de r8/r10. O exemplo de formato
tem1592bytes/SHA265740e7a3bc44528e2181ae06678b18435b18dc9b3766b687db478ab207356d;
seus paths são strings inertes, nunca seguidos. Não há outputs anteriores,
testes, parecer, identidades, atribuições ou este recibo no pacote neutro.

Transporte externo: copiar somente esses dez arquivos para uma pasta externa
qualificada, conferir seus hashes contra material.json e os pins da entrega,
aplicar arquivos0444/diretório0555 e fornecer a pasta como material readonly.
Usar Python -B e importar method/controller dessa pasta. O observador lê somente
os bytes de source.py.txt ou source-preimage.py.txt e fornece seus próprios globals
ou chama controller.observe; não deve abrir o checkout. O loader verifica fonte,
projeção e extração AST antes de SourceFileLoader de nomes irmãos fixos. Carga
dos módulos selados é IO real; os efeitos subsequentes do ramo são modelados.
Modos Unix não são prova de isolamento contra o proprietário; a configuração
efetiva do leitor continua sendo uma condição independente.

Bandit/Opengrep foram deixados para o agregado único da raiz, conforme coordenação.
Nenhum scanner pesado ou agregado foi executado por este lote. Sem main/import
histórico inteiro, Cargo, LLVM nativo, Git, GUI ou cache operacional. Os resultados
são execução/qualificação focal e não atribuem aceite ou validação nativa.
