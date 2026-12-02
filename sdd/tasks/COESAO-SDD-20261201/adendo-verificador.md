# Adendo independente — atualização de estados das specs

Em 2026-12-01 reobservei exclusivamente `sdd/specs/fluxo-sdd.md` e `sdd/specs/auditoria-independente.md`, após a integração dos estados pelo dono. O parecer anterior permanece preservado.

Inputs: ambas specs como **material**; constituição/POL-11 e o contrato documental já observado no parecer original como **oráculo**; `sdd/tools/validate.py` como **oráculo automatizado** para a verificação estrutural. Nenhum hash é emitido pelo verificador.

Método: leitura direta integral das duas specs, confronto com a observação anterior e execução estritamente de `validate.spec_errors(Path(nome))` para os dois nomes explícitos. Comandos executados:

```bash
cat sdd/specs/fluxo-sdd.md sdd/specs/auditoria-independente.md
python3 -B - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0,'sdd/tools')
import validate
for name in ('sdd/specs/fluxo-sdd.md','sdd/specs/auditoria-independente.md'):
    errors=validate.spec_errors(Path(name))
    print(name+': '+str(errors))
    assert not errors
PY
```

Ambos comandos: **exit 0**. As duas chamadas de `spec_errors` retornaram `[]`.

Observado: fluxo AC-05, AC-06 e AC-07 estão APPROVED com referência COESAO-SDD-20261201; auditoria AC-05 está APPROVED com a mesma referência. Critérios mantidos. Fluxo preserva seus AC-01–04 e estados históricos, inclusive AC-04 INCONCLUSIVE; auditoria preserva AC-01 INCONCLUSIVE, AC-02 APPROVED e AC-03/04 REJECTED. O marcador literal herdado do AC-03 histórico continua reconhecível. Fluxo explicita observação documental e referencia o parecer; auditoria mantém separação por instruções sem sandbox, pendência da auditoria externa, impossibilidade de provar ausência de contaminação não detectada e ausência de operação/requalificação do kit.

| AC da task | Resultado desta reobservação | Estado |
|---|---|---|
| AC-01 | Atualização de estado não amplia a autorização, não revoga a vedação nem declara isolamento técnico; históricos rejeitados continuam preservados | APPROVED |
| AC-05 | Specs agora refletem a observação documental atual e a task responsável, sem alterar critérios ou apresentar históricos como evidência nova; estrutura válida nos dois paths | APPROVED |

Limites: somente duas specs reobservadas; demais inputs foram declarados intactos pela coordenação e não foram novamente inspecionados. Não segui os links nem executei verificação global, scanners, kit, runtime ou produto. Este adendo complementa a observação anterior; integração e atualização da evidência cabem ao escritor do registro.
