# Parecer de revisão visual — rodada 1

Revisor independente em contexto novo (subagente), restrito ao pacote
`pacote-revisao-visual-r1.md`, aos renders do canvas e às capturas de `capturas/`.
Transcrição do parecer devolvido.

Estado: AC-01 REJECTED · AC-02 REJECTED · AC-05 REJECTED · AC-03 (parte visual) REJECTED.

Limite geral: os renders do oráculo foram capturados no meio de animações CSS (gráficos de
S01 e S12); dados de gráficos não são comparáveis, só moldura, eixos e posição.

## Achados

1. [Média] S12 demo, faixa de abas: falta a aba "T-128" do canvas; controle "›_" extra em
   (1580,87); ícone da aba Plugins azul (#437AAB) em vez de escuro (#323D4B).
2. [Média] S01 demo: inspetor mostra "dashboard-web" (seleção por hover do ponteiro em
   800,500) com linguagens e última sessão de ox; oráculo seleciona ox.
3. [Média] S13 Teclado: faltam "Pesquisar comando ou atalho", "Gravar atalho", "Todas as
   categorias", coluna de conflito e banner de conflito.
4. [Média] S13 Teclado: teclas agrupadas num único bloco ("Tab / Shift", "Enter / Espaço");
   canvas usa um bloco por tecla, ~20 px de altura (captura ~15 px).
5. [Média] S13 Permissões: faltam a seção "Pedidos" (Expirar, Notificar, Mostrar comando
   completo) e a coluna "Revogar".
6. [Média] S13 Execução (demo): linhas do canvas (Prazo padrão 10 min, Paralelismo,
   Variáveis de ambiente, Diretório de artefatos) substituídas; chip "Sempre · oráculo
   independente" em vez de "Sempre · regra da constituição".
7. [Média] S13 Modelos: faltam "Ao atingir o limite", legendas das linhas, coluna "Editar";
   campos sem seta e ícone do provedor; demo contraditória ("Conectado" × "Indisponível").
8. [Média] Painel de ferramentas na demo mostra "Sem provedor de diagnósticos" com status
   "Plugin Host 1.0 · 6 processos".
9. [Baixa] S13 Geral: densidade com 2 opções (canvas 3); "· candidato" nos temas; legendas
   diferentes; cartão selecionado com contorno 1 px claro (canvas 2 px #28679F); rodapé.
10. [Baixa] S13 tabelas: linhas 31 px (canvas 35); separadores em 2 px de meia intensidade;
    ícones dos agentes todos roxos; "Paralelo" alinhado à esquerda.
11. [Baixa] S12: cabeçalho do detalhe sem ícone; estrela de Sugeridos não dourada; barra de
    ferramentas comprimida (dev 143–212 × 155–226; Nova sessão 598 × 625); item selecionado
    do trilho em x 0–35 (canvas 4–41); linhas de sugestões 62 × 60.
12. [Baixa] Barra de ferramentas, abas e trilho 1 px menores; campos de busca ~3 px mais
    baixos; deriva vertical em S01 até 9 px.
13. [Média] Painel de ferramentas: estado vazio em caixa cinza sem glifo; botão indisponível
    com contorno; título solto em vez de cabeçalho de painel de 32.
14. [Média] S12 real: Instalar, Ativar e Desinstalar indisponíveis com três estilos, dois com
    aparência de ativos.
15. [Média] Escuro: "Marketplace" ~2,97:1 e "Restaurar esta página" ~3,15:1.
16. [Média] S12 1024×768: corpo de Sugeridos cortado, motivo do vazio invisível.
17. [Baixa] Claro: "Sem tarefa registrada" na linha selecionada ~3,9:1; "Em breve" e grupos
    da árvore ~4,4:1.
18. [Baixa] S01 demo: subtítulo de Novo projeto; "Sessões · 14 dias" com rótulos e sem grade;
    assinatura em vez do texto "OX" (não registrada).
19. [Baixa] S01 real: "Retomar sessão" com "Sem registro"; caminho elidido sem necessidade e
    em forma diferente no inspetor.
20. [Baixa] Pixels cinza isolados em s13-teclado (800,220) e real s01 (830,352).
21. [Baixa] S02: busca muda de posição entre S01 e S02; "Criar e abrir" com aparência de
    habilitado com campos vazios.

## Lacunas de evidência

S13 Teclado/Modelos/Agentes/Permissões/Execução em modo real; S02 e painel nos temas
Escuro e Alto contraste; S01 demo no estado do canvas; foco e tecnologias assistivas.
