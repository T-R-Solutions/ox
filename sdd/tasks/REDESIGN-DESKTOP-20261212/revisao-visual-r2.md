# Revisão visual independente — rodada 2 (capturas r3)

Revisor: novo subagente em contexto novo, mesmo protocolo da rodada 1, com o parecer anterior
no pacote para reverificação. Separação só por instruções (POL-10). Síntese fiel do parecer.

## AC-01 (visual) — REJECTED

Cobertura: 45 de 56 capturas (todas s01 e s12; s13-geral, teclado, permissoes e preview
completas; agentes 5/6; execucao e modelos 1/6). Limites: sem zoom/medição; quadro único por
estado; em s01 a 1600 o painel mostrava removed-project (ponteiro). Observado: composição
completa nos três temas, estados vazios e indisponíveis honestos, sem sobreposição; resta
não conformidade Média com a regra do sucessor 2026-12-12 (achado 2 residual).

## AC-05 (parte observável) — APPROVED

Perímetro de foco visível em todos os estados capturados (s01, árvore de s13 em todas as
páginas e temas, cartão de s13-preview, botão de navegação em s12). Ressalva N4.

## Achados anteriores

1 resolvido; 2 parcialmente (botões de ação sem contorno nos três temas, mas "Aplicar"
indisponível do rodapé e o cartão "Clonar repositório" mantêm contorno no Alto contraste;
alternador "Desligado" habilitado parece indisponível) — Média; 3, 4, 5, 7 e 8 resolvidos;
6 (rosca abaixo da dobra a 1024; caminho do painel quebra no número) e 9 (metadados ≈11–12 px)
persistem como Baixa. Divergência documental: DESIGN.md resolvido; a cópia de surfaces.md do
pacote ainda não tinha a seção de 2026-12-12.

## Novos achados (Baixa)

- N1: removed-project selecionado com "Abrir projeto" habilitado ao lado de "Leitura
  indisponível".
- N2: "Data desconhecida" quebra em duas linhas na coluna Aberto a 1600.
- N3: 1024 claro s01-row-focus: a coluna de ações aparece rolada ("Novo projeto" fora de vista).
- N4: s12 Alto contraste: foco do botão da barra é moldura clara fina, não o amarelo de foco.
