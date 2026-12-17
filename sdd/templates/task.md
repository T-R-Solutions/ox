# <ID> — <título curto>

- Formato: 2
- Data de abertura: <AAAA-MM-DD>
- Rota: Completa — <gatilho em uma linha>
- Revisão atual: r1
- Rodadas de correção: 0
- Spec(s): <`sdd/specs/<capacidade>.md` | NOT APPLICABLE — motivo>
- Estado: <aberta | concluída | incompleta | bloqueada>

<!-- Gerado por `sddtask.py new`; regras em sdd/workflow.md. -->

## 1. Pedido, escopo e critérios

Pedido original (literal): "<texto do usuário>"

Escopo e restrições:

- NÃO <…>
- Permissões: <…>

Riscos e auditoria: <gatilhos de risco; auditoria externa exigida ou não, com motivo>

Perguntas e suposições: <Q-n com resposta | `SUPOSIÇÃO: …` | nenhuma>

- AC-01: <condição> | método: <…> | esperado: <…>
- Regra de conclusão: AC-01…AC-01

## 2. Especificação e plano

- REQ-01: <…>
- AC-01 → REQ-01

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | | |

| Item | D | Arquivos | Teste | Pronto quando |
|---|---|---|---|---|
| T-01 | D-01 | | AC-01 | |

Skills com efeito em decisão ou evidência (GOV-04): <`nome` — efeito | nenhuma>

Matriz gerada (comando em sdd/workflow.md#fases): exit <n>

## 3. Implementação

<mudanças relevantes, desvios e referências aos resultados>

## 4. Verificação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|

Rodada: <mecanismo de contexto novo, insumos e limites>

Cobertura do pedido: <pedido → critério → observação; lacunas>

## 5. Entrega

- Estado final: <concluída | incompleta | bloqueada>
- Checks executados: <comandos, exits e referências>
- Auditoria: <pendente com o mantenedor | não exigida — motivo>
- Documentação: <caminhos | sem impacto: motivo>
- Pendências e retomada: <AC → motivo → condição | nenhuma>
