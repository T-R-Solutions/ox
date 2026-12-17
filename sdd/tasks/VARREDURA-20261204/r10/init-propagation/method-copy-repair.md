# Correção da cópia intermediária

Após o agregado apontar B007 em readonly/readonly_method.py, a reanálise e a
matriz matrix-method-copy.json exit0 precederam esta correção. O método e seu
material.json anteriores foram preservados integralmente em dois arquivos
.txt novos, com hashes em method-copy-preimages.json. Nenhum Python foi
renomeado, removido ou excluído do corpus.

Somente readonly/readonly_method.py foi alinhado ao método final já testado;
somente sua linha de hash/tamanho foi atualizada em readonly/material.json.
Os demais arquivos dessa cópia, o backend e readonly-sealed ficaram intactos.
Como resultado, método e manifesto das duas cópias agora coincidem por bytes.

Inspeção dos seis métodos operacionais top-level e do teste r8 não identificou
consumidor da cópia readonly/. Os testes usam o método top-level e o exportador
produz explicitamente readonly-sealed/. A busca nominal, com argv e streams em
method-copy-consumers.*, retornou exit1 sem correspondências para caminho
readonly/ ou literal readonly. Essa conclusão tem o alcance desses sete
arquivos; não foi executada busca global no repositório. A cópia intermediária
foi carregada somente pelo controle focal explícito desta correção.

Ruff com dez nomes absolutos, sem cache/fix e com configuração nominal:
method-copy-ruff exit0, JSON vazio. A lista de dez Python permaneceu idêntica
à lista anterior. O agregado de 290 fontes cabe à raiz e não foi repetido aqui.

method-copy-qualification e method-copy-final-qualification retornaram exit0.
Ambos recompuseram fonte/extrato, verificaram todos os bindings e executaram
cinco casos atuais e a observação do original, preservando streams fechados,
repetição recusada e leituras Path limitadas a bindings/projeções irmãs. A carga
dos módulos selados continua sendo IO real, distinto da execução em memória.

O backend conserva SHA256
3d19b42ae6a24a2924ffa8d7355ce1e0e8ca4e1a38741f566e3f162e8e98d2a4.
O manifesto final de cada cópia tem SHA256
9ada462edabeec0f8f0670b70e2bb075c397ca516c91090b69caae38f243fa31.
inputs-method-copy-final.json contém os pins sucessores; os anteriores continuam
preservados. Nenhum agregado, scanner pesado ou atribuição de aceite foi feito.
