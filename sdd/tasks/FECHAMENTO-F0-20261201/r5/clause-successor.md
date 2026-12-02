# Sucessão das cláusulas F0 — revisão r5

Sucede a explicação dos documentos afetados em `../r4/clause-successor.md`.
Estados do produto permanecem separados do candidato D14 e os resultados r1–r4
permanecem preservados. Produto canônico usa 0.14.1; o experimento conserva fonte
qualificada 0.14.0 e tiny-skia 0.11.4 com os patches anteriores, sem pacote novo.
A r5 autoriza explicitamente um override dev de iced_tiny_skia para opt-level 3;
o perfil canônico, o ADR e os limites de aceite não mudam.

| Cláusula | Estado do produto | Observação r5 e alcance |
|---|---|---|
| F0-P01 | REJECTED | Fundação canônica inalterada. Correção D14 é experimental e não promove o candidato ao produto. |
| F0-P02 | INCONCLUSIVE | Notices do candidato iguais aos bytes qualificados de D12; notice canônico 0.14.1 continua aberto. |
| F0-P03 | APPROVED | Fontes e controles de runtime/host preservados; nenhuma fronteira ou protocolo novo. |
| F0-P04 | APPROVED | Persistência permanece adiada; nenhum ensaio iniciado por esta correção. |
| F0-P05 | INCONCLUSIVE | Aceite experimental, autorização e promoção continuam distintos. |
| F0-P06 | INCONCLUSIVE | D14 congelado separadamente; sem distribuição, promoção ou resolução de Q10 canônico. |
| F0-P07 | APPROVED | Adiamentos e escopo das extensões preservados. |
| Q01 | APPROVED | fmt/check/Clippy/metadata do candidato passaram. Workspace test final passou após falhas ambientais de quota e TMPDIR longo, com fonte/frozen inalterados. |
| Q02 | APPROVED | Replay independente de dezenove testes renderer: treze anteriores e seis adicionais. Testes nativos ignorados no agregado são observados pelas jornadas próprias. |
| Q03 | APPROVED | Denominador de cobertura canônica não mudou; corpus de terceiros não é porcentagem de cobertura do produto. |
| Q04 | APPROVED | Vinte RGBA iguais a D12, doze controles D2 e dezesseis metadados preservados. Negativos HQ, máscara adversarial, perfil isolado e AA isolado explicitados. |
| Q05 | APPROVED | Nenhum layout novo. Parecer visual anterior mantém seu recorte; testes técnicos não o renovam. |
| Q06 | APPROVED | Jornadas finais X11 e Wayland passaram; retorno de foco X11 tem zero diferenças RGB e delta zero. |
| Q07 | APPROVED | Jornadas mantêm sucesso/falha/stale/cancelamento/reap; não ampliam garantia sobre descendentes ou I/O cooperante. |
| Q08 | REJECTED | Produto mantém falha observada. D14 passou no piloto crítico com 99,350330 ms de resposta e 66,389477 ms de frame e nas doze células finais: X11 máximo 102,326516/69,312662 ms e Wayland 67,986930/48,765254 ms de resposta/frame; RSS/CPU passam em todas. Aceite experimental não promove o produto. |
| Q09 | APPROVED | Fixtures e sessões controladas, fontes preservadas. Separação por instruções não é sandbox; falhas do ambiente não são aprovadas como testes. |
| Q10 | INCONCLUSIVE | Grafo Linux de 213 pacotes com mesmas arestas/features/licenças normalizadas; notices candidatos preservados, sem atualização de advisories ou resolução canônica. |
| Q11 | APPROVED | Contratos e fixtures host/protocolo preservados; SDK e distribuição fora do escopo. |
| Q12 | APPROVED | Análise de impacto: 129 fontes backend iguais a D13 e somente perfil Cargo diferente de D12; seis helpers iguais. Nenhum novo benchmark backend/histórico alegado. |
| Q13 | INCONCLUSIVE | Evidência experimental não satisfaz promoção ou pendências do produto; F0 permanece aberto. |

O diagnóstico de 126 frames, incluindo vinte quadros pesados correlacionados,
atribui custo ao preenchimento de quads, por wall-clock aninhado, sem afirmar CPU
exclusiva. D14 preserva full-mask validation por uso e aplica o caminho LP opaco
apenas ao retângulo inteiro intersectado com suporte binário exato; bordas,
sombras, subpixels, transparência e HQ conservam seus caminhos aplicáveis.

Diferenças intermediárias só podem existir nos pixels que clears futuros exatos
sobrescrevem, como já permitido em D12; buffer final inteiro é comparado por bytes.
Máscara externa adulterada tem controle D13 literal, com divergência herdada D2
de um pixel provada separadamente; máscaras geradas válidas continuam contra D2.
Essa separação não amplia a área em que diferenças são permitidas.

Replays independentes executam binários frozen; patches e metadados são recompostos
ou inspecionados conforme o parecer. Não houve rebuild independente, novo download
ou auditoria externa do mantenedor. Fontes/archives/binários externos exigem retenção
dos caminhos identificados e não são reproduzíveis apenas pelos arquivos do checkout.
