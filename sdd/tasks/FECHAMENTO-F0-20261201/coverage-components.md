# Cobertura por componente

Derivada de `exec/coverage.json`, produzido por LLVM no corpus de testes e harness backend. A revisão independente deve recompor a soma e verificar o alcance.

| Componente | Linhas executadas | Linhas mapeadas | Percentual |
|---|---:|---:|---:|
| ox-agent | 146 | 166 | 87.9518% |
| ox-app | 6 | 6 | 100.0000% |
| ox-plugin | 248 | 281 | 88.2562% |
| ox-task | 12 | 12 | 100.0000% |
| ox-ui | 4537 | 6297 | 72.0502% |
| ox-verification | 364 | 386 | 94.3005% |
| ox-workspace | 5 | 8 | 62.5000% |

As nove crates sem linhas no relatório exportado são contratos de tipos ou código sem mapeamento executável nessa exportação. A contagem zero não recebe percentual de cobertura. A maior parcela não executada está em ox-ui, cujo corpus LLVM desta rodada não exerceu as jornadas nativas ignoradas. Filhos terminados por kill podem perder perfis de cobertura, conforme relatório do implementador.

No momento desse corpus, somente o exemplo de medição estava alterado. O teste nativo de teclado recebeu depois uma extensão para Shift+Tab, cujo exercício depende da rodada X11 focada. Ambas as alterações pertencem aos instrumentos e testes. O relatório específico desse exemplo mostra 35/35 linhas adicionadas executáveis atingidas, com dez linhas adicionadas sem mapeamento executável. Sob a regra que exclui fixtures/instrumentos da cobertura de produção alterada, o denominador de produção alterada é zero e essa métrica é NOT APPLICABLE. Os números do exemplo são apresentados separadamente para permitir conferir o instrumento.

Q03 exige avaliar lacunas de cenários críticos além dos percentuais. Nenhuma meta global de 80% foi adotada. A proposta inicial para linhas alteradas não concede aprovação automática ao marco.
