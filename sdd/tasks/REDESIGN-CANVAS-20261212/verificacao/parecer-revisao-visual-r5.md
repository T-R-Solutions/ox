# Parecer da revisão visual — rodada 5

Revisor independente (subagente de contexto novo), restrito à pasta do pacote
`revisao-visual-r5` (objetivo, skill de revisão, DESIGN.md, surfaces.md, oráculo e
capturas). Transcrição do relatório final.

**Resumo:** AC-01, AC-02 e AC-05 APROVADOS (13 achados Baixa). AC-03 REJEITADO por um achado
Médio: a página Execução e verificação no modo real não mantém as linhas do canvas.

## Estados por critério

| AC | Estado | Base |
|---|---|---|
| AC-01 | APROVADO | regiões, ordem, textos e ícones coincidem; larguras inspetor 382/381, coluna S12 336/336, lista 350, árvore 260, cabeçalho S13 36; linhas de S13 a ±1–2 px; diferenças cobertas pelas adaptações 3, 4, 7, 11, 12, 17, 18, 20 |
| AC-02 | APROVADO | barra de título 38, ferramentas 34, abas 30, trilho 46, status escura; ordem do canvas; deriva dos menus ≤ 2 px até Ajuda |
| AC-03 | REJEITADO | achado 1 (Média) |
| AC-05 | APROVADO | três temas legíveis (texto esmaecido 5,0–5,7:1 Claro, 6,2–7,3:1 Escuro, 9–12:1 Alto contraste); sem corte a 1024 px fora de regiões roláveis |

Limites: só imagens estáticas; teclado, foco e tecnologia assistiva não avaliados; gráficos do
oráculo em animação (adaptação 17).

## Achados

1. **Média** — S13 Execução, modo real: linhas do canvas ausentes (Verificar automaticamente,
   Invalidar verificação, Guardar histórico, Paralelismo, Variáveis de ambiente, Diretório de
   artefatos) e linhas fora do canvas (Verificação, Cancelamento, Tentativas, Sandbox). Viola
   surfaces.md ("Execution keep[s] the canvas rows… unavailable with its reason").
2. Baixa — marcador "Demonstração" fora da lista de adaptações e com dois estilos (seminegrito
   sem ícone em S01/S02; regular com ⓘ na bancada).
3. Baixa — S13: Importar/Exportar configurações em cinza em vez do azul de link do canvas.
4. Baixa — S13 Teclado: teclas de um caractere mais estreitas (≈20 vs ≈27 px); tabela sem linha
   selecionada.
5. Baixa — S01 inspetor: ícone de Última sessão ardósia em vez de roxo; pontos do "⋯" mais escuros.
6. Baixa — S01: campo de busca com 26 px em vez de 28.
7. Baixa — trilho: item ativo 36×36 em vez de 38×38.
8. Baixa — linhas fora da grade de pixel: separador da segunda aba, régua do rodapé da árvore,
   grade do gráfico de memória 2–3 px abaixo, faixa de abas do detalhe terminando em 318–319 vs 316.
9. Baixa — S12: borda escura no campo Pesquisar instalados (#7A8798 vs #B3C0CF).
10. Baixa — S12 Detalhes: ícone de página externa ≈5 px à direita e menor.
11. Baixa — barra de título: "development" com 3 px de deriva (adaptação 19 tolera 2).
12. Baixa — S02: cursor de texto sobre o início do placeholder.
13. Baixa — Alto contraste: faixa de boas-vindas quase igual à página, sem separação.

## Tratamento (rodada 6)

1 corrigido (linhas do canvas com valor real ou indisponível com motivo); 2 unificado e
registrado (adaptação 21); 3, 5, 6, 7, 9, 10 e 13 corrigidos; 4 teclas corrigidas, ausência de
seleção registrada (adaptação 22); 8 corrigido por medição (abas de 32, grade em unidades
inteiras, largura de texto medida nas abas); 11 reduzido a 2 px (adaptação 19); 12 registrado
(adaptação 23).
