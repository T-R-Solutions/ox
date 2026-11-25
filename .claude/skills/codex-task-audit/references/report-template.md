# Modelo de `~/Projetos/ox-auditoria/pareceres/<ID>/conferencia-rN.md`

pt-BR, frases curtas, tabelas onde comparam, `arquivo:linha` em toda afirmação. O leitor é o
mantenedor e, por meio dele, o dono da task. Um arquivo por rodada do parecer conferido; um
arquivo existente nunca é reescrito. Os achados `K<n>` não se confundem com as correções `C<n>`
do parecer, e a conferência não altera o veredito dele.

Este relatório **não** é publicado em `sdd/tasks/<ID>.review.md` (que é a cópia do parecer) e
**não** entra em pacote de auditoria.

```markdown
# <ID> — Conferência do registro (parecer rN)

**Resultado:** <REGISTRO CONFERE | CONFERE COM RESSALVAS | NÃO CONFERE | INCONCLUSIVA>.
<1 a 3 frases com o motivo determinante.> O veredito do parecer rN continua <veredito>.

### Escopo

1. **Objetivo** — …
2. **Requisitos** — …
3. **Restrições** — somente leitura no Ox; escrita só neste arquivo; veredito inalterado; …
4. **Critérios** — …
5. **Entrega** — … Regra de conclusão: …

Skills lidas: `<SKILL.md>` — contribuição.
Parecer conferido: `pareceres/<ID>/rN/parecer.md` SHA-256 `<64 hex>`; `sha256sum -c SHA256SUMS` <exit>;
cópia publicada `sdd/tasks/<ID>.review.md` <contém o hash | diverge>.
Snapshot: `HEAD <sha>`; registro da task SHA-256 `<64 hex>` no início e no fim.

### Achados

#### K1 · alta · <título curto> — ✔ exp
- **Onde:** `caminho:linha`
- **Alegação do registro:** o que o registro afirma.
- **Observado:** o que a conferência encontrou (comando, saída ou leitura).
- **Regra violada:** gate da etapa N / POL-xx / GOV-xx / workflow (Evidência e retomada) / `<SKILL.md>`.
- **Ação:** o que o dono da task deve mudar.

### Divergências com o parecer

| Tema | Registro afirma | Parecer observou | Evidência |
|---|---|---|---|

### Resposta ao parecer (revisões rN do registro)

| C<n> do parecer | Resposta do executor | Correção e teste citados | Conferido |
|---|---|---|---|

### Critérios reconferidos

| AC | SHA-256 do critério | Método, material e oráculo | Resultado | Estado declarado | Confere |
|---|---|---|---|---|---|

### Métricas

| M07 | M08 | M09 | M20 | Outras aplicáveis |

### Comandos e limites

Comandos exatos e exit codes; o que não foi executado e por quê.
```
