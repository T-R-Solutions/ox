# Revisão visual — rodada 1

## Objetivo visual

Pedido do usuário (literal): "as telas devem ser assim - <canvas> e atualmente estão assim [imagens].
Refatore para ficar como deve ser. Após concluir, faça uma análise criteriosa, e se não estiver
igual, refaça, até ficar igual".

Esclarecimentos do usuário: escopo = shell (barra de título com menus, barra de ferramentas,
trilho de ícones, abas, barra de status) + telas existentes (Tela inicial S01, Novo projeto S02,
Plugins S12, Configurações S13/S14); dados = somente reais no uso normal, com a mesma estrutura
do canvas e estados vazios/indisponíveis; um modo de demonstração rotulado carrega os dados do
canvas para comparação 1:1.

Oráculo: canvas "Ox — Redesign v3 (desktop)", versão `1797076554-866b`, renders em `oraculo/`
(1600 px de largura): Main = S01; Plugins = S12 (inclui o chrome da bancada); CfgGeral,
CfgTeclado, CfgModelos, CfgAgentes, CfgPermissoes, CfgVerificacao = páginas de S13.
S02 não tem artboard no canvas.

## Critérios (ACs com parte visual)

- AC-01: S01, S12 e S13 (seis páginas) em modo de demonstração correspondem ao canvas | método:
  capturas nativas a 1600×1000, tema Claro, escala 1, comparadas lado a lado com o render do canvas
  na mesma largura | esperado: mesmas regiões, ordem, textos, ícones, cores e proporções; diferenças
  só nas adaptações registradas abaixo; nenhum achado de severidade média ou superior.
- AC-02: chrome da bancada corresponde ao canvas | método: capturas nativas de S12 com e sem o
  painel de ferramentas | oráculo: `oraculo/Plugins.png` | esperado: barra de título 38, barra de
  ferramentas 34, abas 30, trilho 46, barra de status escura, menus e controles na ordem do canvas.
- AC-05: S02 e o painel de ferramentas usam a linguagem visual do canvas e os três temas permanecem
  legíveis | método: capturas de S02, S12 com painel e S01/S12/S13 nos temas Escuro e Alto
  contraste | oráculo: DESIGN.md e `oraculo/` | esperado: campos, botões, cabeçalhos e cores do
  canvas; sem corte, sobreposição ou texto ilegível.
- AC-03 (parte observável em captura): sem demonstração, nenhum dado fictício; o que não existe
  aparece vazio ou indisponível com motivo.

Regras: RQ-01 — "Toda task visual registra fonte/versão, superfícies afetadas, o que foi
adotado/adaptado/adiado e a verificação nativa." RQ-02 — "Dados de demonstração ficam separados
dos dados do projeto do usuário e do aceite nativo." POL-09 — "desconhecido não é zero."
Composição e papéis visuais: `DESIGN.md`, `surfaces.md`.

## Capturas nativas (X11 via Xwayland, escala 1, renderizador tiny-skia)

Todas conduzidas só por teclado; o anel de foco visível em um controle é o foco de teclado atual.
- `capturas/demo-1600x1000/`: `OX_DEMO=1`, tema Claro. s01, s02, s12, s12-dock (painel de
  ferramentas aberto em Problemas), s13 (Geral e aparência), s13-teclado, s13-modelos,
  s13-agentes, s13-permissoes, s13-execucao.
- `capturas/real-1600x1000/`: sem demonstração, histórico com 3 projetos-fixture locais
  (ox-demo fixado, site, notes). s01, s01-vazio (sem histórico), s02, s12, s12-dock, s13; temas
  Escuro e Alto contraste: s13-escuro, s12-escuro, tema-escuro (= S01), s13-contraste,
  s12-contraste, tema-contraste (= S01).
- `capturas/real-1024x768/`: s01, s02, s12, s13 sem demonstração.

## Adaptações registradas (diferenças esperadas)

1. Modo real: só dados reais; agentes, sessões, provedores, plugins e métricas aparecem vazios ou
   indisponíveis com motivo. A comparação 1:1 é feita no modo de demonstração.
2. S01 real agrupa por tempo decorrido ("Fixados", "Últimas 24 horas", "Últimos 7 dias", "Mais
   antigos"), sem fuso horário; a demonstração usa os grupos do canvas.
3. Atalhos inexistentes saem dos placeholders: "Filtrar recentes" (sem Alt+F), "Pesquisar
   configurações" (sem Ctrl+E).
4. S13: categorias sem página nesta versão ficam esmaecidas com "Em breve"; tema "Seguir o
   sistema" omitido; cor de destaque única; fontes e zoom somente leitura; controles de
   integração inexistente aparecem como valores informativos; partes do canvas que dependem de
   integração (gráfico de consumo, formulário do agente selecionado, barras de mediana dos perfis,
   controles editáveis de oráculo) são substituídas por linhas informativas. A página Teclado
   lista os atalhos reais da versão nos dois modos. O controle "Aplicando em" mostra
   "Esta sessão"/"Projeto" no modo real (preferências valem só na sessão).
5. S12: coluna lateral com 336 px (largura renderizada do canvas).
6. Iniciais do perfil: "RB" na demonstração; no modo real, da conta do sistema.
7. Rótulos de grupo em caixa alta sem espaçamento entre letras (o toolkit não oferece).
8. O canvas só define o tema Claro; Escuro e Alto contraste usam valores derivados.
9. S02 sem artboard: segue o cabeçalho de S01 e os campos do canvas.
10. Explorador rotulado recolhido por padrão (como no canvas) e reaberto pelo trilho.

## Severidade (workflow)

Crítica — impede concluir a tarefa principal ou oculta informação essencial; Alta — compromete
ação essencial ou leitura necessária, com recuperação restrita; Média — prejudica leitura,
hierarquia ou operação de parte do fluxo, com recuperação disponível; Baixa — defeito localizado
com impacto limitado. Média ou superior, ou não conformidade com regra obrigatória ⇒ REJECTED no
AC afetado.

## Parecer esperado

Por AC: método, inputs, cobertura e limites, regra citada, observado e estado (APPROVED /
REJECTED / INCONCLUSIVE). Cada achado: superfície/estado, evidência (arquivo e região), impacto e
severidade. Compare região por região (título/chrome, cabeçalhos, listas/tabelas, painéis
laterais, rodapés, barra de status) entre captura e oráculo na mesma largura.
