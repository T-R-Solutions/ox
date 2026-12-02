# Parecer independente pós-corte — FLUXO-SDD-20261130 r2

**O corte real satisfaz AC-03.** A reobservação direta saiu 0: os 17 consumidores
correspondem aos postimages aprovados em SHA-256, tamanho e modo; as 31 skills e
seus 186 arquivos em `.agents/skills` correspondem integralmente à árvore anterior
nesses três atributos. `.codex/skills` está ausente e não há symlinks na fonte.
O catálogo canônico corresponde exatamente aos nomes instalados.

| AC | Método, inputs com papel e observado | Estado |
|---|---|---|
| AC-01 | Materiais reais workflow/template, confrontados com snapshots permitidos e cenários/testes já observados (oráculos). Workflow e template diferem das bases apenas pelos caminhos de skills previstos. Triagem e regras de risco novo preservadas; regressões funcionais reutilizadas por identidade dos bytes | APPROVED |
| AC-02 | Materiais de descoberta original e complemento r2, contra o requisito de dois clientes (oráculo). CLI observou ambos os marcadores; mantenedor declarou ambos no seletor da sessão nova Codex Local da IDE. Probe final bruto confirma as 31 skills na fonte nova da fixture. Sem screenshot ou visão direta deste verificador na IDE; sem prova de ativação ou outras versões | APPROVED |
| AC-03 | Materiais reais: 17 caminhos permitidos e árvore `.agents/skills`; oráculos: manifestos integrais de base/candidato/skills e quatro pins revisados, retidos no JSON. Conferência direta pós-corte, comparação com replay independente e vinculação dos testes aos mesmos bytes: 17 consumidores e 186 arquivos iguais em hash/tamanho/modo, fonte única, bijeção de 31 skills | APPROVED |
| AC-04 | Documentos reais e verificações anteriores de ordem/links/preservação; oráculos e brutos anteriores vinculados. A migração mantém POL-11 e etapa 8, porém os gates globais do original não foram executados nesse escopo. A falha conhecida da cópia por históricos ausentes não foi reapresentada como sucesso | INCONCLUSIVE |

Inspecionei o bruto da sondagem final: as únicas mensagens enviadas foram
`initialize`, `initialized` e `skills/list`. O resultado tem 31 nomes e caminhos
esperados sob `.agents/skills`, sem erros; o processo terminou com 0 após
encerramento explícito. Não houve chamada ao modelo. A sondagem ocorreu na fixture
final, não no checkout real; a ligação com o real é a identidade independente dos
bytes e do inventário agora medidos. Não repeti o probe nem suítes globais.

Reutilizei 110 testes funcionais e cinco checks finais de catálogo/snapshot por
igualdade dos arquivos reais com os candidatos testados; a única alteração v2 →
FINAL foi a renovação dos quatro pins revisados, sem mudar outras chaves, guards,
baselines ou regras. O oráculo próprio de evidência literal e os seis ensaios do
aplicador — sucesso e cinco recusas sem mutação — permanecem vinculados no JSON.
O aplicador atual tem o mesmo digest da versão ensaiada independentemente.

A raiz informou exit 0 do corte no resultado de ferramenta `chunk87c1ac`.
**Não existe stdout arquivado desse corte.** O manifesto registra o fato como
relato da raiz, separadamente da minha medição direta; não fabrica um bruto.
O patch aprovado tem SHA-256
`47eb829010ed829dbccd07fc58fd80b81f1c121c7e154f1fde5f437064be4e77`.

O patch contém exatamente os 17 caminhos autorizados e nenhum `sdd/tasks/`.
Junto ao aplicador revisado — movimento integral da árvore e aplicação desse patch
— e aos postimages reais conferidos, isso sustenta a preservação dos registros
anteriores pelo escopo da operação. Não li, enumerei ou comparei históricos para
afirmá-lo. A normalização de identidades antigas/novas continua estrutural;
`single_path`, `freshness` e `write_hashes` não mudaram. Caminho histórico ausente
não é redirecionado nem recebe hash renovado; a mudança de fonte não renova sua
evidência antiga.

Copiar apenas `report.md` e `commands-manifest.json` deste diretório. O JSON, menor
que 1 MiB, incorpora os 16 consumidores-base e 186 skills, os 17 candidatos,
os quatro pins, as medições reais, os digests dos arquivos do pacote, os brutos
de probe e os brutos completos dos testes/ensaios reutilizados. Assim, esses
oráculos não dependem da permanência dos arquivos de `/tmp`. A função de
reobservação fica incorporada ao manifesto; não é necessário versionar runners.

O verificador escreveu somente em `/tmp`. No original, leu somente os 17 caminhos
permitidos e a árvore de skills, além de conferir a ausência da fonte antiga.
Não editou implementação, critérios, task ou spec, não acessou Git, objetos,
kit vedado ou seus históricos/cópias, e não executou downloads, scanners globais
ou verificação Toolbox completa. A task continua incompleta enquanto AC-04 não
satisfizer seu gate global, embora o item 3 esteja implementado e verificado.
