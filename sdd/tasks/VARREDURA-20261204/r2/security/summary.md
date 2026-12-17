# Security corrections — current observations

All 195 current Gitleaks candidates were complete JSON path/value fields whose SHA-256 was independently recomputed from current permitted source bytes. The five relative skill fields resolve under `.codex/skills/`; the two remaining token-design fields match `docs/design/tokens.json`. Temporary clone paths were mapped lexically to the current `application/` counterpart; no historical temporary clone was read.

The native policy retains built-in rules and adds exactly 195 per-occurrence allowlists. Each uses AND between one exact repository path and one exact full JSON line, applies only to `generic-api-key`, and binds the full proven digest and key. No directory, rule, digest family or commit is exempted. Policy semantics were checked against [Gitleaks v8.30.1 documentation](https://github.com/gitleaks/gitleaks/blob/v8.30.1/README.md#configuration) and the [native detection source](https://github.com/gitleaks/gitleaks/blob/v8.30.1/detect/detect.go). The initial candidate retained all 195 findings because the [location implementation](https://github.com/gitleaks/gitleaks/blob/v8.30.1/detect/location.go) includes a preceding newline. Multiline exact anchors corrected that candidate. The failed attempt is retained in `attempt-1/`; no canonical policy changed during that failure.

The two one-off D14 scripts were migrated byte-for-byte from `.py` to `.py.txt`. Their new bytes equal both their pre-move bytes and the original r1 scanner source hashes. The old `delivery-manifest.json` is preserved; `opengrep-relocation.json` identifies its paths as historical and records current locations. The implementation report received only an appended explanatory note. Fixed-string searches over the explicitly permitted product, automation, documentation, specification, nominal D14 task and D14 implementation paths found only historical references and a filename string. No operational caller was found in that scope. No historical source was executed.

## Native observations

| Check | Native exit | Observed |
|---|---|---|
| Gitleaks baseline, 90 selected JSON files | 10 | 195 findings |
| Gitleaks corrected policy, same corpus | 0 | 0 findings |
| Changed digest | 10 | 1 finding |
| Changed path | 10 | 1 finding |
| Changed JSON key | 10 | 1 finding |
| New synthetic credential in an approved file | 10 | 1 finding |
| Opengrep original source transcripts | 1 | 2 findings |
| Opengrep current transcript locations and ordinary Python source | 0 | 0 findings |
| New active Python exec control | 1 | 1 finding |
| Ruff current exercise.py | 0 | 0 findings |
| Bandit current exercise.py | 1 | 3 findings requiring independent source review |

The nine behavior controls passed again using the final source in `native-rerun-ak93urr_/native-results.json`. Images were the already installed immutable Gitleaks 8.30.1 and Opengrep 1.33.1 digests. Docker used no network, no image pull, read-only root, dropped capabilities, no-new-privileges, an unprivileged user and only freshly created bounded staging mounts. Native argv, inputs, report identities and exits are retained. These focused results do not certify the complete repository or the Git history scan.

`exercise.py` is repeatable and changes only disposable staging and new observation files. It pins its classification input, validates manifest paths before access, and constrains relocation inputs to the two exact transcript paths and known delivery manifest. Runtime guards use explicit exceptions, so Python optimization cannot disable them. The source actually used for the one-off application is preserved in `attempt-2/exercise-applied.py.txt`; it is historical evidence. The current audit source remains active Python.

Current Bandit occurrences, without any suppression or baseline/policy change:

- B404 at line 7: import subprocess; the only process boundary is the explicit Docker runner.
- B108 at line 39: `/tmp:rw,nosuid,nodev,mode=1777` is an isolated container tmpfs argument. Host temporary directories are allocated by tempfile.mkdtemp.
- B603 at line 47: subprocess.run receives the internally assembled argv headed by fixed `/usr/bin/docker`, with immutable image identities and shell=False (the default). Input JSON cannot select the executable or add argv.

The first Ruff observation found I001/UP034; both were corrected. `lint-final/` records the final native reports and exact source/configuration hashes. Bandit disposition, baseline and automation pin changes are reserved to the independent review and owning controller; this work did not write them or accept risk.

## Independent test corpus

`validation-corpus/project/` contains 90 textual projections with exactly the selected 195 original lines at their original positions, one current policy file, and eight whole current static source/reference files needed to recompute every digest. Other original lines are blank. The typed manifest records original/projected hashes, selected line numbers, method and limits. The projections are test material, not historical JSON replacements. The corpus excludes execution results, coordination history and participant identity; all original evidence remains untouched.


## Integration disposition — ephemeral observation material

One-off evidence generator with no pipeline consumer. The bytes remain as historical text and an ephemeral active copy for manual replay. No new permanent entrypoint or integrated regression suite is delivered. This relocation is not a correction or suppression of B404/B108/B603; their native findings remain historical observations of the executed source, and active source controls continue to detect the same boundaries.

The checker/invalid-fixture corpus moved byte-for-byte, preserving its internal symlink, to `/tmp/ox-varredura-r2-validation-links-zrep0i98`. The Gitleaks observation material moved to `/tmp/ox-varredura-r2-validation-links-zrep0i98/security`. Their repository directories retain only typed manifests, usage and inert fixture data. These are ephemeral deliveries, not persisted full corpora. The real canonical sources/configurations were not changed by this disposition.

The active manual replay source is `/tmp/ox-varredura-r2-exercise-vuuu_1th/exercise.py`; the retained text source is `exercise.py.txt`, with identical SHA-256. The complete typed relocation inventories record source/destination identity. Bandit observations in `lint-final/` remain unchanged and are not relabeled as repaired vulnerabilities.
