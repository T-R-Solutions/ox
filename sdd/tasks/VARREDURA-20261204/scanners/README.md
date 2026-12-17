# Observações focadas dos scanners

`commands.json` registra argv efetivos reconstruídos, imagem e versão, inputs
copiados por path/SHA-256, resultado e localização/SHA do relatório nativo.
Os relatórios adjacentes preservam os bytes dos arquivos indicados nesse recibo.
Os paths temporários do recibo identificam a execução, não são dependência para
ler os relatórios arquivados. Esta coleta é observação da execução, não parecer
independente de aceite.

Ruff/Bandit: três Python modificados, zero ocorrências no argv absoluto do runner.
Malware: README/notice/workflow upstream delimitados, uma ocorrência histórica e
zero atuais. Trivy/Grype: vulnerabilidades no Cargo.lock atual, zero ocorrências;
Trivy inventariou 345 pacotes, incluindo bytes 1.12.1. OSV: mesmo lock e cobertura
all-packages, uma ocorrência rustybuzz 0.20.1/RUSTSEC-2026-0206. Opengrep: seis
fontes enumeradas, duas ocorrências exec/compile nos scripts históricos D14.
Gitleaks: arquivos novos delimitados, zero; os 195 resultados anteriores e o
histórico Git não foram executados por essa coleta.

Clippy/Deny conservam os exits de falha 101/2 e duplicidades kurbo/miniz_oxide.
O recibo RustSec continua expirado; não houve renovação de dataset nem dispensa
por idade. Nenhuma dessas observações equivale à verificação completa.
