# Revisão visual independente — rodada 3 (capturas r4)

Revisor: novo subagente em contexto novo, mesmo protocolo, com as rodadas anteriores no pacote.
Separação só por instruções (POL-10). Síntese fiel do parecer.

## AC-01 (visual) — REJECTED

Cobertura: 46 de 58 capturas (todas s01* e s12; s13-geral 6, s13-preview 4; amostras de
teclado, permissoes, agentes, modelos e execucao). Observado: composição presente nos três
temas, coluna de ações 380/320 conforme o contrato, S12 em 3 colunas a 1600 e 2+1 a 1024, sem
sobreposição, estados vazios e indisponíveis honestos. Rejeição só pelo achado R1 (Média).

## AC-05 (parte observável) — APPROVED

Perímetro de foco visível em "Abrir pasta…", linhas focadas (com marcador de seleção distinto),
árvore de s13, cartão de tema e botão de navegação de s12. Ressalva N4.

## Achados anteriores

2 residual resolvido (Aplicar e Clonar sem contorno quando indisponíveis; "Desligado"
contornado); N1, N2 e N3 resolvidos; divergência documental resolvida; achado 8 resolvido.
Persistem como Baixa: 6 (rosca abaixo da dobra a 1024; caminho do painel quebra no número),
9 (metadados ≈11–12 px), N4 (foco claro, não amarelo, no botão de navegação no Alto contraste).

## Novos achados

- R1 (Média, §4 "selected item plus a solid marker", §2, §8): segmento selecionado de Densidade
  sem marcador; polaridade do preenchimento invertida entre Claro e Escuro; no Alto contraste
  os dois segmentos são indistinguíveis.
- R2 (Baixa, §5/§8): "Pesquisar plugins" desabilitado parece indisponível no Claro/Escuro e
  habilitado no Alto contraste.
- R3 (Baixa, §8): itens "Em breve" com o mesmo brilho dos habilitados no Alto contraste (chip
  textual presente).
- R4 (Baixa, §3/§4): barra lateral amarela das faixas informativas no Alto contraste.
- R5 (Baixa, §2): coluna Estado alinhada à direita em "Papéis de referência" e à esquerda em
  "Políticas por capacidade".
