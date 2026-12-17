# Revisão visual independente — rodada 1 (capturas r2)

Revisor: subagente em contexto novo, restrito por instrução ao pacote copiado fora do checkout
(objetivo visual e AC-01/AC-05, DESIGN.md, surfaces.md, skill `design-review`, 56 capturas da
rodada 2). Separação só por instruções (POL-10). Parecer transcrito integralmente abaixo.

## AC-01 (visual) — REJECTED

Método: inspeção visual das capturas nativas em tamanho real, seguindo design-review
(visual-quality + review-method), comparação do mesmo estado entre temas e tamanhos. Inputs:
acs.md, DESIGN.md (§2–§10, §14, successors), surfaces.md (S01/S12/S13/S14), 56 capturas.
Cobertura: todas as s01* (incl. row-focus e vazio), todas as s12 (6), s13-geral/teclado/
permissoes/preview de todos os temas e tamanhos disponíveis; amostras de modelos, agentes e
execucao (escuro 1600, AC 1024, claro 1600). Limites: sem zoom/medição de pixel (contraste e
tamanhos de fonte estimados); captura não prova travessia, tooltip nem tecnologia assistiva;
projeto do painel em s01 varia com o ponteiro. Observado: painéis acoplados, grades, árvore,
barra empilhada e rosca presentes em Claro/Escuro; nenhuma sobreposição; estados vazios e
indisponíveis honestos; defeitos abaixo.

## AC-05 (parte observável) — REJECTED

Foco visível em s01 (Abrir pasta…, linha focada), na árvore das páginas teclado/modelos/
agentes/permissoes/execucao e nos cartões de s13-preview; em s12 nenhum controle focado
visível; achado 1.

## Achados

1. Média (regra obrigatória §10/§14, "full perimeter") — s13-geral, 3 temas × 2 tamanhos:
   nenhum controle exibe foco.
2. Média (§5, §8, §9) — alto-contraste s12, s13-teclado, s13-execucao, s13-agentes: botões
   desabilitados (Instalar, Ativar, Desativar, Desinstalar, Editar atalho, Alterar prazo, Novo
   agente…) e itens "Em breve" da árvore com o mesmo brilho dos habilitados.
3. Média (AC-01, §2) — alto-contraste s01: ox-demo, site e notes com o mesmo glifo "</>" na
   grade, no painel e na legenda; tipo perdido.
4. Baixa (§3) — s13-permissoes: cadeado junto de "Não aplicada" sugere proteção ativa.
5. Baixa (§3) — s12: âmbar para integração ausente; chip "Não conectado ao desktop" quebra em
   duas linhas na coluna estreita a 1600.
6. Baixa — 1024 s01: rosca, legenda e "Abrir projeto" abaixo da dobra (rolagem disponível);
   caminho do painel quebra no meio de um número.
7. Baixa — s01-vazio: instrução para passar o ponteiro sobre projetos que não existem.
8. Baixa — s13: título e migalhas mudam de posição entre Geral e demais páginas; linhas de
   Permissões ≈23 px (abaixo de 28–32 de §7); grade "Papéis de referência" sem cabeçalho.
9. Baixa (estimativa) — s01: metadados em 11–12 px, abaixo da base de 13 em §6.

Divergência documental (sem severidade): Plugins como ícone na barra superior de S01 e coluna
de ações de ≈320/380 diferem do "Fixed sidebar/settings successor" (Plugins na área inferior,
280/210); requer atualização do contrato ou decisão explícita.
