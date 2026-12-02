# Parecer independente da preparação — 2026-12-01

Recebido do contexto `/root/persistence/verifier`, que atuou somente como
observador. O implementador foi `/root/persistence/implementer`. A coordenação
integrou os registros e consultou os notices oficiais.

| AC | Método e material | Oráculo | Resultado | Estado |
|---|---|---|---|---|
| AC-01 | Inspeção semântica de cases.json, corpus, referências, raw-binding e relatórios | ADR D2–D4 e protocolo comum histórico | 54 variantes preservadas, com fixtures, expectativas, barreiras, responsáveis e impeditivos. A contagem por caso é 6/6/6/1/8/8/14/5. | APPROVED |
| AC-02 | Conferência independente de raw, referências, revalidação, lock/archives, metadata integral, notices e ambiente | T009, ADR D4/D4-deps e spec | Falta notice aplicável de iced_tiny_skia, fixtures executáveis de efeitos/acks, admissão concreta e congelamento dos mecanismos. | INCONCLUSIVE |
| AC-03 | Confronto dos resultados com as condições de congelamento e revisão | ADR D3/D4-deps e spec | O pacote executável precisa de congelamento e observação adicionais antes de iniciar ensaios. | INCONCLUSIVE |

O verificador reconferiu 83 arquivos raw, 126130608 bytes, e a fórmula dos
82 payloads aritméticos. Conferiu referências, IDs e hashes canônicos dos quatro
corpus. As 195 linhas de revalidação correspondem aos estados-base e às
dependências esperadas; a alteração de oracle.bin afeta todos os checks.

A metadata integral foi inspecionada sem recomposição do comando Cargo.
A busca independente desde resolve.root confirmou 160 nós, sendo 159 registry,
com features e arestas iguais ao ledger. Foram reconferidos 264 checksums de
archives entre 272 entradas do lock. As oito ausências ficam fora do alvo Linux.

O verificador julgou sustentada a proveniência dos notices raiz para nove
subcrates Iced por manifests originais, VCS, workspace MIT e LICENSE das revisões
exatas. O HTTP 404 de iced_tiny_skia foi observado pela coordenação e inspecionado
pelo verificador como registro, sem nova consulta web.

Findmnt reobservado teve exit 0, XFS e 1018177708032 bytes disponíveis.
O valor registra espaço observado; a imposição do limite de 4 GiB permanece
uma condição do executor de ensaios.

Durante a revisão, foi identificado que metadata-3.json tem 790175 bytes.
A coordenação arquivou esses bytes em metadata-linux.json e atualizou os
ledgers. O verificador reconferiu a identidade da cópia e os apontamentos.
Depois de inspecionar todo o alcance, executou
`python3 -B sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/check.py` com exit 0.

As inspeções Python independentes terminaram com exit 0. Uma tentativa inicial
tratou estados estruturados como strings e retornou exit 1; o verificador
corrigiu a leitura e repetiu a inspeção. Essa falha pertenceu ao inspetor.

A retomada requer o notice restante, executáveis de efeitos/acks, receitas por
variante/corpus, hooks físicos com B4 após commit bem-sucedido, admissão concreta
limite/+1, build/configuração efetiva e protocolo de snapshots congelado.
O fechamento F0 e a revisão prévia condicionam os ensaios. O estado dos sete
ACs operacionais do produto e as decisões D5/D6 continuam sujeitos às suas
evidências próprias.
