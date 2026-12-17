# Revisão visual independente — rodada 6 (capturas r8)

Revisor: novo subagente em contexto novo, mesmo protocolo, rodadas anteriores no pacote.
Separação só por instruções (POL-10). Síntese fiel do parecer.

## AC-01 (visual) — APPROVED

Método: capturas nativas a 1:1 (sem zoom ou medição), design-review, comparação do mesmo
estado entre temas e tamanhos. Inputs: acs.md, DESIGN.md (§2–§10, §12, §14, sucessor
2026-12-12, limites de implementação), surfaces.md (seção 2026-12-12), 62 capturas.
Cobertura: 52 de 62 (todas s01* e s12; s13-geral, teclado, permissoes e agentes 6 de cada;
s13-preview 4; s13-aplicado 4; amostras de execucao e modelos). Limites: contraste e corpo
estimados; quadro único por estado; sem captura do botão de navegação de s12 sem foco.
Observado: composição completa nos três temas e dois tamanhos; coluna 380/320; grade agrupada
com caminho abreviado; marcas próprias por linguagem; S12 em 3 colunas a 1600 e 2+1 a 1024
com sublinhado na aba ativa; S13 com árvore fixa, migalhas e rodapé Cancelar | Aplicar | OK;
sem sobreposição nem corte de ação crítica; estados vazios e indisponíveis honestos; nenhum
achado Média ou superior.

## AC-05 (parte observável) — APPROVED

Perímetro de foco em "Abrir pasta…", linhas focadas (marcador distinto), árvore em todas as
páginas e temas, cartão de tema, OK em s13-aplicado e botão de navegação de s12. Ressalva N4.

## Reverificação

N6 resolvido (perímetro amarelo nítido no OK do Alto contraste). Presentes, Baixa: R2, R3,
R4, 6, 9, N4.

## Novos achados (Baixa)

- N7 (§7): primeiro botão de grupos de ação (Instalar; Abrir projeto) ≈2 px deslocado em
  relação aos vizinhos; a 1024 "Desinstalar" quebra ≈2 px à esquerda de "Instalar".
- N8 (§7): s12 a 1024 — Extensões e Detalhes na mesma linha terminam em alturas diferentes.

Observações sem severidade mantidas: "Branch" mostra "Pasta indisponível" em
s01-indisponivel; diagnóstico do sistema em inglês dentro da explicação localizada;
"Restaurar padrões" coerente com o estado.
