# Retirada dos lockfiles standalone obsoletos

O relatório Trivy original apontava bytes 1.11.0 em
application/vendor/iced_tiny_skia-0.14.0/Cargo.lock. O root lock já tinha
bytes 1.12.1. Grype também inspeciona o diretório application inteiro; conferir
apenas o lock principal não demonstrava cobertura desse achado.

Foram retirados somente os dois Cargo.lock standalone de iced_tiny_skia e
tiny-skia. Ambos são bibliotecas excluídas dos membros do workspace e usadas
por patch path. Os manifests e os consumidores permitidos em application/crates
não usam esses locks nem lançam builds standalone. A execução focada de Cargo
metadata --all-features --locked --offline passou sem eles, com JSON byte-exato
ao observado antes da retirada. Não houve alteração do root lock, fonte de
produção, features, binários, política de scanner ou aceite histórico.

provenance.json registra paths, tamanho, SHA-256, retenção e limites da busca.
O lock tiny-skia é byte-exato ao membro do archive oficial já pinado. O lock
iced_tiny_skia permanece no blob Git nominal e2557db7a87312dd5e55b3beeb38b5ff10fdc9c7:
o identificador calculado dos bytes locais coincidiu com o objeto do path exato
no HEAD corrente. Não houve busca de histórico, enumeração global ou recuperação
do conteúdo do blob. O archive original iced_tiny_skia continua ausente, como
informava o notice anterior; não se inventou uma recuperação oficial.

Os notices atuais documentam ambos os arquivos removidos e sua recuperação.
Nenhuma nova cópia .lock foi adicionada ao checkout. Os relatórios e manifests
anteriores deste lote permanecem intactos; este diretório registra a observação
complementar. Trivy/Grype devem ser reobservados no recorte application completo;
este relatório não substitui esses scanners nem afirma seu resultado.

metadata-result.json guarda argv, ambiente, exit e identidade da saída inteira.
O JSON bruto de 1.728.768 bytes permanece fora da task por exceder 1 MiB, sem
truncamento. O diff check restrito aos dois locks/notices e a este diretório
terminou com exit 0. Não houve nova compilação ou execução gráfica.
