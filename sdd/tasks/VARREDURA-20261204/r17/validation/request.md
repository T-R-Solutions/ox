# Request and round scope

Original user request (2026-12-06): “Na execução de automate.sh --scope complete, ocorreram vários erros” and “Faça análise criteriosa de cada erro, e os corrija”.
The user also requires analysis → planning → execution → tests → fresh independent validation again after any error or gap, until all criteria are satisfied. These requirements are not relaxed for this round.

This is a focused pre-promotion review of source changes and proposed trust bindings, not whole-product acceptance. Examine the link origin/reference implementation, unchanged rejection semantics and new diagnostics in source paths, the exact new test source, and the candidate import-only scanner disposition if accompanying material is present. Independently decide whether the single digest change described in digest-change-proposal.json is justified for the exact source bytes. Do not apply it.

Retain all twelve criteria in criteria.md; map what is observed here and explicitly identify what this package cannot establish. In particular, a missing 291-byte historical projection with SHA-256 70be457cfb5cef5077900e163f2289f648384785d04f86a5fe3b2512d6e9a487 is not supplied. Do not replace it with the larger source or infer its contents.

For the focused round, report separate cases: LR-01 link semantics, exact occurrence/source/destination bindings and regression cases; LR-02 changed test source and proposed static source digest; SD-01 source rejection return/diagnostic and physical boundary cases. Preserve all BR criteria if present in the supplied import proposal. Focused approval must not be called approval of the whole request.
