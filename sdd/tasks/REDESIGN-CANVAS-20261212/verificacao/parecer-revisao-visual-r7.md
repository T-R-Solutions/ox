<!-- Relatório final do revisor visual independente, rodada 7, transcrito sem edição. -->

# Revisão visual independente, rodada 7 (capturas r9)

Revisor em contexto novo. Li somente o pacote review-pkg: acs.md, DESIGN.md (§3–§14, sucessor 2026-12-12, limites de implementação), surfaces.md (seção 2026-12-12), skill design-review com as referências e revisao-anterior.md. A separação foi garantida apenas por instrução. Não usei ferramenta de corte nem medição: as capturas foram vistas a 1:1.

## AC-01 (visual): APPROVED

- **Método:** inspeção a 1:1 conforme design-review (visual-quality, review-method). Comparei o mesmo estado entre temas e tamanhos.
- **Entradas:** 82 capturas nativas r9.
- **Cobertura:** 60 de 82 capturas.
  - Todas as 18 de s01* e todas as 12 de s12*.
  - Todas as 22 de s13-geral, preview, foco-aplicar, aplicado, cancelar-previa e foco-cancelar.
  - 8 amostras das demais páginas: modelos e teclado do Alto contraste (AC), permissões e agentes de Escuro e AC, execução e agentes do Claro.
- **Limites:**
  - Contraste e corpo de fonte foram estimados, e deslocamentos de 1–2 px não são verificáveis sem medição.
  - Há um quadro único por estado. A captura não prova a travessia nem tecnologia assistiva.
  - Não abri teclado/modelos/agentes/permissões/execução em todas as combinações.
- **Regras citadas:** sucessor 2026-12-12; §2 (tipografia e microcopy, numeração do pacote); §3 (domínio e estados de verdade, idem); §4; §7; §8; §10; §14.
- **Observado:**
  - Composição completa nos três temas e nos dois tamanhos: barra de contexto com Plugins e Configurações; grade agrupada (Fixados, Últimos 7 dias, Mais antigos) com caminho abreviado no meio a 1024; coluna de ações 380/320 com "Projeto selecionado"; grade de propriedades; barra empilhada e rosca.
  - Marcas próprias por linguagem (Rust, TS, Markdown, Python, TOML) e glifos por tipo de arquivo nos três temas.
  - S12 em 3 colunas a 1600 e em 2+1 a 1024; a aba ativa tem sublinhado sólido.
  - S13 com árvore fixa, migalhas, segmentado com marca de verificação e preenchimento, e rodapé Cancelar | Aplicar | OK. Aplicar fica sem contorno quando indisponível.
  - Estados vazios e indisponíveis são honestos: s01-vazio, removed-project, Plugin Host, provedores, agentes e políticas.
  - Não há sobreposição, texto essencial ilegível nem ação crítica cortada sem rolagem.
  - **Fluxo de cancelamento confirmado:** o s01 claro (1600 e 1024), capturado depois de s13-foco-cancelar, está claro. A prévia escura foi descartada.
  - Nenhum achado de severidade Média ou superior.

## AC-05 (parte observável): APPROVED

- **Método e cobertura:** mesmos de AC-01, restritos aos estados de foco declarados.
- **Regras citadas:** §10 (foco visível e não obstruído) e "Current implementation limits" (perímetro completo, distinto do marcador de seleção).
- **Observado:** há perímetro de foco nítido em todos os estados declarados:
  - "Abrir pasta…" e "Abrir projeto", com rolagem até o botão a 1024;
  - linhas focadas, com marcador lateral separado;
  - aba "Atualizações", enquanto Instalados continua ativa;
  - item da árvore em todas as páginas;
  - cartão de tema;
  - Cancelar, Aplicar e OK, em amarelo no AC e em azul-claro no Claro/Escuro.
- **Limite:** no Escuro, o foco em Cancelar e Aplicar difere do vizinho pelo tom e pela espessura da borda. É perceptível a 1:1, mas tem menos destaque que no AC. Fica como observação, sem severidade.
- **Ressalva:** N4, abaixo.

## Reverificação dos achados abertos

- **R2: presente, Baixa (§5/§8).** No AC, "Pesquisar plugins" desabilitado tem texto claro sobre preenchimento azul e parece um campo habilitado. No Claro e no Escuro está esmaecido. Evidência: 1600/1024-alto-contraste-s12*.
- **R3: presente, Baixa (§8).** No AC, os itens "Em breve" (Idioma e região, Notificações) e o texto dos botões indisponíveis têm brilho igual ao dos habilitados. Exemplos: Instalar…Desinstalar, Editar atalho, Adicionar provedor…, Aplicar indisponível. A distinção vem só do chip e da ausência de contorno. Evidência: AC s13-geral, s13-teclado 1024, s13-modelos 1600, s12.
- **R4: presente, Baixa (§3/§4).** A barra lateral das faixas "Não disponível nesta versão" e "Personalização indisponível" é amarela no AC e sugere alerta. Evidência: AC s13-modelos 1600, s13-permissoes 1024, s13-teclado 1024.
- **6: presente, Baixa (§7).** Dois sintomas, nos três temas:
  - Em 1024 s01, a rosca e a legenda ficam cortadas pela borda inferior: "Python" é encoberto pela barra de status.
  - O caminho no painel quebra dentro do número ("…17970858150796691 / 010/ox-demo").
  - A rolagem está disponível.
- **9: presente, Baixa (estimativa, §6).** Os caminhos da grade, os cabeçalhos de coluna e o texto "Proporção por tamanho…" parecem ter 11–12 px, abaixo da base de 13.
- **N4: presente, Baixa (§10, perímetro na cor de foco).**
  - Em s12 no AC, o botão de recolher/expandir focado mostra moldura clara fina, não o amarelo usado em todos os outros focos. No Claro e no Escuro a moldura é branca.
  - Novo dado: s12-foco-aba mostra o mesmo botão sem moldura. O foco é, portanto, distinguível, mas inconsistente com a cor de foco do tema.
- **N7: não reproduzido a 1:1 (provável resolução, não medida).**
  - A 1024, "Desinstalar" quebra de linha alinhado a "Instalar" e ao texto do painel.
  - "Abrir projeto" e "Ler novamente" aparecem com a mesma altura e a mesma linha de base.
  - Não há medição de pixel para confirmar.
- **N8: presente, Baixa (§7).** Em s12 a 1024, nos três temas, Extensões termina por volta de y≈447 e Detalhes por volta de y≈489, apesar de estarem na mesma linha.

## Novos achados

Nenhum de severidade Média ou superior. Ficam observações sem severidade:

- **Rolagem do Explorador em s12-foco-aba a 1024:** a travessia por Tab deixou o Explorador rolado, e "Criar tarefa" aparece parcialmente sob o cabeçalho "EXPLORADOR". É uma posição de rolagem legítima e recuperável.
- **Marcador de seleção no AC:** o marcador da linha selecionada em s01 é amarelo, a mesma cor do foco. A geometria é distinta (barra lateral contra perímetro), o que DESIGN admite.
- **Mantidas das rodadas anteriores:**
  - em s01-indisponivel, a propriedade "Branch" mostra "Pasta indisponível";
  - o diagnóstico do sistema aparece em inglês ("No such file or directory (os error 2)") dentro da explicação localizada;
  - "Restaurar padrões" sem contorno no Claro padrão e com contorno quando a preferência foi alterada, o que é coerente.

## Síntese

- **AC-01:** APPROVED.
- **AC-05 (parte observável):** APPROVED.
- **Abertos, todos Baixa:** R2, R3, R4, 6, 9, N4 e N8.
- **N7:** não reproduzido a 1:1; confirmar exige medição.
- **Fluxo de cancelamento:** visualmente confirmado (o s01 claro voltou claro).
- **Fora do alcance desta revisão:** tecnologia assistiva e travessia real.
