# Correção dos links transportados

A interpretação por origem resolve 106 das 107 ocorrências publicadas em 31 documentos. Setenta links usam a origem lexical comprovada da cópia, 22 fragmentos usam a seção canônica por ocorrência e 14 localizadores históricos usam contrapartes de bytes exatos. Os documentos históricos conservaram os seus hashes.

O campo opcional `links` do mapa contém `line`, `target`, `destination` e `sha256`. A resolução confere o snapshot inteiro, a ocorrência, o arquivo de destino e seu digest. A âncora é conferida no Markdown de destino e o localizador `:linha` precisa existir nos bytes preservados. Metadados ausentes, duplicados ou adulterados continuam falhando. Os fragmentos locais das cópias seguem o contrato anterior.

Os 36 testes focados passaram. Dois casos positivos novos falharam na preimagem, demonstrando a regressão original. Ruff passou. O Bandit sem baseline observou os mesmos três alertas baixos na preimagem e no código atual, sendo um import B404 e duas chamadas B603 preexistentes. A primeira tentativa tinha três B108 adicionais em dados de teste com `/tmp`; a análise confirmou que os casos exigem somente sintaxe de caminho absoluto e os três literais foram substituídos por caminhos absolutos genéricos explícitos. As expectativas e os ramos exercitados conservaram o mesmo alcance.

A ocorrência residual cita a projeção histórica de `r5/focused-controls/machete-native-assessment.json`, com 291 bytes e SHA-256 `70be457cfb5cef5077900e163f2289f648384785d04f86a5fe3b2512d6e9a487`. Os quatorze destinos temporários foram consultados por seus nomes exatos e estavam ausentes. Treze membros tiveram recuperação de contrapartes versionadas vinculadas aos mesmos digests. A projeção residual continua falhando até os bytes ou sua receita qualificada serem recuperados.

`result.json` e `target-provenance.json` contêm as identidades e os vínculos; `changes.diff` conserva o delta dos três arquivos alterados. Os comandos nativos, códigos e saídas estão em `execution-v2`, e a primeira tentativa permanece em `execution`. A execução limitou-se aos testes e documentos nominais, sem conferir a árvore inteira.
