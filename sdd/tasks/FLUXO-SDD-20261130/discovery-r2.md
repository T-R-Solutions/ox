# Descoberta na IDE — complemento r2

Em 2026-11-30, a raiz perguntou ao mantenedor sobre o seletor **+ → Skills** de uma
sessão nova **Codex Local** no projeto descartável `/tmp/ox-skill-discovery-cnbqrjlk`.
A resposta explícita do mantenedor foi: **“Aparecem os dois marcadores”**.

Os marcadores do fixture são `ox-probe-agents`, sob `.agents/skills`, e
`ox-probe-codex`, sob `.codex/skills`, conforme [a sondagem original](discovery.md).
Esta é observação humana do seletor da IDE, comunicada à raiz; não é inferida da
documentação nem da existência dos arquivos. Não houve pedido ao agente para ler
manualmente os SKILL.md. Não há captura de tela anexada a esta observação.

Em conjunto com o app-server novo da CLI 0.171.0 já registrado, os dois clientes
observaram os dois caminhos no fixture. Isso qualifica a descoberta para o corte
planejado; não demonstra migração, compatibilidade dos registros ou descoberta de
outras versões/clientes.

A raiz confirmou `.agents` e `.codex` montados somente leitura no sandbox atual.
O preparo ocorre numa fixture; aplicar o pacote na árvore real exige o mecanismo
de escrita autorizado, com conferência das bases e destinos antes da mutação.
