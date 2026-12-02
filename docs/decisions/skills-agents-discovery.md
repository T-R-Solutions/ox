# Fonte única de skills em .codex/skills

- Data: 2026-11-30; corrigida em 2026-12-01
- Estado: adotada
- Task: `FLUXO-SDD-20261130`, revisão r3
- Escopo: localização física das skills e identidade estrutural em registros do SDD.

## Motivo e observação

O catálogo vinha de `.codex/skills`. A r2 moveu-o para `.agents/skills`; em 2026-12-01
o usuário corrigiu expressamente a localização desejada para `.codex/skills`.
Essa correção substitui a escolha da r2, preservando a observação de descoberta abaixo. A CLI 0.171.0 listou automaticamente marcadores das
duas fontes em processo novo; o mantenedor confirmou os dois marcadores no seletor de
uma sessão nova Codex Local da IDE. A fixture de descoberta foi
`/tmp/ox-skill-discovery-cnbqrjlk`. O resultado permite escolher uma fonte comum sem
atribuir à descoberta garantias de isolamento ou execução de skills.

## Decisão

Adotar `.codex/skills` como única fonte física do catálogo da
[GOV-04](../../sdd/constitution.md#governança-do-processo). Mover a árvore inteira
preservando bytes e atualizar somente consumidores vigentes numa aplicação coordenada.
Configuração e perfis de agente continuam em `.codex/`.

O validador identifica skills registradas por caminhos exatos de uma das duas fontes,
com nome válido e sufixo `SKILL.md`. Essa identidade serve à comparação de Skills lidas
e à exigência de `prompt`; a existência física dos itens é conferida na fonte nova.
Não reescrever registros anteriores nem remapear caminhos de inputs de evidência.
A resolução e os hashes de `sddtask.py` permanecem inalterados.

## Alternativas e consequências

Manter `.agents/skills`, a escolha da r2, descumpre a correção expressa do usuário. Duas árvores ou um symlink deixam ambiguidade de
origem e manutenção; reescrever históricos mudaria a proveniência. Foram descartados.

O catálogo precisa concordar com os diretórios novos. Um input histórico cujo arquivo
antigo deixou de existir continua ausente: igualdade de bytes no destino novo não
renova observação nem autoriza substituir o caminho registrado.

## Aplicação e revisão

O pacote de aplicação verifica hashes e tamanhos de todos os consumidores e skills,
rejeita destinos existentes e separa o patch textual do movimento integral. Divergência
antes do corte exige nova observação e pacote; após corte parcial, preservar os bytes
observados e reconciliar o manifesto, sem sobrescrever conteúdo inesperado.

Revisitar a decisão se uma versão nova da CLI ou da IDE deixar de descobrir a fonte,
se o inventário divergir ou se a leitura de registros anteriores perder compatibilidade.
A execução real e o aceite ficam no registro da task; a fixture não prova o corte real.
